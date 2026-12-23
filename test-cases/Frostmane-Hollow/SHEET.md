# Frostmane Hollow (map 822): the audit sheet

Opus 5.5, 2026-11-02 (board FH1 box 1). Same structure as `test-cases/Crescent-Grove/SHEET.md`, with the lessons of
`Gnomeregan/SHEET.md` 9.x, `Maraudon/SHEET.md` 9.x, `Crescent-Grove/SHEET.md` 9.4 and `agent-wiki/gaps-checklist.md` carried into
5.1. The sheet behind a future `fh_cards.py` (section 5.1 is its spec). Row ids (HL3, RT8, OB5 ...) are cited in the quotes of the
generated cards; D-numbers are the parity differences of section 1.16. It covers the whole dungeon: the one module boss (Hailar the
Frigid) and his five scripted Frostmane Ritualists, the three base-row bosses (Kan'za the Seer, Handler Oboka with Tan'sha the Sleek,
Battlemaster Ubukaz) whose yells the as_rows repoints, the friendly NPCs (Ranix Crackbolt, Archaeologist Evenpike), every object on
map 822 (the Tablet of Kaz'gan, the Battered Chest, the copper veins, the exit portal and its ghost gate), the two areatriggers, the five
quests that count inside, the trash scripts and the state after a load.

Research only, no run, no MySQL. Live-only facts are open SELECTs in section 6 (copied to
the port notes; answers to the port notes). Sources:

- **C++** = `modules/mod-frostmane-hollow/src/` (this worktree, tc/fh-sheet off 5fc85547d): `boss` = `boss_hailar_the_frigid.cpp`
  (160 lines), `fh.h` = `frostmane_hollow.h` (35 lines), `ld` = `mod_frostmane_hollow_loader.cpp` (22 lines). Two creature scripts, no
  instance script:
  - `boss_hailar_the_frigid` (`boss:30-60`): `Reset` clears the half-health flag (`:34-37`); `Aggro` says SAY_HAILAR_AGGRO -1999992
    (`:39-42`); `JustDied` says SAY_HAILAR_DEATH -1999994 (`:44-47`); `UpdateAI` says SAY_HAILAR_HALF_HEALTH -1999993 once when in
    combat at `HealthPercent() <= 50.0f`, then `ScriptedAI::UpdateAI` (`:49-58`: target selection, the spell list, melee;
    `ScriptedAI.cpp:78-85`).
  - `npc_frostmane_ritualist` (`boss:64-134`), only for the five guids 2596499-2596503 on map 822 (`IsHailarRitualist`, `boss:9-25`,
    `fh.h:14-21`); any other spawn of 36519 falls through to `ScriptedAI`. `Reset` (`:73-82`): REACT_PASSIVE, no combat movement, no
    melee, timer 500 ms. `MoveInLineOfSight`, `AttackedBy`, `AttackStart` do nothing (`:84-100`). `UpdateAI` (`:102-129`) never calls
    `ScriptedAI::UpdateAI` (no target selection, no evade, no spell list, no melee): while not casting, it casts Frostmane Ritual
    41592 with CF_FORCE_CAST at the nearest living Hailar within 100 yd; 5 s after CAST_OK, else 1 s.
  - Registration `boss:147-158`; conf `mod-frostmane-hollow.Enable` (default 1): on, `ld` logs "[mod-frostmane-hollow] Frostmane
    Hollow's scripts registered from the module"; off, "[mod-frostmane-hollow] disabled ... no script registered".
- **rows** = d6 32089a717 (fork trt/d6-dynamic-windows), `sql/d6/frostmane_hollow_as_rows.sql` (67 lines, cited `rows:<line>`; trt
  generator `scripts/tier1_rows.py` `:438-484`, "A2 · Frostmane Hollow") with `frostmane_hollow_restore.sql` (14 lines, `rst:<line>`).
  - `rows:21` 36519 `ai_name` EventAI, `flags_extra | 2` (NO_AGGRO); `rows:22` 63130 `ai_name` EventAI. `script_name` is left as it is:
    on a C++ world the script found by name wins (`CreatureAISelector.cpp:45`), on a rows world it is not registered and the AI name
    takes over.
  - `rows:24-28` condition 822001 = type 33, map 822.
  - `rows:30-39` broadcast texts, chat type 1 (yell), the C++ sounds: 6313001 / 6313002 / 6313003 (Hailar, 60706-60708), 6312901
    (Kan'za, 60711), 6313102 (Ubukaz, 60710), 6313201 (Oboka, 60709).
  - `rows:41-50` rules: Hailar 6313001 aggro (`:45`), 6313002 HP max 49 (`:46`), 6313003 death (`:47`), condition 0; ritualist
    3651901 SPAWNED (`:48`), 3651902 TIMER_OOC (`:49`), 3651903 TIMER_IN_COMBAT (`:50`), all three under 822001; the timers
    500/500/5000/5000, flags 13 (REPEATABLE, NOT_CASTING, CHECK_RESULT).
  - `rows:52-62` steps: the three TALKs (`:56-58`, datalong 1, dataint = the broadcast id); 3651901 COMBAT_MOVEMENT 0 (`:59`) and
    MELEE 0 (`:60`); 3651902 / 3651903 CAST 41592, CF_FORCE_CAST, target T_NEAREST_CREATURE 63130 within 100, data_flags 24
    (ABORT_ON_FAILURE, SKIP_MISSING) (`:61-62`).
  - `rows:65-67` repoint the base TALK steps 6312901 / 6313102 / 6313201 from the script_texts ids -1999991 / -1999990 / -1999989 to
    their broadcast ids, datalong 1.
  - `rst:5-6` put back `ai_name` '' AND `script_name` and `flags_extra` 0 on 36519 / 63130 (D6); `rst:7-9` delete the added rows;
    `rst:10-12` the dataints back; `rst:14` the guarded condition delete.
  - Lab prototype on the same line, `sql/d6/ac7_instance_store_prototype.sql` (+ `ac7_instance_data_slot.sql`): condition 822002 =
    type 34 slot 0 == 1; Hailar's death script 6313003 gets a priority-1 step SET_INST_DATA slot 0 = 1; ritualist rule 3651904
    (TIMER_OOC 5 s under 822002) emotes 18 (cry); `instance_data_slot` (822, 0, 0, 'Hailar the Frigid dead'). Whether any world
    carries it is section 6 point 3 (D7).
- **Core**: `CreatureLinkingMgr.cpp:379-464` (the event; the master's `EnterCombatWithTarget` for a slave's aggro with flag 2,
  `:444-448`), `:495-518` (flag 1: the slave's `AI()->AttackStart(enemy)`, `:513`), `Unit.cpp:6615-6632` (the aggro link fires when a
  creature enters combat; a channel stops only with CHANNEL_FLAG_ENTER_COMBAT 0x1, which 41592's 31756 lacks), `Unit.cpp:799-830`
  (a hit puts the victim in combat), `Unit.cpp:5235-5245` (`CombatStop` calls `AI()->OnCombatStop`), `CreatureAI.cpp:450-461`
  (`OnCombatStop` turns combat movement and melee back on), `CreatureEventAI.cpp:96-128` (SPAWNED at create), `:531-547`
  (SPAWNED again only at respawn), `:549-572` (`Reset` re-arms only TIMER_OOC), `:684-712` (`EnterCombat` re-arms every other rule),
  `:168-181` (EVENT_T_HP: `hp*100/max` truncated), `:600-615` (EVENT_T_LEAVE_COMBAT 30 after `OnCombatStop`), `:720-734`
  (`AttackStart`: `Attack(who, m_bMeleeAttack)`, threat, combat), `Creature.cpp:2338-2404` (NO_AGGRO: no assist, no initiated attack),
  `Spell.cpp:1849-1863` (a spell on a friend in combat puts the caster in combat), `ScriptMgr.cpp:504-511` (a TALK with a negative
  dataint logs "out of range broadcast text id" and is KEPT: the `continue` is inside the inner loop), `ScriptCommands.cpp:40-85`
  (`ScriptCommand_Talk` -> `DoScriptText`; a negative id is a script_texts line with its sound), `Map.cpp:2003-2006` (a map with no
  instance script gets `GenericInstanceData`), `InstanceData.cpp:98-120` (its store: any slot below MAX_SLOTS, saved on write),
  `Commands.cpp:17901-17927` (`.debug instancedata`), `Commands.cpp` `HandleNpcAIInfoCommand` (mangos_string 1505 `AIName: %s (%s)
  ScriptName: %s`, 1507 `Combat-Movement is %s`, 1508 `Melee attacking is %s`, 38 / 39 `on` / `off`).
- **Same on both sides**: core `sql/base/tw_world_*.sql` plus `sql/database_updates/world` (cited `upd <file>:<line>`). Map 822's whole
  content is `upd 20260610134807` (it deletes and re-inserts every map-822 creature and object, `:95-96`): `creature` `:256-425`,
  `creature_addon` `:102-157`, `creature_ai_events` / `_scripts` `:162-228`, `creature_linking` `:431-484`, `creature_movement`
  `:489-857`, `creature_spells` `:862-967`, template updates `:969-1172` (`:1163-1172`: 36519 and 63130 get `ai_name` '' and their
  script names), `gameobject` `:1177-1210`, scales `:1215-1250`, `script_texts` `:1256-1271`. `creature_template` base values from the
  `upd 20260510092659` DROP + REPLACE; 63132 is inserted by `upd 20260610134807:5-90`. `areatrigger_template` `upd 20260513084003`,
  `areatrigger_teleport` `upd 20260517121832:30-31`, quests `upd 20260507165648` / relations `upd 20260507184157`, Ranix's menu
  `upd 20260624094237`, loot `upd 20260511053220`. `map_template` 822: `script_name` '', player limit 5. No later update touches a
  map-822 row (checked to `20261102050950`). No pool, game event, `creature_groups` or `creature_movement_template` names a map-822
  unit.
- **Old cards** = `Frostmane-Hollow/Hailar/{a48c,a48i3}` (read; section 2).

World convention: ONE card per mechanic, the same file run on a C++ world (i1 / i2 / w2: mod-frostmane-hollow loaded) and
on a rows world (i3 / w1: the module not loaded or cut, the as_rows applied). The world picks the mode; the card neither cleans nor
switches it: no `module load/unload`, no clean/restore SQL, no `.reload`, no `[env] d6` pin, no `c` twin. The C++ is the reference
unless proven wrong (A16); a red rows run beside a green C++ run is a rows defect (8.2). A premise failure is "nelze posoudit", not red.
Every card lists both of its runs (green once on a C++ world and once on a rows world).

**World proof.** Map 822 has no instance script on either world, so both run `GenericInstanceData` (`Map.cpp:2003-2006`): the CG
proof (`.debug instancedata 0 1`, then the read) cannot tell the worlds apart here, and slot 0 is the AC7 prototype's "Hailar dead"
slot (a write of 1 would fake his death for rule 3651904 on a world carrying it). So W1 here is the read alone, `.debug
instancedata 0` on a fresh instance: `Instance data 0 = 0` proves the store and a clean slot on both. The world proof is W2:
`.npc aiinfo` at Hailar prints the AI class (`typeid(*AI()).name()`): `boss_hailar_the_frigidAI` on a C++ world,
`CreatureEventAI` on a rows world (MSVC prints `class ...`, GCC a mangled name; both hold the substring). Its AI name says whether the
as_rows is on the world (`AIName: EventAI` with it, `AIName:  - ` without).

Classes: **M** measurable (wire / chat / trt.log / Lua / GM read), **E** eyes (a shot a person judges), **U** unobservable (the reason
given). Parity: `=` the same on both worlds, or a D-number. Column "Card": the card that reads the row, or "none" and why.

## 1. Inventory

### 1.1 Units (map 822)

All map-822 spawns respawn in 86400 s (`upd 20260610134807:256-425`). Levels 13-16 (Ranix 18); every unit has detection range 18 and
call-for-help range 5; a level 60 One meets the 5 yd aggro floor.

| Unit | Entry | Spawn guid | Position | HP | AI |
|---|---|---|---|---|---|
| Hailar the Frigid | 63130 | 2596345 | -8019.12 -3462.6 187.528 | 2791 | C++ `boss_hailar_the_frigid` (`boss:30-60`); rows `rows:22`, `:45-47`; list 63130; scale 2.0 |
| Frostmane Ritualist | 36519 | 2596499 (-8025.42 -3451.11), 2596500 (-8009.89 -3452.75), 2596501 (-8006.62 -3469.16), 2596502 (-8020.6 -3476.01), 2596503 (-8030.99 -3465.72), all z 187.528 | 12.3-14.1 yd around Hailar | 325-356 | C++ `npc_frostmane_ritualist` (`boss:64-134`); rows `rows:21`, `:48-50`; no list; linked to Hailar, flag 3 |
| Kan'za the Seer | 63129 | 2596344 | -7762.68 -3478.69 192.057 | 1894 | base EventAI 6312901 (aggro TALK), list 63129 |
| Frostmane Snowcaller (Kan'za's) | 63137 | 2596505 (-7764.02 -3475.73 192.062), 2596507 (-7765.74 -3479.52 192.015) | 3.2 yd from Kan'za | 943 | base EventAI 6313701 (Frost Armor), list 63137; linked to Kan'za, flag 3 |
| Handler Oboka | 63132 | 2596338 | -7549.87 -3312.25 193.356 | 816 | base EventAI 6313201 (aggro TALK), list 63132 |
| Tan'sha the Sleek | 63133 | 2596336 | -7552.62 -3312.94 193.313 | 1599 | base EventAI 6313301 (50 % shout), list 63133; linked to Oboka, flag 3; scale 1.5 |
| Battlemaster Ubukaz | 63131 | 2596335 | -7721.88 -3685.9 218.351 | 2147 | base EventAI 6313101 (25 % enrage), 6313102 (aggro TALK); no list; scale 1.4; nothing within 30 yd |
| Archaeologist Evenpike | 63182 | 2597323 | -7855.33 -3462.09 143.774 | 361 | faction 55, npc flags 2, unit flags 33536 (immune to players and NPCs), flags_extra APPEAR_DEAD, stand state 7; quest 42006 end, 42007 start |
| Ranix Crackbolt | 63190 | 2597325 | -7563.66 -3603.08 215.333 | 496 | faction 35, npc flags 3, gossip 63190; quest 42040; three hostile Undermarket Mercenaries (19) 19 yd off |
| Frostmane Tamer | 82 | 6 | | 1085 | base EventAI 8201: SPAWNED -> Summon Ice Claw 33399 (Tamed Ice Claw Bear 33027, list 33027) |
| trash | 19, 51, 67, 96, 108, 63134-63139 | 136 spawns (T1-T10) | | | lists 67, 63134-63137, 63139; 63138 enrage rule |

Note: entry 96 is also named "Frostmane Ritualist" (8 spawns, the nearest about 350 yd from Hailar, no script): a by-name pick in
Hailar's room finds 36519.

### 1.2 Objects and areatriggers

| What | Entry | Guid / position | Script |
|---|---|---|---|
| Tablet of Kaz'gan | 2020339 | 5030898 at -7678.99 -3675.95 216.089 (type 3, lock 43 Open Kneeling, flags 4 GO_FLAG_INTERACT_COND) | loot 2020339: 42326 at -100 (quest 42040), base |
| Battered Chest | 2849 | 5030830 at -7614.57 -3576.95 215.24 (lock 57, loot 2280) | base |
| Copper Vein | 1731 | 5030824-5030829, 5030831, 5030832 | herbs' kin, base |
| InstancePortal / Ghost Gate | 2002563 / 180322 | 5030808 at -7517.29 -3590.44 200.09, 5030809 at -7514.36 -3590.73 200.11 (type 5); the outside pair 5030806 / 5030807 on map 0 | none (looks) |
| areatrigger 5662 "Frostmane Hollow - Entrance" | | map 0 at -5020.44 -1449.43 500.076, r 5, level 13 | teleport in to 822 -7522.73 -3588.76 199.981 o 2.2022 |
| areatrigger 5663 "Exit" | | 822 at -7515.4 -3590.92 200.132, r 5 | out to map 0 -5023.99 -1443.13 499.816 o 2.0891 |

No door object: Frostmane Hollow has no door, so a setup hop passes none (marked `# SETUP`).

### 1.3 The way in and the outside point

`OUTSIDE = ".go xyz -5024.0 -1443.1 499.8 0"` (5663's target, a48's point), `UNBIND = ".instance unbind 822"`,
`ENTRANCE = ".go xyz -7522.7 -3588.8 200.0 822"` (5662's target). The exit trigger is 7.6 yd from the entrance landing; the entrance
trigger 7.2 yd from the outside point. Every pull is at the unit's own spawn (`.go creature <guid>`, GM on, then `.gm off` there is
the pull): the spawn's z is known, and CG round 1 (9.4) lost two computed stand points under the floor. Hailar's room holds only him
and the five ritualists; Ubukaz stands alone; Kan'za's Snowcallers and Oboka's Tan'sha stand within 3.2 yd of their masters, so those
pulls bring them by proximity as well as by the link (7).

### 1.4 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the instance store answers, slot 0 clean | `GenericInstanceData` (no script on 822) | the same | `.debug instancedata 0` at w (reply waited for, window 22 s): premise E `Instance data 0 = 0` | M | = (store proof, not a world proof) | every card |
| W2 | which AI runs Hailar; whether the as_rows is on the world | class `boss_hailar_the_frigidAI`; `AIName:  - ` without the as_rows, `EventAI` with it | class `CreatureEventAI`, `AIName: EventAI` | the hop to 2596345 (GM on), pick, a `.gps` barrier, `.npc aiinfo` (mark `ai`, reply waited for, window 22 s): premise E `boss_hailar_the_frigidAI\|CreatureEventAI` (records the world) and E `AIName: ` | M | world proof (D5) | every card |

## 1.5 Hailar the Frigid (63130), "HL"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| HL1 | the aggro yell "Embrace the cold..." | `boss:39-42` (script_texts -1999992) | `rows:30`, `:45`, `:56` (broadcast 6313001) | E `Embrace the cold...` (chat) in p..a+4, mn 1 mx 1 | M | = | fh-hailar |
| HL2 | its sound 60706 | `DoScriptText` | broadcast sound | E `sound 2d 60706` in p..a+4, mn 1 mx 1 | M | = | fh-hailar |
| HL3 | once under half health "Let the chill overcome..." | `boss:49-58` (`HealthPercent() <= 50.0f`, once per `Reset`) | `rows:31`, `:46`, `:57` (HP max 49, truncated percent; re-armed at each `EnterCombat`) | E `Let the chill overcome...` in h0..dk, mn 1 mx 1 (h0 the push: one GM hit of 1850, 33 %; 9.1 F3) | M | = (D4) | fh-hailar |
| HL4 | its sound 60707 | `DoScriptText` | broadcast | E `sound 2d 60707` in h0..d, mn 1 mx 1 | M | = | fh-hailar |
| HL5 | the death line "Destruction..." | `boss:44-47` | `rows:32`, `:47`, `:58` | E `Destruction...` in d..d+4, mn 1 mx 1 | M | = | fh-hailar |
| HL6 | its sound 60708 | `DoScriptText` | broadcast | E `sound 2d 60708` in d..d+4, mn 1 mx 1 | M | = | fh-hailar |
| HL7 | Flash Freeze 16803 (instant, point-blank stun) at 0-1 s, every 24-28 s | base list 63130 slot 1, run by `ScriptedAI::UpdateAI` | the same list under EventAI | E `16803 by 63130` in a..a+3; E `16803 by 63130` mn 2 in a..a+33 (9.1 F8) | M | = | fh-hailar |
| HL8 | Frostbolt 8406 (3 s cast, castingTimeIndex 14) at 1-3 s, every 15-20 s | base list 63130 slot 2 | the same | E `8406 by 63130` in a+3..a+8 | M | = | fh-hailar |
| HL9 | the half line comes again in a later fight after an evade | `Reset` clears the flag (`boss:34-37`) | the HP rule re-armed at `EnterCombat` (`CreatureEventAI.cpp:684-712`) | none: needs an evade under 50 % and a second fight; both re-arm by construction | M | = | none |

## 1.6 The Frostmane Ritualists (36519, the five guids), "RT"

Linking `upd 20260610134807:431-436`: 2596499-2596503 -> master 2596345, flag 3 = FLAG_AGGRO_ON_AGGRO (1: Hailar's aggro calls each
ritualist's `AttackStart`) + FLAG_TO_AGGRO_ON_AGGRO (2: a ritualist's aggro pulls Hailar). Spell 41592: instant, endless channel
(durationIndex 21), range 100, aura 8 (periodic heal 150 every 1000 ms) on Hailar; channelInterruptFlags 31756 (no "enter combat" bit).
Five channels heal him 750 a second.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| RT1 | five ritualists stand around Hailar, the entry's only spawns | base `creature` | the same; the generator asserts the five (`tier1_rows.py:438-484`) | Setup premise `seen 36519 hp` mn 5 mx 5 in wh..wh+12 (the hop to Hailar; 9.1 F2) | M | = | fh-hailar, fh-ritualists |
| RT2 | they channel 41592 at Hailar from their spawn | `boss:102-129` (500 ms, then every 5 s while not casting; 1 s after a failure) | 3651902 TIMER_OOC 500 ms then 5 s (`rows:49`, `:61`) | E `auras: 41592` any `63130: 41592`, `aura+ 63130 41592`, `41592 by 36519` in wh..wh+12, read by the first step after the Setup (not a control; 9.1 F2) | M | = (D3) | fh-hailar, fh-ritualists |
| RT3 | the ritual heals Hailar (150 a second each) | spell 41592 aura 8 | the same | after the push (mark `h`): E `hp+ 63130` mn 3 in h..h+6 | M | = | fh-hailar |
| RT4 | they never aggro on sight, even at 0 yd | REACT_PASSIVE, `MoveInLineOfSight` empty (`boss:73-90`) | NO_AGGRO (`rows:21`; `Creature.cpp:2394-2404`) | at 2596501's spawn, GM off (mark `r`), 10 s: E `r_near combat=nil` at r+10; F `attack start by 36519` and F `attack start by 63130` in r..r+12 (a `.gps` closes it) | M | = | fh-ritualists |
| RT5 | in Hailar's fight they neither move nor swing | `Reset` (`boss:73-82`); `UpdateAI` never melees | 3651901 COMBAT_MOVEMENT 0, MELEE 0 at spawn (`rows:48`, `:59-60`) | F `Frostmane Ritualist hits you` any `crits you`, `misses you`, `attacks` (combat log) and F `move 36519` (wire) in p..dk | M | = | fh-hailar |
| RT6 | they keep channelling through the fight | not in combat (the link's `AttackStart` is empty, `boss:94-100`) | in combat (D1), the channel kept (31756 has no enter-combat bit), 3651903 TIMER_IN_COMBAT re-casts | F `aura- 63130 41592` in p..dk | M | = | fh-hailar |
| RT7 | their AI has combat movement and melee off | `Reset` | 3651901 | at 2596501 in the Setup, `.npc aiinfo`: E `Combat-Movement is off`, E `Melee attacking is off` | M | = | fh-ritualists |
| RT8 | after Hailar's death One is out of combat (no ritualist touched) | the ritualists never entered combat: the link's `AttackStart` is empty | Hailar's aggro made each EventAI ritualist `AttackStart` One (`CreatureLinkingMgr.cpp:513`, `CreatureEventAI.cpp:720-734`): five creatures that cannot move or hit hold One in combat while they live | Lua `combat=` at d+8: E `combat=nil` | M | **D1**, fixed by fh-rows abefdbfe (link flag 2) | fh-hailar |
| RT9 | a hit on a ritualist pulls Hailar | base link flag 2; the hit puts it in combat (`Unit.cpp:799-830`) | the same | `.damage 100` at 2596501 (mark `k`; GM hit FALLBACK, a player would swing): E `attack start by 63130` in k..k+5 | M | = | fh-ritualists |
| RT10 | the hit ritualist does not fight back | `AttackedBy` / `AttackStart` empty | melee and movement off | F the RT5 combat-log forms and F `move 36519` in k..k+10; F `target 36519 -> player` in k..k+11 (9.1 F5) | M | **D10** | fh-ritualists |
| RT11 | after the fight is dropped (One GM on, every unit evades) the ritualist is still passive | the hit ritualist never leaves combat (RT12); the others never entered it; `Reset` re-applies on any evade | `CombatStop` -> `CreatureAI::OnCombatStop` turns combat movement and melee ON (`CreatureAI.cpp:450-461`); SPAWNED runs only at spawn / respawn (`CreatureEventAI.cpp:531-547`) | at ev+15, `.npc aiinfo` at 2596501: E `Combat-Movement is off`, E `Melee attacking is off` | M | **D2**, fixed by fh-rows abefdbfe (3651905) | fh-ritualists |
| RT12 | after its attacker is gone the hit ritualist leaves combat and heals | `UpdateAI` never selects a target, so it never evades (`boss:102-129`); it keeps its wound | EventAI target selection evades on an empty threat list; health back at the evade | Lua at 2596501, ev+15: E `rit combat=nil`, E `rit hp=full` | M | **D9** | fh-ritualists |
| RT13 | after the evade the ritual is back on Hailar | his evade removes 41592, which interrupts each caster's channel (`Unit.cpp:4414`, a non-AoE channel removed not by expiry); the C++ re-casts within 1-5 s | 3651902 from 500 ms after `Reset` | E `aura+ 63130 41592` any `41592 by 36519` in ev..ev+15 | M | = | fh-ritualists |
| RT14 | after Hailar's death no ritual is cast | `FindNearestCreature(..., true)` finds no living Hailar (`boss:119`) | SKIP_MISSING (`rows:61-62`) | F `41592 by 36519` in d..d+10 | M | = | fh-hailar |
| RT15 | the retry after a failed ritual cast: 1 s (C++) / the next event tick (rows, CHECK_RESULT) | `boss:128` | `rows:49-50` flags 13 | none: a failed cast cannot be forced without a GM aura the card does not use, and a creature's failed cast is not on the wire | U | D3 | none |

## 1.7 Kan'za the Seer (63129) and her Snowcallers, "KZ"

Linking `upd 20260610134807:431-484`: 2596505 / 2596507 -> master 2596344, flag 3.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| KZ1 | the aggro yell "I have seen da future, and you aint in it!" | base 6312901, TALK -1999991 (script_texts, said: D8) | `rows:33`, `:65` (broadcast 6312901) | E `I have seen da future` in p..a+4, mn 1 mx 1 | M | = (D8) | fh-kanza |
| KZ2 | its sound 60711 | script_texts sound | broadcast sound | E `sound 2d 60711` in p..a+4, mn 1 mx 1 | M | = | fh-kanza |
| KZ3 | Blizzard 6141 (channel, random target) at 0-1 s, every 25-34 s | base list 63129 slot 1 (target 4) | the same | E `6141 by 63129` in a..a+3 | M | = | fh-kanza |
| KZ4 | Frostbolt 837 at 5-10 s, every 6-10 s (skipped while she channels, `CreatureAI.cpp:210-290`) | base list 63129 slot 2 | the same | E `837 by 63129` in a+5..a+18 | M | = | fh-kanza |
| KZ5 | the two Snowcallers join her fight | base link flag 3 (and their 3.2 yd proximity) | the same | E `attack start by 63137` mn 2 in p..a+4 | M | = | fh-kanza |
| KZ6 | the Snowcallers' Frostbolt 837 from 0 s, every 6-8 s | base list 63137 | the same | E `837 by 63137` in a..a+6 | M | = | fh-kanza |
| KZ7 | the base TALK's negative dataint logs one DB error at load | `ScriptMgr.cpp:504-511` (the row is kept) | gone after the repoint | none: a load-time line before any card's window (section 6 point 2) | M | D8 | none |

## 1.8 Handler Oboka (63132) and Tan'sha the Sleek (63133), "OB"

Linking: 2596336 (Tan'sha) -> master 2596338 (Oboka), flag 3.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| OB1 | Oboka's aggro yell "Tan'sha, kill them all!" | base 6313201, TALK -1999989 | `rows:35`, `:67` (broadcast 6313201) | E `Tan'sha, kill them all!` in p..a+4, mn 1 mx 1 | M | = (D8) | fh-oboka |
| OB2 | its sound 60709 | script_texts | broadcast | E `sound 2d 60709` in p..a+4, mn 1 mx 1 | M | = | fh-oboka |
| OB3 | Tan'sha joins | base link flag 3 (and 2.8 yd proximity) | the same | E `attack start by 63133` in p..a+4 | M | = | fh-oboka |
| OB4 | Tan'sha's Glacial Roar 3143 at 20-21 s, every 17-24 s | base list 63133 | the same | E `3143 by 63133` in a+19..a+26 | M | = | fh-oboka |
| OB5 | Tan'sha's Intimidating Shout 19134 under 50 % | base 6313301 (HP 50, target 1) | the same | `hp_to` Tan'sha 48 (h0, h): E `19134 by 63133` in h0..h+3 | M | = | fh-oboka |
| OB6 | Oboka's Healing Wave 8005 (triggered) on a friend under 50 % within 40 yd, every 15-16 s | base list 63132 (target 15, 40, 50) | the same | E `8005 by 63132` in h..h+17 | M | = | fh-oboka |
| OB7 | Tan'sha drops The Finest Pelt 42300 for 42008 | base loot 63133 (-100; section 6 point 13: the template's `loot_id`) | the same | `.quest add 42008` (FALLBACK, the giver 61840 is outside), the gated kill, loot by a click with auto-loot: E `bag 42300=1 end` | M | = | fh-oboka |

## 1.9 Battlemaster Ubukaz (63131), "UB"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| UB1 | the aggro yell "The Frostmane be da strongest, be da fiercest! Dis be our home, you think you can mess wit us?" | base 6313102, TALK -1999990 | `rows:34`, `:66` (broadcast 6313102) | E `The Frostmane be da strongest` in p..a+4, mn 1 mx 1 | M | = (D8) | fh-ubukaz |
| UB2 | its sound 60710 | script_texts | broadcast | E `sound 2d 60710` in p..a+4, mn 1 mx 1 | M | = | fh-ubukaz |
| UB3 | Enrage 28131 under 25 %, once | base 6313101 | the same | `hp_to` 23 (h0, h): E `28131 by 63131` in h0..h+3; mx 1 in h0..d | M | = | fh-ubukaz |
| UB4 | his death counts for 42039 "Chieftain Ubukaz" | base `quest_template` (kill 63131 x1) | the same | `.quest add 42039` (FALLBACK: 63168 is outside); `trtq` waited up to 10 s after the kill: E `qlog done=1`; `.quest status` by a self pick: E `Quest ID: 42039 - [COMPLETE]` | M | = | fh-ubukaz |

## 1.10 The Tablet of Kaz'gan, "TB"

| # | Mechanic | Source | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|
| TB1 | with 42040 "A Grave Misunderstanding!" in the log, the player opens the tablet (lock 43, Open Kneeling) and gets 42326 | base `gameobject` 5030898, loot 2020339 (-100) | `.quest add 42040`, `.go object 5030898` (SETUP), `.gm off`, auto-loot, click: E `bag 42326=1 end` | M | = | fh-tablet |
| TB2 | without the quest the tablet gives nothing (flags 4 GO_FLAG_INTERACT_COND) | `upd 20260610134807:1248` | none: without the quest the client does not offer the click (benilla's `highlightable_flags`), so trt's click stops the run with NoAction, and `use` opens no loot either way (9.1 F1) | U | = | none |

## 1.11 The friendly NPCs and their quests, "FR", "QS"

| # | Mechanic | Source | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|
| FR1 | Ranix Crackbolt opens gossip 63190 "Woah now, there is no need for any hostilities between us. Let's keep it cool and calm." | `gossip_menu` 63190 -> `npc_text` 6319001 | walk into reach, `gossip_read('ranix')`: E `gossip=Woah now, there is no need` | M | = | fh-friends |
| FR2 | Ranix offers 42040 | base `creature_questrelation` | the same frame: E `A Grave Misunderstanding` in its quest list | M | = | fh-friends |
| FR3 | Evenpike lies dead-looking (APPEAR_DEAD, stand state 7) yet serves | base template / `creature_addon` | a shot at him, `watch = { entry = 63182 }` | E | = | fh-friends |
| FR4 | Evenpike ends 42006 "Searching for Archaeologist Evenpike" | base `creature_involvedrelation` | `.quest add 42006` (FALLBACK: 5384 is outside), click Evenpike, complete: E `qlog 42006 absent` and the reward read `quest done 42006` (trt's quest read) | M | = | fh-friends |
| FR5 | Evenpike starts 42007 "The Shattered Disc" and gives the disc 42299 | base `quest_template` (SrcItem 42299) | accept in the same frame: E `bag 42299=1 end` | M | = | fh-friends |
| FR6 | Ranix (faction 35) stands 19 yd from three hostile Undermarket Mercenaries (faction 16) | base | none: no world changes it; the card walks to him past them at GM off (5 yd aggro floor) | M | = | none |
| QS1 | 42007 ends at 5384 and 42006 starts there, outside the dungeon | base relations | none: outside map 822 | M | = | none |
| QS2 | 42006 and 42039 are Alliance only (races 589) | base `quest_template` | none: `.quest add` checks no race (Maraudon 9.1) | M | = | none |

## 1.12 The state after a load ("L")

Both worlds: `GenericInstanceData`, nothing in the C++ or the as_rows writes a slot; a dead Hailar stays dead by the core's saved
respawn (86400 s). With the AC7 prototype, a rows world writes slot 0 = 1 at his death (D7). Read on i2 / i3 only (unload delay 20000 ms;
1800000 on i1, w1, w2). Marks `out`, `in`.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| L1 | Hailar stays dead after a load | core respawn save | the same | `.go creature 2596345` (SETUP), `TargetByName('Hailar the Frigid')`: E `hailar=dead\|none` at in+12 | M | = | fh-reload |
| L2 | after the load the living ritualists cast no ritual | no living Hailar | SKIP_MISSING | F `41592 by 36519` and F `aura+ 63130 41592` in in..in+20 | M | = | fh-reload |
| L3 | the store across a load | slot 0 = 0 | slot 0 = 0; 1 with the AC7 prototype | `.debug instancedata 0` at in+14: E `Instance data 0 = 0\|Instance data 0 = 1` (records it; not a pass/fail) | M | D7 | fh-reload |

## 1.13 Trash, objects and areatriggers ("T", "X")

| # | What | Source | Class | Card |
|---|---|---|---|---|
| T1 | trash spell lists: 67 Cretin (Icerot Decay 33398), 63134 Leopard (Tendon Slice 4285), 63135 Ice Elemental (Frozen Mind 33397), 63136 Oracle (Healing Wave 913, target 15), 63137 Snowcaller (Frostbolt 837), 63139 Pathfinder (Shoot 15620 main ranged, 5-30 yd; Frost Shot 6984), 33027 Bear (Ice Claw 3130) | base `creature_spells` `upd 20260610134807:862-967` | M | none: base, the same rows on both worlds; KZ6 reads one of them |
| T2 | the six Tamers summon a Tamed Ice Claw Bear 33027 at spawn (8201, 33399) | base EventAI | M | none: base; a summon's spawn rule fires before `Map::Add`, no spawn line is read |
| T3 | Snowcaller Frost Armor 7300 out of combat every 40 min (6313701) | base | M | none: base |
| T4 | Berserker Enrage 8599 under 50 % (6313801) | base | M | none: base |
| T5 | 17 trash packs linked flag 3 (`upd 20260610134807:437-484`) | base `creature_linking` | M | none: base; KZ5, OB3, RT9 read the same mechanism |
| T6 | 15 patrol paths (2596362 ... 2596482), no waits, no scripts; wanderers | base `creature_movement` | M | none: base; no wait to zero in an evade |
| T7 | `creature_addon` emotes and stand states (the slaves' 233, kneels on 2596409-2596414, 2596465 emote 69), equipment | base | M | none: looks only |
| T8 | scales (Hailar 2.0, Ubukaz 1.4, Tan'sha 1.5, Leopard 0.8, Ice Elemental 1.1, Evenpike 1.15) | `upd 20260610134807:1215-1250` | M | none: looks only |
| T9 | the entry-96 "Frostmane Ritualist" (8, no script) and the Undermarket Mercenaries 19 (5, faction 16) | base | M | none: base |
| T10 | boss loot 63129 / 63130 / 63131 / 63133 | `upd 20260511053220:215257-215268` | M | none: loot (OB7 reads the one quest drop) |
| T11 | every spawn respawns in 86400 s | base | M | none: L1 reads Hailar's |
| T12 | 63133's tameable type flag, 33027's pet spell list 5796 | `upd 20260517045535` | M | none: a hunter's, not a dungeon mechanic |
| X1 | 5662 in: lands at -7522.73 -3588.76 on 822 | base `areatrigger_teleport` | M | fh-reload (`.gps` at in+2: E `Map: 822 (` literal) |
| X2 | 5663 out: lands at -5023.99 -1443.13 on map 0 | base | M | fh-reload (`.gps` at out+3: E `Map: 0 (` literal) |
| X3 | 5662's level 13 | base | M | none: One is 60 |
| X4 | the InstancePortal / Ghost Gate pairs | base `gameobject` | M | none: type 5, the triggers carry the move |
| X5 | eight Copper Veins | base | M | none: mining, outside module and rows |
| X6 | the Battered Chest (lock 57, loot 2280) | base | M | none: loot; lock 57's key or skill is section 6 point 9 |

## 1.16 Parity differences (D)

| D | What differs | C++ | Rows | Kind, severity | Seen by |
|---|---|---|---|---|---|
| D1 | Hailar's aggro and the ritualists | the link's `AttackStart` is empty: they stay out of combat | EventAI `AttackStart` from link flag 1 puts each in combat with One; they cannot move or hit, so One stays in combat after Hailar's death until all five die | **rows defect R1**, medium (no drinking, mounting or resting after the boss); fixed by fh-rows abefdbfe (flag 2) | RT8 (red only on a rows world on the older package) |
| D2 | after a ritualist's combat ends | `Reset` re-applies passive, no movement, no melee | `OnCombatStop` turns combat movement and melee back on; SPAWNED runs only at spawn / respawn: on the next pull it chases and swings | **rows defect R2**, medium (reachable after any wipe or evade with a ritualist in combat; every evade after D1); fixed by fh-rows abefdbfe (3651905) | RT11 (red only on a rows world on the older package) |
| D3 | the ritual's retry | 1 s after a failed cast; skipped while casting | CHECK_RESULT: the next event tick; NOT_CASTING | none: the cast never fails in play (one target, 100 yd) | nobody (RT15, U) |
| D4 | the half-health threshold | `HealthPercent() <= 50.0f` | `hp*100/max <= 49` (truncated; under 50 %) | none: differs only at exactly 50 %; the push goes to 48 % | HL3 holds both |
| D5 | the AI class at `.npc aiinfo` | `boss_hailar_the_frigidAI` / `npc_frostmane_ritualistAI` | `CreatureEventAI` | by design: the world proof | W2 |
| D6 | the restore's columns | | `rst:5-6` write `script_name` and `flags_extra` 0 (63130's never changed by the as_rows); the values equal the base, against the generator's rule "a restore puts back only the columns its migration sets" (CG D6) | restore note, low | nobody |
| D7 | the AC7 prototype, if a world carries it | nothing writes a slot; no cry | Hailar's death writes slot 0 = 1; ritualist rule 3651904 cries every 5 s under 822002 (on a C++ world the C++ AIs run, so neither fires) | lab prototype, not module parity; must not ride a release | L3 records it; section 6 point 3 |
| D8 | the base TALK steps of Kan'za, Ubukaz, Oboka | with script_texts ids -1999991 / -1999990 / -1999989 they still speak: `ScriptMgr.cpp:504-511` logs "out of range broadcast text id" and keeps the row, `ScriptCommand_Talk` -> `DoScriptText` says the line with its sound; three DB errors at load | the repoint to broadcast texts (`rows:65-67`): the same text, sound and yell, no error | none in game; the generator's comment ("the core logs and says nothing for them", `tier1_rows.py` A2) is wrong for this core | KZ1, UB1, OB1 (`mx 1`) equal |
| D9 | a ritualist hit, then left | `UpdateAI` never selects a target, so it never evades: it stays in combat with its wound | EventAI evades on an empty threat list and heals | **C++ (module) defect, FH2 item 1** if the read confirms, low | RT12 (red on C++) |
| D10 | a ritualist hit by One | `AttackedBy` / `AttackStart` empty: it never turns to One | the EventAI `AttackStart` sets its target to One; melee is off, so no SMSG_ATTACKSTART is sent and it never swings (`Unit::Attack` with meleeAttack false still sets the target and calls `CallAssistance`) | rows difference, low, kept by fh-rows abefdbfe | RT10 (`target 36519 -> player`, red on rows) |

Equal by construction: the six yells and sounds per emission (`DoScriptText` on both sides, the same text and sound id), Hailar's spell
list (run by `ScriptedAI::UpdateAI` and by EventAI), the ritual's target and range, the 822001 condition against the C++'s five guids
(the entry's only spawns), the base lists, links, quests, objects and triggers.

## 1.17 Under the loaded module (what the as_rows state adds on a C++ world)

| Rows the package writes | Acts on a C++ world? | Why |
|---|---|---|
| `ai_name` EventAI on 36519 / 63130 (`rows:21-22`) | no | the script found by name wins (`CreatureAISelector.cpp:45`); the EventAI rules of both entries never run |
| `flags_extra` NO_AGGRO on 36519 | yes, without effect | it bars assist and initiated attacks (`Creature.cpp:2338-2404`); the C++ ritualist is REACT_PASSIVE with an empty `MoveInLineOfSight` already |
| the Hailar and ritualist rules (`rows:41-62`) | no | their AI is the C++ |
| the repointed TALK steps of 63129 / 63131 / 63132 (`rows:65-67`) | yes | base EventAI entries; the same text and sound (D8), one DB error less at load |
| broadcast texts, condition 822001 | yes, inert | read only by the rules above |

Verdict: under the loaded module nothing doubles (unlike CG D2: the creature scripts replace the AI, so the rows rules cannot run beside
them). W2's AI name records whether a C++ world carries the package; the cards' clauses expect the same on both.

## 2. Existing cards (read)

| Old card | Covers | Measures what it claims? | Fate |
|---|---|---|---|
| a48c (115 lines, C++ on i2) | RT1, RT2, RT4 (at 2596499), HL1, HL3, HL5, RT5 (combat log only), RT6 | partly: no world proof (no W1 / W2; the header assumes the world); the pull and the half push are GM `.damage` with a hop to Hailar under GM; the half line has no window end; no sound, no spell list, no D1 / D2 read | removed: rewritten into fh-hailar and fh-ritualists |
| a48i3 (108 lines, rows on i3) | the same | the same; the twin form is gone | removed: rewritten into fh-hailar and fh-ritualists |

Rewritten 2 (fh-hailar, fh-ritualists), new 6, removed 2 (none kept). `MAP.tsv` lines 168-169 and `INDEX.md` lines 346-347 go with them.

## 3. Gap classes (every E and U line)

- **E** (1): FR3 (Evenpike lies dead-looking: the dynamic dead flag is on the wire only as a field, a person judges the pose).
- **U** (2): RT15 (a failed ritual cast cannot be forced, and a creature's failed cast is not on the wire); TB2 (the client does not
  offer the click without the quest, so a card cannot send it; neither the wire nor Lua reads the per-player activate bit; 9.1 F1).

## 4. Party spec

One alone (`party = ["One"]`, `group = false`), a level 60 warrior, `.god on` in the Setup. GM only for the setup and the reads
(`.gm on/off`, `.god on`, `.instance unbind 822`, `.go creature|object|xyz`, `.damage`, `.quest add`, `.quest status`,
`.debug instancedata`, `.npc aiinfo`, `.gps`), each that stands in for a player act marked `# FALLBACK`. No bot commands.

## 5. Card plan (8 cards)

| Card | Group | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|
| fh-hailar | `Hailar` | i2 (or i1 / w2) | i3 (or w1) | Setup; Pull; Half; Death | W1, W2, RT1, RT2, HL1-HL8, RT3, RT5, RT6, RT8, RT14 | 160 s |
| fh-ritualists | `Hailar` | i2 | i3 | Setup; Sight; Hit; Evade | W1, W2, RT1, RT2, RT4, RT7, RT9-RT13 | 140 s |
| fh-kanza | `Kanza` | i2 | i3 | Setup; Pull; Death | W1, W2, KZ1-KZ6 | 100 s |
| fh-oboka | `Oboka` | i2 | i3 | Setup; Pull; Half; Loot | W1, W2, OB1-OB7 | 150 s |
| fh-ubukaz | `Ubukaz` | i2 | i3 | Setup; Pull; Enrage; Death | W1, W2, UB1-UB4 | 110 s |
| fh-tablet | `_dungeon` | i2 | i3 | Setup; Open | W1, W2, TB1 | 50 s |
| fh-friends | `_dungeon` | i2 | i3 | Setup; Ranix; Evenpike | W1, W2, FR1-FR5 | 90 s |
| fh-reload | `_dungeon` | i2 only | i3 only | Setup; Done; Out; In; Reads | W1, W2, L1-L3, X1, X2 | 150 s (+ the wait) |

Every card runs on both worlds. Expected reds: fh-ritualists RT10 on rows (D10, kept by fh-rows abefdbfe) and RT12 on C++ (D9, FH2
item 1); fh-hailar RT8 and fh-ritualists RT11 only on a rows world still on the package before abefdbfe (D1, D2). Everything else is expected green on both; a rows world needs the as_rows (W2 says so), and fh-kanza,
fh-oboka and fh-ubukaz read the same yell on a world without it (D8).

### 5.1 Card spec for `fh_cards.py`

Write `test-cases/Frostmane-Hollow/fh_cards.py` on the pattern of `Crescent-Grove/cg_cards.py` (and `Maraudon/ma_cards.py`,
`Gnomeregan/gn_cards.py`): `jstr` ... `render`, `write_card`, `update_map`, `pick_alive`, `gm_kill`, `kill_around`, `hp_to`,
`new_instance`, `lab_proof`, `gossip_read`, `engage_at_spawn`, `esc`, `EC`, `FERR`. `OUTSIDE`, `UNBIND`, `ENTRANCE` as in 1.3. Each
card's `[card]`: `dungeon = "Frostmane Hollow"`, `suites = ["Frostmane Hollow"]`, `covers = ["modules/mod-frostmane-hollow/"]`,
`depends` = the module, `rows:FrostmaneHollow`, `trt:crates/trt/`; a header comment naming its C++ run and its rows run (5). Quotes cite
the row ids. English text. `retire` removes `Hailar/a48c`, `Hailar/a48i3` and their `MAP.tsv` / `INDEX.md` lines.

Rules every card keeps (the lessons of GN / MA / CG 9.x):
- **Setup premises, said.** The unbind answered from outside (a new instance), W1 (`Instance data 0 = 0`), W2 (either class), the
  unit's `seen <entry> hp` at its hop. W1's and W2's replies are waited for (`wait_for`, 20 s) and their premise windows are 22 s: i3
  stalls 6-7 s (CG 9.4). W2's pick is followed by a `.gps` round trip (the barrier) before `.npc aiinfo`. A premise failure is "nelze
  posoudit".
- **Matchers fit both modes.** A chat clause holds the literal both `DoScriptText` sources carry (script_texts and broadcast texts have
  the same string, `rows:30-39` against `upd 20260610134807:1256-1271`); a sound is `sound 2d N` on both; a spell is `X by Y`
  (triggered ones, like OB6's 8005, never `start`); the AI class premise holds both class names as alternatives.
- **The pull is at the spawn.** `.go creature <guid>` with GM on (no aggro, off every threat list), mark `p`, then `.gm off` there is
  the pull (the unit stands at 0 yd); `wait_for` the first `attack start by <entry>` sets `a`; the GM hit `.damage 1 1 585` after
  10 s without it is the FALLBACK (`pull_loops`). No `.gm off` before `p` (MA 9.1 finding 1); no `.gm on` inside a fight unless the
  step means the evade (GN 9.1 finding 1: GM on drops One from every threat list). A GM sees hidden units.
- **Lines before a window.** A line that can come just before a step's first mark (a yell on the pull's first tick, Tan'sha's shout
  inside `hp_to`) is read from the chat memory (`trtheard`) in the step that follows, never by a window that might open late.
- **Names.** trt replaces the whole words One / Two / Three in card strings; no Frostmane Hollow unit or line holds one, but every unit
  name goes through `esc` anyway. 'Frostmane Ritualist' is picked from Hailar's room only (entry 96 shares the name, 1.1).
- **Kills.** `hp_to` pushes to 48 % for a 50 % rule and 23 % for a 25 % rule (the client rounds up). Hailar's push is one GM hit of 1850
  (the five channels heal 750 a second, so a48's 1400 a tick never converges; 9.1 F3). The boss's death is a gated kill (`until` on `UnitName('target')`,
  `.damage <health_max> 1 585`, FALLBACK). Units the card does not fight die by `gm_kill` (FALLBACK). `.respawn` is never used.
  An object is read by the wire's `go+` / `go-` or by the bag, never by `.gobject near`.
- **Timers.** No `creature_movement` wait is read; no summon's spawn line is read.
- **Spells the boss may never cast** are U, not M (none here but RT15).
- FERR from Setup in every card; `.god on` One never dies: no kill line of a boss is read.

**fh-hailar** (W1, W2, RT1, RT2, HL1-HL8, RT3, RT5, RT6, RT8, RT14), timeout 320. C++ run i2, rows run i3.
- Setup: `OUTSIDE`, `UNBIND`, `ENTRANCE` (new instance, mark `in`), W1, `.go creature 2596345` (SETUP hop, GM on), W2 at Hailar,
  premises RT1 (`seen 36519 hp` mn 5 mx 5, wh..wh+12) and `seen 63130 hp`, 4 s held; RT2 (wh..wh+12) is read by "Pull" (9.1 F2).
- "Pull": still on his spot, mark `p`, `.gm off` (the pull), `wait_for` `attack start by 63130` (mark `a`), hold to a+34 (`{ melee =
  true }`; the five channels keep him full). Checks: HL1, HL2, HL7, HL8; RT5 and RT6 open here and run to `dk`.
- "Half": one GM hit of 1850 (mark `h0`), `wait_for` `hp- 63130` (mark `h`), hold to h+6 (`dk`). Checks: HL3, HL4 (h0..dk), RT3.
- "Death": mark `dk`, the gated kill (mark `d`), `.gps` at d+5, Lua `combat=` at d+8, hold to d+10. Checks: HL5, HL6, RT8, RT14, the
  RT5 / RT6 forbids end at `dk`.

**fh-ritualists** (W1, W2, RT1, RT2, RT4, RT7, RT9-RT13), timeout 300.
- Setup: new instance, W1, `.go creature 2596345` (SETUP), W2 at Hailar, the RT1 premise, 4 s held.
- "Sight": RT2 (wh..wh+12, 9.1 F2); `.go creature 2596501` (SETUP), pick the nearest 'Frostmane Ritualist', `.gps` barrier,
  `.npc aiinfo`. Checks: RT2, RT7.
  Then on 2596501's spot (14.1 yd from Hailar, outside his 5 yd floor), `.gm off` (mark `r`), 10 s, Lua `r_near combat=`, `.gps`
  at r+11. Checks: RT4.
- "Hit": the same pick, `.damage 100` (mark `k`; FALLBACK for a swing), hold 10 s (`.gps` at k+10). Checks: RT9, RT10 (with D10's target line).
- "Evade": `.gm on` (mark `ev`: every unit drops One and Hailar goes home), wait 14 s, pick 2596501 by name at its spot, `.gps`
  barrier, `.npc aiinfo`; Lua `rit combat=<UnitAffectingCombat> hp=<full|n/max>` at ev+15. Checks: RT11, RT12, RT13.

**fh-kanza** (W1, W2, KZ1-KZ6), timeout 220.
- Setup: new instance, W1, W2 at Hailar, `.go creature 2596344` (SETUP), `seen 63129 hp` and `seen 63137 hp` mn 2 premises.
- "Pull": mark `p`, `.gm off`, `wait_for` `attack start by 63129` (`a`), hold to a+18. Checks: KZ1-KZ6.
- "Death": the Snowcallers by `gm_kill` (FALLBACK), the gated kill of Kan'za.

**fh-oboka** (W1, W2, OB1-OB7), timeout 300.
- Setup: new instance, W1, W2 at Hailar, `.quest add 42008` (FALLBACK), `trtq` premise `qlog done=nil`, a pelt left in the bag deleted,
  `.go creature 2596338` (SETUP), `seen 63132 hp`, `seen 63133 hp` premises.
- "Pull": mark `p`, `.gm off`, `wait_for` `attack start by 63132` (`a`), hold to a+26. Checks: OB1-OB4.
- "Half": `hp_to('Tan''sha the Sleek', 48, 'h0', 'h')`, hold to h+17 (Oboka alive; One is feared about 8 s). Checks: OB5, OB6.
- "Loot": auto-loot on, the melee hold on Tan'sha (9.1 F7), the gated kill of Tan'sha (mark `d`), the hold off, click her corpse, a bag scan until 42300 (14 s);
  Oboka by `gm_kill`. Check: OB7.

**fh-ubukaz** (W1, W2, UB1-UB4), timeout 260.
- Setup: new instance, W1, W2 at Hailar, `.quest add 42039` (FALLBACK), `trtq` premise `qlog done=nil`, `.go creature 2596335`
  (SETUP), `seen 63131 hp` premise.
- "Pull": mark `p`, `.gm off`, `wait_for` `attack start by 63131` (`a`), hold to a+8. Checks: UB1, UB2.
- "Enrage": `hp_to('Battlemaster Ubukaz', 23, 'h0', 'h')`, hold to h+4. Check: UB3.
- "Death": the gated kill (`d`), `trtq` waited for (1 s x 10), the log dumped, `.quest status` by a self pick. Checks: UB3's mx, UB4.

**fh-tablet** (W1, W2, TB1), timeout 150.
- Setup: new instance, W1, W2 at Hailar, a 42326 left in the bag deleted, `.quest remove 42040`, `.go object 5030898` (SETUP),
  `kill_around` 12 yd (FALLBACK: Berserkers stand 11-17 yd off), `.gm off`, auto-loot on.
- "Open": `.quest add 42040` (FALLBACK: Ranix's offer is fh-friends' FR2), `trtq` premise, click (mark `t1`), a bag scan until 42326
  (14 s). Check: TB1.

**fh-friends** (W1, W2, FR1-FR5), timeout 200.
- Setup: new instance, W1, W2 at Hailar.
- "Ranix": `.go creature 2597325` (SETUP), `.quest remove 42040` (9.1 F6), `.gm off`, step back into gossip reach by the runner's walk, `gossip_read('ranix')` (the text
  and the quest titles). Checks: FR1, FR2.
- "Evenpike": `.gm on`, a 42299 left in the bag deleted, `.quest remove 42007`, `.quest add 42006` (FALLBACK), `.go creature 2597323`
  (SETUP), `.gm off`, a shot with `watch = { entry = 63182 }`, click him, complete 42006, accept 42007, bag scan. Checks: FR3, FR4, FR5.

**fh-reload** (W1, W2, L1-L3, X1, X2), timeout 420, i2 / i3 only.
- Setup: new instance, W1, W2 at Hailar.
- "Done": still at Hailar (GM on), his `gm_kill` (FALLBACK: his fight is fh-hailar's), premise `hailar=dead`.
- "Out": `ENTRANCE` (SETUP hop back), `.gm off`, `walk_to` -7515.4 -3590.9 (5663), `until` not `IsInInstance()` (mark `out`), `.gps`
  at out+3. Check: X2.
- "In": wait 25 s outside (the 20 s unload), `walk_to` -5020.4 -1449.4 (5662), `until` `IsInInstance()` (mark `in`), `.gps` at in+2.
  Check: X1.
- "Reads": `.go creature 2596345` (SETUP), `TargetByName('Hailar the Frigid')` -> `hailar=dead|none` at in+12, `.debug instancedata 0`
  at in+14, hold to in+20. Checks: L1, L2, L3.

## 6. Open SELECTs (the lab, read-only)

Fourteen points, in the port notes; answers to the port notes, then a
section 9.x here. Points 1-3 matter first.

1. `creature_template` (`ai_name`, `script_name`, `spell_list_id`, `flags_extra`, `faction`, `npc_flags`, `unit_flags`, `health_max`,
   `loot_id`, `gossip_menu_id`) of 19, 51, 67, 82, 96, 108, 33027, 36519, 63129-63139, 63182, 63190 on i1, i2, w2, i3, w1: which
   worlds carry `frostmane_hollow_as_rows.sql`.
2. `map_template` 822 `script_name` per world; the startup log lines: the module's "registered" / "disabled" line, any "script not
   found" line for `boss_hailar_the_frigid` / `npc_frostmane_ritualist`, and the three "out of range broadcast text id (dataint =
   -19999xx" lines (D8, KZ7) per world.
3. `conditions` 822001 / 822002, `instance_data_slot` WHERE `map` = 822, `creature_ai_events` 3651904, `creature_ai_scripts` 3651904
   and 6313003 priority 1 (command 37), per world: which worlds carry the AC7 prototype (D7, L3).
4. `creature_ai_events` / `_scripts` WHERE the creature is 82, 36519, 63129-63138, per world (8201, 6312901, 6313001-6313003,
   6313101, 6313102, 6313201, 6313301, 6313701, 6313801, 3651901-3651904).
5. `broadcast_text` 6312901, 6313001-6313003, 6313102, 6313201, 6319001 and `script_texts` -1999989 to -1999994 (text, type, sound)
   per world.
6. `creature_linking` WHERE `master_guid` IN (2596345, 2596344, 2596338) (`flag`) per world (R1 changes the five ritualists' flag).
7. `creature` 2596335, 2596336, 2596338, 2596344, 2596345, 2596499-2596503, 2596505, 2596507, 2597323, 2597325 (position,
   `spawntimesecsmin/max`) per world; `creature_addon` 2597323.
8. `creature_spells` 63129, 63130, 63132, 63133, 63137 (timers, `castTarget`, `targetParam1/2`, `castFlags`; any lab change).
9. `gameobject` 5030898 / `gameobject_template` 2020339 (`flags`, `data0` lock, `data1` loot), `gameobject_loot_template` 2020339;
   `gameobject` 5030830 / template 2849 (lock 57: its key or skill).
10. `quest_template` 42006, 42007, 42008, 42039, 42040 (`RequiredRaces`, `MinLevel`, `ReqCreatureOrGOId*`, `ReqItemId*`, `SrcItemId`)
    and `creature_questrelation` / `_involvedrelation` for 63182, 63190, 5384, 61840, 63168.
11. `areatrigger_teleport` / `areatrigger_template` 5662, 5663 per world.
12. `gossip_menu` 63190 and `npc_text` 6319001 (FR1's line).
13. `creature_loot_template` 63133 (42300) and the `loot_id` of 63129-63133 (the 20260510092659 dump has 0: OB7 needs it set).
14. `spell_template` 41592 (`channelInterruptFlags`, effect 1, the periodic amount and period), 16803, 8406, 6141, 837, 3143, 19134,
    8005, 28131 (`castingTimeIndex`, `rangeIndex`, `durationIndex`): one world.

`Instance.UnloadDelay` is known (20000 on i2 / i3, 1800000 on i1 / w1 / w2): no SELECT.

## 7. Notes for the first runs (guesses, said)

- Pulls at the spawn: Kan'za's Snowcallers (3.2 yd) and Tan'sha (2.8 yd) stand inside One's 5 yd floor, so KZ5 / OB3 cannot tell the
  link from proximity; both come either way, and the link is base data on both worlds.
- Hailar's push: one GM hit of 1850 (9.1 F3). A crit (2775) still leaves 16; a full resist would leave no `hp-` line and the
  `wait_for` runs out (HL3 red with no `hp- 63130` after h0 names it).
- Flash Freeze stuns One; the melee hold may stall for its duration. Tan'sha's Intimidating Shout fears One for some seconds: the Loot
  step waits it out before the corpse click.
- RT8 on C++ assumes no ritualist enters combat in the fight. One way it could: a ritual re-cast while Hailar fights puts that
  ritualist in combat (`Spell.cpp:1849-1863`), and with D9 it would never leave. The endless channel starts before the pull, so no
  re-cast is expected; a red RT8 on C++ with a `41592 by 36519` line inside p..d names this path. The channel is a positive aura, so
  its heal ticks add no combat either (9.1).
- RT12 / D9 is read, not assumed: if the C++ ritualist does leave combat (a core path not found in this read), RT12 is green and FH2
  item 1 drops.
- RT11 on C++: the hit ritualist may still be in combat at ev+15 (D9); its AI flags were never reset, so `off` / `off` holds either way.
- W2's class strings: MSVC (i1-i3) prints `class mod_frostmane_hollow::...::boss_hailar_the_frigidAI`, GCC (w1 / w2) a mangled name;
  the clause matches the substring.
- FR4 / FR5: whether the benilla client opens the quest frame on a unit with the dead dynamic flag. If the click is refused, the step
  is a card question (a `.quest complete` FALLBACK would hide it; not taken without a run).
- TB2: no card (9.1 F1): the client does not offer the click without the quest.
- OB7: needs `loot_id` 63133 set on the world (section 6 point 13); a red on both worlds with a base `loot_id` 0 is base data, not
  module or rows.
- Eight cards make eight new instances: `CheckInstanceCount` exempts a GM and every card enters under `.gm on` (GN 9.1).

## 8. Coverage check (Opus, 2026-11-02)

Board task FH1 box 1. An independent inventory of map 822 from the base SQL and every update (map 822 is wholly `upd 20260610134807`;
no later file touches it): every `creature` entry spawned on 822 (20 entries, 148 spawns), its `ai_name`, `script_name`, spell list,
linking, addon, path; every `gameobject` on 822 with a lock, loot or flag; `areatrigger_teleport` to or from 822; the quests that count
a map-822 unit or item; Ranix's menu; against the module C++ (two creature scripts) and the d6 as_rows at 32089a717.

### 8.1 Every row to its card

Read by a card: W1, W2, HL1-HL8, RT1-RT14, KZ1-KZ6, OB1-OB7, UB1-UB4, TB1, FR1-FR5, L1-L3, X1, X2 (52, FR3 by a shot).
No card: HL9, KZ7, FR6, QS1, QS2, T1-T12, X3-X6 (21, each with its reason), RT15 and TB2 (U).

### 8.2 Rows defects and module defects

- **Rows defect R1 (D1)**: the five ritualists' link flag 3 makes Hailar's aggro call their EventAI `AttackStart`. Fix in the
  generator: the as_rows sets `creature_linking.flag` = 2 (FLAG_TO_AGGRO_ON_AGGRO only) for guids 2596499-2596503, the restore puts 3
  back. On a C++ world it changes nothing (the C++ `AttackStart` is empty); a hit ritualist still pulls Hailar (RT9).
- **Rows defect R2 (D2)**: a rule 3651905 EVENT_T_LEAVE_COMBAT (30) under 822001, steps COMBAT_MOVEMENT 0 and MELEE 0 (the
  3651901 steps), so every combat stop re-applies what `OnCombatStop` undoes (`CreatureEventAI.cpp:600-615` runs it right after).
- **Generator note (D8)**: `tier1_rows.py` A2's comment on the base TALKs is wrong for this core (they speak, with a DB error at load);
  the repoint stays (it removes the error). **Restore note (D6)**: `frostmane_hollow_restore.sql` should put back `ai_name` only (and
  R1's flag), as CG's restore does now.
- **FH2 (module), a fix on a branch off fork/1181dev**:
  1. (D9, if RT12 confirms) `npc_frostmane_ritualistAI::UpdateAI` never runs target selection, so a ritualist once hit never evades
     and keeps its wound. Fix: when it is in combat with an empty threat list, `EnterEvadeMode()` (its `Reset` keeps it passive), the
     channel kept.
- AC7 (D7): a lab prototype; section 6 point 3 says where it sits. No card fails on it; L3 records it.

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`), the ten questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | every yell and sound has `mn 1 mx 1`; RT5 / RT6 / RT10 fall on one swing, one step or one lost aura; RT8, RT11, RT12 and RT10's D10 line are built to fall; L1 / L2 fall if the respawn save breaks |
| 2. GM-set vs played | played: every pull (GM off at the spawn), the sight test, the walk out through 5663 and in through 5662, the gossip, the quest frame, the tablet's and the corpse's clicks. GM-set: the pushes, the kills, the ritualist hit, the evade (`.gm on`), the quests by `.quest add` |
| 3. places a player cannot reach | none: every hop is to a spawn or an object in a door-less dungeon; no computed stand point |
| 4. which world | W2 (the AI class and the AI name) in every Setup; W1 proves the store; the header names each card's C++ and rows run |
| 5. shortcut kills | Hailar is fought to a+34 and through the half; Kan'za to a+18; Tan'sha through her half; Ubukaz through his enrage; then gated kills |
| 6. anchored windows | every window hangs on `in`, `p`, `a`, `h0`, `h`, `dk`, `d`, `r`, `k`, `ev`, `t1`, `out`, `wh` (RT1, RT2) set by the act or a `wait_for` |
| 7. scaled | nothing scaled |
| 8. what the card does not see | FR3's pose (a shot); RT15 and TB2 (U); the channel beams (RT2 reads the aura instead) |
| 9. console errors | FERR from Setup in every card; D8's DB errors fall at load, before any card |
| 10. staleness | `depends` = the module, `rows:FrostmaneHollow`, `trt:crates/trt/` |

## Mechanic count

75 rows: M 72 (51 read by a card, 21 with no card: HL9, KZ7, FR6, QS1, QS2, T1-T12, X3-X6), E 1 (FR3, read by a shot), U 2 (RT15,
TB2; 9.1 F1).
The two old cards read 8 of the 75 (RT1, RT2, RT4, RT5, RT6, HL1, HL3, HL5) with no world proof. 8 cards (fh-hailar, fh-ritualists,
fh-kanza, fh-oboka, fh-ubukaz, fh-tablet, fh-friends, fh-reload): 2 rewritten (fh-hailar and fh-ritualists from a48c / a48i3), 6 new;
the 2 old cards removed. D1 and D2 are rows defects (R1, R2), fixed by fh-rows abefdbfe and read by RT8 and RT11; D10 a kept rows
difference, read red on rows by RT10; D9 a module defect candidate (FH2 item 1), read red on C++ by RT12; D3-D8 have no failing read.

## 9. Reviews

### 9.1 Opus review (2026-11-02, FH1 box 2)

The eight cards of 4ca8b670c read against this sheet, the gaps checklist, the port notes, the module C++, the
fh-rows package at trt abefdbfe and the core (Unit, Spell, CreatureEventAI, CreatureLinkingMgr). Fixed in `fh_cards.py`; lint and every
`--dry` clean.

| # | Finding | Blocking | Fix |
|---|---|---|---|
| F1 | fh-tablet's Closed step clicks the tablet without 42040. The tablet's GO_FLAG_INTERACT_COND leaves it unclickable to the client without the quest (benilla `highlightable_flags`), so trt's click answers NoAction and stops the run; `use` sends CMSG_GAMEOBJ_USE but a chest's `Use` opens no loot, so a TB2 forbid could never fall | yes | the Closed step is gone; TB2 is U (section 3); fh-tablet keeps `.quest remove 42040` in its Setup and TB1 in Open |
| F2 | fh-hailar and fh-ritualists put the hop to Hailar, W2 and the RT1 premise in a "Ritual" step that is not a control: a world that cannot be told would not stop the other steps | no (a wrong world reads as reds, not as `nelze posoudit`) | the hop, W2 and RT1 are back in the control Setup (held 4 s past its `.npc aiinfo`); RT2 is read from the Setup's mark `wh` (wh..wh+12, inside the Setup) by the first later step, Pull / Sight, so a missing ritual is still red; the s-marks renumbered |
| F3 | Hailar's push was 1600 every second in a loop: two hits queued in an i3 stall (3200) kill him (2791), and after one hit the rows' 500 ms HP read can find him back at 58 % | yes (HL3 / RT3 on i3) | one GM hit of 1850, then `wait_for` `hp- 63130` (mark `h`): 941 left; the worst heal before the rows' next read (450) leaves 1391, under its 1395 (49 %); a crit leaves 16. SHEET 7's 1400 every 2 s never converges (700 a second against 750), so the builder was right to leave it |
| F4 | RT8 and RT11 were "expected red on rows until R1 / R2"; fh-rows abefdbfe fixes D1 (link flag 2) and D2 (3651905) | no | quotes, headers, 1.6, 1.16 and section 5: green on a rows world with abefdbfe, red only on one still on the older package. RT8 on C++ holds: no re-cast while channelling, the positive channel adds no combat, its heal ticks' threat assist touches no list |
| F5 | D10 (fh-rows, kept): a hit rows ritualist targets One with melee off, so no `attack start by 36519` is sent and RT10 could not see it | no | RT10 gains F `target 36519 -> player` in k..kg, named "expected red on rows: D10"; D10 added to 1.16 |
| F6 | fh-friends never drops 42040, so after fh-tablet Ranix no longer offers it and FR2 goes red | yes (any order where fh-tablet runs first) | `.quest remove 42040` on One before the Ranix click (GM on, before `.gm off`) |
| F7 | fh-oboka clicks Tan'sha's corpse wherever the fear left One: an OutOfRange click stops the run | yes, when the fear ends far | the melee hold on Tan'sha before her kill walks One into her reach; the hold off after it, then the click |
| F8 | fh-hailar's HL7 window (mn 2 in a..a+31) misses a second Flash Freeze at 28 s behind a Frostbolt cast (3 s) | no (a false red) | the window a..a+33, the hold to a+34 (`hold_marks(4, 30)`) |

Checked and kept: Kan'za's (a+20) and Oboka's (a+28) holds fit their windows (KZ4 to a+18, OB4 to a+26); Ranix's `step_back 3` leaves
his model and stays in reach, the Mercenaries 16 yd or more away; the quest picks by race (42006 / 42007 Alliance, the `ally=1`
premise; the kill and loot credits check no race); no unit or line holds One / Two / Three; every early line is read from a window that
opens at `p`, `h0` or `d` before its act; every stand point is a spawn, an object or a trigger target with a known z; every header names
its C++ and rows run; RT13 holds on both worlds (the evade removes 41592, which interrupts each caster's channel, `Unit.cpp:4414`, so
they re-cast); fh-reload's In-step forbids sit 500 yd from Hailar and are harmless.

Risks for the first lab round: Evenpike's click (FR3-FR5) on an APPEAR_DEAD unit, which benilla may treat as a corpse; Ubukaz's 1700
hit crits (2550) past his 2147 and kills him (a warrior's spell crit is near 0); Tan'sha's corpse inside the click's reach after the
melee hold (her combat reach is not on the sheet); the Half push on a stalled i3 (one hit only, but the rows' HP read is a 500 ms tick).

### 9.2 Round 1 (the lab’s r81, cards 58949d79f, 2026-11-02)

C++ i1-20261102-071600, rows i3-20261102-071558, fh-reload i2-20261102-071558. Green on both modes: fh-hailar, fh-oboka, fh-ubukaz,
fh-tablet, fh-reload, fh-friends.

| # | Card, step | Read | Fix |
|---|---|---|---|
| R1 | fh-ritualists Evade, RT12 clause 2 | red on both: the pattern `rit hp=full` cannot match the line `rit combat=nil hp=full` | a card fault: the pattern is `hp=full` |
| R2 | fh-ritualists Evade, RT12 clause 1 (C++) | red, as expected: the C++ ritualist never leaves combat (D9) | a module defect, FH2 item 1 |
| R3 | fh-ritualists Hit, RT10 (rows) | green: the ritual channel keeps Hailar as the cast target, so D10's target change to One sends no line | the quote and header no longer expect a red; no D10 delta (fh-rows-2 GO 74b5cb1b) |
| R4 | fh-kanza Death | cannot judge on both: the second Snowcaller kill found no living Snowcaller, the pick tabbed on and the GM hits killed Kan'za before mark `d` | `kill_named`: the pick gives up with no hit when no living Snowcaller is found, and the hit's `until` says only while the target is a living Snowcaller |
