# Maraudon (map 349): the audit sheet

Opus 5.5, 2026-11-02 (board MA1 box 1, EPIC10.9). Same structure as `test-cases/ZulFarrak/SHEET.md`.
The sheet behind `ma_cards.py` (section 5.1 is its spec). Row ids (CC3, CE11, NX5 ...) are cited in the quotes of the generated cards;
D-numbers are the parity differences of section 1.16. It covers the whole dungeon: every boss (Noxxion, Razorlash, Lord Vyletongue,
Celebras the Cursed, Landslide, Tinkerer Gizlock, Rotgrip, Princess Theradras, the rare Meshlok the Harvester, the khans' spirits
Maraudos and Veng), every instance event (the Celebras redemption, the escort of quest 7046 and its timeout, the larva spewer, the
corrupted vines, the state after a load), every scripted NPC (Celebras the Redeemed, Zaetar's Spirit, Noxxion's Spawn, the Corrupt
Forces of Nature, the Noxxious Scion), every scripted object (the Incantation of Celebras tome, the Celebras Blue Aura, the staff
creator, the larva spewer, the Vylestem Vines) and every areatrigger on map 349.

Research only, no run, no MySQL. Live-only facts are open SELECTs in section 6 (the port notes in the maintainer
repo; answers to the port notes). Sources:

- **C++** = `modules/mod-maraudon/src/` (this worktree, tc/ma-cards at 6ba09a883): `cc` = `boss_celebras_the_cursed.cpp`, `cs` =
  `celebras_spirit.cpp` (the Redeemed's escort, `npc_escortAI`, and the tome), `inst` = `instance_maraudon.cpp` (slots 0 and 1, the larva,
  the vines, `Load`), `nx` = `boss_noxxion.cpp`, `ls` = `boss_landslide.cpp`, `pt` = `boss_princess_theradras.cpp`. Entry point
  `mod_maraudon_loader.cpp:25-30` calls six `AddSC_*`; seven names are registered: `celebras_the_cursed` (`cc:110`), `boss_landslide`
  (`ls:97`), `boss_noxxion` (`nx:141`), `boss_princess_theradras` (`pt:135`), `instance_maraudon` (`inst:219`), `celebras_spirit`
  (`cs:249`, with `QuestAccept`), `go_book_celebras` (`cs:255`, `GOHello`). `selectAI` asks the script by name first: on a C++ world no
  EventAI row of a scripted creature runs.
- **rows** = d6 307ee7c97 (fork/trt/d6-dynamic-windows), `sql/d6/maraudon_as_rows.sql` (114 lines, cited `rows:<line>`, trt generator
  `scripts/tier2/maraudon.py`) with `maraudon_restore.sql` (18 lines), and `sql/d6/maraudon_celebras_as_rows.sql` (205 lines, cited
  `cr:<line>`, generator `scripts/tier2/maraudon_celebras.py`) with `maraudon_celebras_restore.sql` (37 lines). On a rows world map
  349 keeps `script_name` `instance_maraudon`, finds no script and runs `GenericInstanceData` (`ScriptedInstance.h:85-125`,
  `InstanceData.cpp:57-112`): every slot is stored as written and saved with its typed mark (B221).
- **Core**: `src/game/Spells/SpellEffects.cpp:1901-1909` (the larva spewer's disarm hook), `src/game/AI/ScriptedEscortAI.cpp` (the
  escort base: `EnterEvadeMode` `:197-211`, `ResetEscort` `:332-343`), `CreatureGroups.h:29-32` (group flags).
- **Same on both sides**: core `sql/base/tw_world_*.sql` plus `sql/database_updates/world` (cited `base:<table> <id>`): `creature`,
  `creature_template` (final values after 20260510092659), `creature_ai_events` / `_scripts`, `creature_spells`, `creature_groups`,
  `pool_*`, `gameobject`, `gameobject_template`, `areatrigger_*`, `broadcast_text`, `gossip_*`, `conditions`, `quest_template`,
  `map_template` 349 (`script_name` `instance_maraudon`, 20260511211643:4607).
- **Old cards** = `Maraudon/Celebras/{a07,a07-d6,a07i3,a41,a41c,ar08}` (all read; section 2).

World convention: ONE card per mechanic, the same file run twice by the lab, on a C++ world (mod-maraudon loaded) and on a
rows world (the module not loaded, both as_rows applied). The world picks the mode; the card neither cleans nor switches it: no
`module load/unload` line, no clean/restore SQL, no `.reload`, no `[env] d6` pin, no `c` twin. The C++ is the reference: both runs expect
the C++ behaviour; a red rows run beside a green C++ run is a rows defect (section 8.4), never worked around in a card. A premise failure
is "nelze posoudit", not red.

**World proof.** The module owns these AI classes: `celebras_the_cursedAI` (12225), `celebrasSpiritAI` (13716, an `npc_escortAI`),
`boss_noxxionAI` (13282), `boss_landslideAI` (12203), `boss_ptheradrasAI` (12201). On a rows world all five answer `CreatureEventAI`
(`rows:15-18`, `cr:19`). A card that reads one of them carries a GM `.npc aiinfo` at that unit and a premise that accepts either line,
`<C++ class>|CreatureEventAI`. The cards whose mechanic has no AI class of its own (the larva, the vines: the instance script) take the
proof at Noxxion; ma-reload takes it at the Cursed. The module is one switch.

**Slots a card may read.** The C++ `GetData` (`inst:107-120`) answers 0 (the larva spewer) and 1 (Celebras) and returns 0 for everything
else; the rows world's generic store answers every slot. Only slots 0 and 1 are read, and slot 0 only where both worlds store the same
value (3; never 1, D1).

Classes: **M** measurable (wire / chat / trt.log / Lua / GM read, a value a clause can hold), **E** eyes (a shot a person judges),
**U** unobservable (the reason given). Parity: `=` the same on both worlds, or a D-number. Column "Card": the card that reads the row, or
"none" and why.

## 1. Inventory

### 1.1 Units (map 349)

| Unit | Entry | Spawn guid | Position | HP | AI |
|---|---|---|---|---|---|
| Noxxion | 13282 | 54445 | 1130.4 -191.3 -80.0 | 23914 | C++ `boss_noxxion`; rows 1328201-1328204 (`rows:41-44`); template faction 16 |
| Noxxion's Spawn | 13456 | summoned (Noxxion's aside) | within 8 yd of Noxxion | 913 | base only |
| Razorlash | 12258 | 54474 | 978.9 -10.2 -62.5 | 21844 | base EventAI 1225802, list 122580 |
| Lord Vyletongue | 12236 | 54579 | 748.9 -219.6 -47.7 | 25804 | base list 122360 (no EventAI); group 54675, 54676 (11792 Putridus Shadowstalker, flags 2) |
| Celebras the Cursed | 12225 | 55104 | 726.1 78.0 -86.6 | 25899 | C++ `celebras_the_cursed`; rows 1222501-1222505 (`rows:33-37`); group 55107-55109 (13743, flags 2) |
| Corrupt Force of Nature | 13743 | 55107, 55108, 55109; summoned by 21968 | by the Cursed | 2202 | base |
| Celebras the Redeemed | 13716 | 55105 (respawn 60) | the Cursed's spot | 15048 | C++ `celebras_spirit` (`npc_escortAI`); rows 1371601-1371614 (`cr:45-51`); npc flags 3, gossip 5349 |
| Landslide | 12203 | 89018 | 356.7 -185.5 -59.8 | 36099 | C++ `boss_landslide`; rows 1220301-1220303 (`rows:38-40`) |
| Theradrim Shardling | 11783 | Landslide's 21808 (periodic 21809), the Guardian's death | | | base EventAI (Strike) |
| Tinkerer Gizlock | 13601 | 56538 | 134.9 -313.7 -173.6 | 26899 | base EventAI 1360101, list 136011 |
| Rotgrip | 13596 | 89002 | 42.1 -66.0 -199.6 | 30189 | base EventAI 1359601-1359602 |
| Princess Theradras | 12201 | 55342 (wander 5) | 27.9 83.2 -124.5 | 35481 | C++ `boss_princess_theradras`; rows 1220101-1220105 (`rows:45-49`) |
| Zaetar's Spirit | 12238 | summoned at her death | 28.067 61.875 -123.405 | 3626 | gossip 50006, npc flags 3 |
| Meshlok the Harvester | 12237 | 1246210 (pool 34901 with Cavern Lurker 54652) | 731.1 -77.0 -57.5 | 7502 | base EventAI 1223701, list 122370 |
| Spewed Larva | 13533 | 54127 (respawn 7200) | 933.8 -375.6 -50.4 | 6723-7240 | base EventAI 1353301-1353302 (+ rows 1353304, `rows:32`); template aura 21862 |
| Noxxious Scion | 13696 | summoned by 21883 (a vine's trap) | at the vine | 6381-7225 | base EventAI 1369601-1369602 |
| Spirit of Maraudos | 12242 | 54684 | 790.5 -500.5 -53.0 | 6333 | base 1224201 (21960 hit: becomes 13739), 1224202 |
| Maraudos | 13739 | (12242 updated) | | 6849 | base list 137390, 1373901 |
| Spirit of Veng | 12243 | 53970 | 1055.3 -423.5 -31.8 | 6567 | base 1224301 (21960 hit: becomes 13738), 1224302 |
| Veng | 13738 | (12243 updated) | | 7240 | base list 137380, 1373801 |
| Elder Splitrock | 15556 | 78381 | -7.7 -246.6 -168.1 | | gossip 6906, quest 8635 (Lunar Festival) |
| trash | 11783, 11784, 11789-11794, 12206, 12207, 12216-12224, 13141, 13142, 13323, 13599 | many | | | base EventAI (1.15 T1); groups 1.15 T2 |

### 1.2 Objects and areatriggers

| What | Entry | Guid / position | Script |
|---|---|---|---|
| Larva Spewer | 178559 | 32892 at 937.8 -378.8 -50.3 (type 6, lock 99) | C++ `inst:69-72`, core hook `SpellEffects.cpp:1901-1909`; rows `gameobject_spawn_state` 32892 (`rows:109-113`) |
| Doodad_MaraudonStaffCreator01 | 178560 | 32917 at 651.0 74.5 -86.9, state 1 | used at the escort's WP6 (`cs:103-107`, `cr:70`) |
| Celebras Blue Aura | 178964 | 1262070 at 651.0 74.5 -86.9 (respawn -43200); summoned at 652.463 74.085 -85.335 | `cs:92-99`; `cr:66`, `cr:68` |
| Incantation of Celebras (tome) | 178965 | C++ summoned at 652.175 74.069 -85.334 (`cs:161`); rows DB 1371690 (spawntime -60, `cr:203`) | C++ `go_book_celebras` (`cs:211-228`); rows `gameobject_scripts` 1371690 (`cr:98-101`) |
| Vylestem Vine (corrupted) | 178905 | 32886-32890, 32893, 32897, 32898, 32907-32910 (type 6, spell 21883, charges 1) | the trap: 21883 makes 178904 + 13696; C++ `inst:186-193` removes the vine |
| Vylestem Vine (healed) | 178904 | summoned by 21883 | C++ `inst:60-75` stores its guid |
| Spore Tree | | 32891, 32895, 32896, 32899, 32901-32905 (spell 21547) | trap, base |
| Corruption Spewer | | 32906 at 1141.0 -191.4 -79.0 | decoration, no script |
| herbs / ore | 142144 and others | pool 34902 (8) | base pool |
| areatrigger 3126 | | map 349 box at 756.878 -633.96 -32.82 (15.94 x 26.44 x 44.14, o 1.641) | teleport out to map 1 -1182.8 2877.43 85.908 (Purple) |
| areatrigger 3134 | | map 1 box at -1181.98 2861.95 85.26 (31.69 x 17.33 x 34.19, o 3.211) | teleport in to 349 755.078 -617.696 -32.92 (Purple) |
| areatrigger 3131 | | map 349 at 1005.02 -460.54 -43.25 | out to map 1 -1468.2 2614.21 76.38 (Orange) |
| areatrigger 3133 | | map 1 at -1484.07 2617.57 75.71 | in to 349 1016.83 -458.52 -43.47 (Orange) |

### 1.3 The way in and the outside point

`OUTSIDE = ".go xyz -1182.8 2877.4 85.9 1"` (3126's exit target, outside 3134's box: a41's point), `UNBIND = ".instance unbind 349"`,
`ENTRANCE = ".go xyz 755.1 -617.7 -32.9 349"` (3134's target). Maraudon has no door between the entrance and any boss: a setup hop
`.go creature <guid>` to a boss's spot (a41's `.go creature 55104`) passes no closed door and is marked `# SETUP`. A load (ma-reload)
walks out through 3126 and back in through 3134.

## 1.4 Celebras the Cursed (12225), "CC"

C++: `Reset` (`cc:52-54`) sets Wrath 8 s, Roots 2 s, Corrupt Forces 30 s; Wrath on a random attacker every 8 s (`cc:72-75`), Entangling
Roots 12747 on the victim every 20 s (`cc:82-83`), Corrupt Forces 21968 after an interrupt every 20 s (`cc:86-93`, it summons 13743);
`JustDied` (`cc:57-61`) sets slot 1 = DONE (3), and the instance shows the Redeemed (`inst:136-140`) whom it hid at his creation while
slot 1 was not DONE (`inst:46-49`). Rows: 1222501 spawn under 349003 (slot 1 != 3) starts 1222550, which despawns 55105 for 604800 s
one second on (`rows:33`, `:56`, `:94`); 1222502 death sets slot 1 = 3 and respawns 55105 by guid (`rows:34`, `:57-58`); 1222503-1222505
the three spells (`rows:35-37`, `:59-62`). Marks: `ci` at the Cursed, `a` the pull, `d` his death.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| CC1 | the Redeemed is not there while the Cursed lives | `inst:46-49` VISIBILITY_OFF | `rows:33`, `:94` despawn at +1 s | `redeemed=nil` (a07's Lua) at GM off at p+3 and p+28; F `seen 13716` p..fe (a GM sees a VISIBILITY_OFF unit: no GM-on hop inside; review 9.1) | M | D2 | ma-celebras-cursed |
| CC2 | Wrath 21807 on a random attacker at 8 s, every 8 s | `cc:72-75` | `rows:35`, `:59` | E `21807 by 12225` in a+7..a+10 | M | = | ma-celebras-cursed |
| CC3 | Entangling Roots 12747 on the victim at 2 s, every 20 s | `cc:82-83` | `rows:36`, `:60` | E `12747 by 12225` in a+1..a+4 | M | = | ma-celebras-cursed |
| CC4 | Corrupt Forces 21968 at 30 s (after an interrupt), every 20 s: a 13743 comes | `cc:86-93` | `rows:37`, `:61-62` | E `21968 by 12225` in a+29..a+33; E `seen 13743` in a+29..a+36 | M | = | ma-celebras-cursed |
| CC5 | his death sets slot 1 = 3 | `cc:57-61`, `inst:136-157` | `rows:57` | `.debug instancedata 1` at d+3: E `Instance data 1 = 3` (premise at ci: `= 0`) | M | = | ma-celebras-cursed |
| CC6 | the Redeemed appears at his death, one of him | `inst:139-140` VISIBILITY_ON | `rows:58` respawn 55105 | E `seen 13716 hp` mn 1 mx 1 in d..d+8; `redeemed=Celebras the Redeemed` at d+5 (a07) | M | = (D2 the way) | ma-celebras-cursed |
| CC7 | the three Forces pull with him | base `creature_groups` leader 55104, flags 2 | the same | E `attack start by 13743` mn 3 in p..p+12 (a Force may start before him; review 9.1) | M | = | ma-celebras-cursed |
| CC8 | which world | `celebras_the_cursedAI` | `CreatureEventAI` | premise `.npc aiinfo` at the Cursed | M | world proof | ma-celebras-cursed, ma-reload |

## 1.5 The escort of 7046 "The Scepter of Celebras", "CE"

C++ (`cs`, an `npc_escortAI`): `QuestAccept` (`cs:122-127`) says 8952 and `Start(true, player, quest)`; `JustStartedEscort`
(`cs:129-134`) pauses 5 s; `WaypointReached` (`cs:64-120`): WP1 8953, WP3 8954 to the player and a 4 s timer, WP4 paused, WP5 the DB aura
respawned for 6 min plus a summoned one and 8949 (`cs:92-99`), WP6 8955 and the creator used (`cs:103-107`), WP9 the summoned aura
deleted (`cs:112-113`), WP13 a 3 s timer. `UpdateEscortAI` (`cs:143-208`): 8950 (`:157`), the tome summoned with respawn -1 (`:161`), the
emote 8951 and a pause of 1 s if read, else 30 s (`:166-168`); not read -> `ResetEscort` (`:171-175`); read -> 8948 (`:178`), on
(`:182`); at the end npc flags QUESTGIVER|GOSSIP (`:185`), `AreaExploredOrEventHappens` (`:191`), the gossip pushed (`:192-193`). The
tome's `GOHello` (`cs:211-228`): with 7046 incomplete the player says "Shal myrinan ishnu daldorah...", the tome is deleted, `BookRead`
on every 13716 within 40 yd. Rows (`cr`): `quest_start_scripts` 7046 (`cr:107-113`: over if the C++ is there (230121) or the event runs
(349006), 8952, run, npc flags 0, map event 1371601 for 1800 s with success 1371623, fail condition 349011, fail 1371624, waypoints);
the waypoint events 1371601-1371614 under 349006 (`cr:45-51`, `:57-71`); generic 1371620 (`cr:77-80`: +4 8950, +5 the DB tome 1371690
for 60 s, +6 the emote under 349013 (the tome there), +36 -> 1371621 under 349013), 1371622 (`cr:86-87`: +1 8948, +2 on), 1371623
(`cr:88-89`: +3 flags 3 and the credit); the tome's `gameobject_scripts` 1371690 (`cr:98-101`: over unless the C++ is gone and 7046 is
taken (349015), the reader says 8949, the tome gone, 1371622 on the 13716 within 40 yd); the path `creature_movement_template` 13716
points 1-14 (`cr:115-197`). Marks: `t44` the 7044 turn-in, `acc` the accept, `fl` the follow, `rd` "Read this tome", `em` the emote,
`tk` the click, `w5` the stone, `gd` the creator read, `end` the path's end, `t46` the 7046 turn-in.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| CE1 | 7044 "Legends of Maraudon" is turned in to the Redeemed and 7046 follows (prev 7044) | base `quest_template` 7044 / 7046 | the same | `trtq` 7044 `qlog absent` at t44+2; 7046 offered (`table.getn({GetGossipAvailableQuests()})/2` >= 1 or the quest frame's title) | M | = | ma-escort |
| CE2 | the two parts 17703 / 17702 come from the dungeon's loot | base quest drops (-100) with 7044 in the log: 17703 from Vyletongue 12236, 17702 from Noxxion 13282 and his Spawn 13456 (230 point 15) | the same | 7044 by `.quest add`, the corpse looted: E `bag 17703=1` / `bag 17702=1` (review 9.1); ma-escort still adds both (FALLBACK) | M | = | ma-vyletongue, ma-noxxion |
| CE3 | the accept: "You wish to learn of the stone? Follow me." | `cs:122-127` | `cr:107-113` | E `You wish to learn of the stone? Follow me.` in a1..f1 (chat; round r48) | M | = | ma-escort |
| CE4 | npc flags 3 -> 0 at the accept | `npc_escortAI::Start` | `cr:111` | `.npc info` E `npcFlags: 3.` before acc, E `npcFlags: 0.` at acc+3 (a41) | M | = | ma-escort |
| CE5 | WP1: "For so long I have drifted in my cursed form..." | `cs:75` | `cr:46`, `:59` | E `For so long I have drifted` in fl..fl+60 | M | = | ma-escort |
| CE6 | WP3: "Please do as I instruct you, $n." to the player | `cs:81-82` | `cr:47`, `:61` | E `Please do as I instruct you` in fl..fl+130 (a41) | M | = | ma-escort |
| CE7 | 4 s on: "Read this tome I have placed before you, and speak the words aloud." | `cs:157` | `cr:77` | `wait_for` it (mark `rd`) | M | = | ma-escort, ma-escort-timeout |
| CE8 | the tome stands at 652.2 74.1 | `cs:161` summoned | `cr:78` the DB tome for 60 s | E `go+ 178965` in fl..tk (the client's create; round r52: `.gobject near` lists the unspawned DB tome on both worlds) | M | = | ma-escort |
| CE9 | the emote "%s begins to channel his energy, focusing on the stone." | `cs:166` | `cr:79` under 349013 | E `begins to channel his energy` in rd..rd+4; the card clicks after it | M | D11 | ma-escort, ma-escort-timeout |
| CE10 | the staff creator is closed before WP6 | base `gameobject` 32917 state 1 | the same | `.gobject info` at 32917 at rd+5: premise `GO State: 1` (a41) | M | = | ma-escort |
| CE11 | the click: the player says "Shal myrinan ishnu daldorah...", the tome goes | `cs:211-228` | `cr:98-101` | One's line E `Shal myrinan ishnu daldorah` in tk..tk+3 (One's say); E `go- 178965` in tk..te and F `go+ 178965` in tk..te (the client's destroy: the C++ deletes its summon, the rows tome despawns for a respawn that never comes; round r52) | M | = | ma-escort |
| CE12 | a second on: "Together, the two parts shall become one, once again." and he walks on | `cs:178`, `:182` | `cr:86-87` | E `Together, the two parts shall become one` in tk..tk+10 | M | = | ma-escort |
| CE13 | the channel spell 21916 is never cast | `cs:33` unused, `cs:165` commented | none | F `21916 by 13716` in rd..tk+10 | M | = | ma-escort |
| CE14 | WP5: he says "Shal myrinan ishnu daldorah..." and the Blue Aura stands on the stone (the DB one respawned for 6 min, a second summoned) | `cs:92-99` | `cr:66-68` | `trtwatch` monster-say record with the speaker (`Celebras the Redeemed: Shal myrinan`; the player's words at the tome are the same text) E `stone line heard=true`; `.gobject near 20` at w5: E `Celebras Blue Aura` | M | = | ma-escort |
| CE15 | WP6: "My scepter will once again become whole!" and the creator opens | `cs:103-107` | `cr:69-70` | E `My scepter will once again become whole!` (mark `gd` on it); `.gobject info` at 32917 at gd+2: E `GO State: 0` | M | = | ma-escort |
| CE16 | WP13 + 3 s: 7046 done, npc flags 3 | `cs:185`, `:191` | `cr:51`, `:71`, `:88-89` | `trtq` E `qlog done=1` at end+5; `.npc info` E `npcFlags: 3.` (a41 Krok 4) | M | = | ma-escort |
| CE17 | the summoned aura lives to WP9 (C++) or 12 s (rows) | `cs:112-113` | `cr:68` | none: the two ends lie seconds apart on the path; a clause would read a walking time | M | D10 | none |
| CE18 | the escort's party: the group (C++) or the starter alone (rows) | `npc_escortAI` group check | `cr:11-12`, map event of the starter | none: One alone, no bot | U | D8 | none |
| CE19 | the gossip pushed at the end | `cs:192-193` | none (`cr:14`) | none: an accepted divergence, a read would only show D9 | M | D9 | none |
| CE20 | the turn-in of 7046: the Scepter of Celebras 17191 in the bags | base `quest_template` 7046 | the same | `trtq` E `qlog absent` at t46+2; bag scan (`GetContainerItemLink`, benilla has no `GetItemCount`) E `bag 17191=1` | M | = | ma-escort |
| CE21 | an evade on the path stalls the escort for good (the C++ `Reset` zeroes the phase) | `cs:56-62` via `ScriptedEscortAI.cpp:197-211` | no such state | none: nothing hostile is left on the path once the Cursed's pack is dead; a GM-made evade is no player act | U | module defect 1 | none |
| CE22 | the stone scene: the aura, the creator open, the scepter room | `cs:92-107` | `cr:66-70` | shot `stone` at gd+3 | E | = | ma-escort |
| CE23 | which world | `celebrasSpiritAI` | `CreatureEventAI` | premise `.npc aiinfo` at the Redeemed | M | world proof | ma-escort, ma-escort-timeout |

## 1.6 The escort's timeout, "CT"

C++: the tome unread for 30 s after the emote -> `ResetEscort` (`cs:171-175`; `ScriptedEscortAI.cpp:332-343`: home and a fresh
`Reset`; its `NearTeleportTo` passes X as Z at `:343`). Rows: 1371620's +36 step under 349013 starts 1371621 (`cr:80-85`: the tome gone,
the map event ended without success, flags 3, despawn; he respawns after his 60 s). Neither fails the quest (`cr:14-15`). Marks: `rd2`,
`gn` (the read after the wait), `rb` (he is back), `ab` (the abandon), `acc2`.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| CT1 | no click: he leaves about 30 s after the emote | `cs:171-175` | `cr:80-85` | E `gone 13716` in rd2..gp (wire); `gn` at about rd2+48: E `gn redeemed=gone` (a41 Krok 5; round r48) | M | = | ma-escort-timeout |
| CT2 | the quest stays in the log, not done | no fail | no fail (`cr:14-15`) | `trtq` E `qlog done=nil` at gn+1 | M | = | ma-escort-timeout |
| CT3 | he is back with npc flags 3 | `ResetEscort` -> `DisappearAndDie` (`ScriptedEscortAI.cpp:345`): respawn after 60 s (230 point 9) | respawn after 60 s | `until` he is targetable (every 4 s, 20 tries, mark `rb`); `.npc info` E `npcFlags: 3.` at rb+1 | M | = | ma-escort-timeout |
| CT4 | he does not walk on | no 8948 | no 1371622 | F `Together, the two parts shall become one` in rd2..rb | M | = | ma-escort-timeout |
| CT5 | the tome after the timeout: stays (C++) or gone (rows) | `cs:161` respawn -1, never removed | `cr:81` | none: the C++ side is module defect 2, not the reference | M | D12 | none |
| CT6 | a second escort after the return: abandon 7046, accept again, 8952 again | `Reset` | 349006 clear, the script runs again | E `You wish to learn of the stone? Follow me.` in acc2..acc2+3 | M | = | ma-escort-timeout |
| CT7 | the escort fails when the player is out of range | `npc_escortAI`'s own player check | 349011 (ESCORT 230130 / 230126 at 100 yd) -> 1371624 fails 7046 (`cr:90-92`) | none: One would have to leave 100 yd mid-path; the C++ rule is section 7's guess | M | D15 | none |
| CT8 | where `ResetEscort` puts him (X as Z) | `ScriptedEscortAI.cpp:343` | no teleport | none: he is gone or back, never seen in between | U | core bug (8.4) | none |

## 1.7 The Redeemed's menu (gossip 5349, base), "GS"

Base on both worlds: `gossip_menu` 5349 texts 6373 (condition 53493), 6375 (53490), 6354; options 0 "Celebras, I lost my Scepter..."
(53501: 7046 rewarded and no 17191 in bags or bank; `gossip_scripts` 53500 casts 21939 Create Scepter at +3 s), 1 "How can I find the
two parts of your scepter?" (53502: 7044 taken), 2 "Please explain how the scepter works." and 3 "Please tell me more about Maraudon."
(53492: 7046 rewarded). The C++ script has no `GossipHello`: the DB menu serves both worlds.

| # | Mechanic | Source | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|
| GS1 | with 7044 taken: option 1 | base 5349 / 53502 | `gossip_read` with 7044 taken and the parts not yet added (53502 is QUESTTAKEN value2 1 = incomplete): E `How can I find the two parts` (round r48) | M | = | ma-escort |
| GS2 | with 7046 rewarded: options 2 and 3 | base 5349 / 53492 | `gossip_read` after t46: E `Please explain how the scepter works`, E `Please tell me more about Maraudon` | M | = | ma-escort |
| GS3 | the scepter lost: option 0 makes a new one | base 53501, `gossip_scripts` 53500, 21939 | delete 17191 (`PickupContainerItem` + `DeleteCursorItem`), option 0 (mark `ls`), bag scan at ls+5: E `bag 17191=1` | M | = | ma-escort |
| GS4 | which text he shows per state | base 6373 / 6375 / 6354: the highest fitting condition wins (`Player.cpp:14411`); 6354 / 8925 with none, 6373 / 8926 under 53493 (7046 taken or rewarded), 6375 / 8930 under 53490 (7046 available; probability 0) | `gossip_read` at g1: E `At last, I am free of the corruption`; at g2m: E `Thank you for what you have done` (8930 not read: probability 0) | M | = | ma-escort |

## 1.8 The larva spewer and the Spewed Larva, "LV"

C++: the larva's death runs base 1353302, whose command 37 sets slot 0 = 1; the instance takes 1 (IN_PROGRESS) as an order, not a state:
it kills the larva and `SpewLarva` (`inst:122-131`, `:172-182`: if the spewer is ready, its custom anim and a respawn 4 s on,
`inst:195-203`), and stores nothing. Any other value is stored (`inst:132-157`); with slot 0 = 3 the larva disappears at its creation
and respawn (`inst:51-55`, `:77-87`) and the spewer stands in state 2 (`inst:69-72`). The core's disarm hook (`SpellEffects.cpp:1901-1909`)
is the player's way to 3: a trap opened with a non-disarm lock and entry 178559 goes to state 2 and sets slot 0 = 3. Rows: 1353302's
command 37 gated by 349002 (`rows:107`) and a command 39 to 1353303 (`rows:105`, `:93`: guid 54127 respawned at +4); 1353304 (`rows:32`,
`:55`) despawns a larva that spawns under 532000 (slot 0 = 3); `gameobject_spawn_state` 32892 state 2 under 532000 (`rows:113`).
Marks: `lv` at the larva, `k1`, `k2` the kills, `d3` the GM slot write, `k3` the kill after it.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| LV1 | the larva comes back 4 s after its death while the spewer works | `inst:122-131`, `:172-182`, `:195-203` | `rows:105`, `:93` | `larva=alive` (Lua: `TargetByName` and not `UnitIsDead`) at k1+7 and k2+7; E `seen 13533 hp` (C++: made anew) or `hp+ 13533` (rows: revived in place) in k1..k1+8 | M | = | ma-larva |
| LV2 | slot 0 after a larva death: 0 (C++, not stored) or 1 (rows) | `inst:128-131` | base cmd 37 under 349002 | none: a store difference with nothing to see (a07 Krok 2 read 1, a rows-only value) | M | D1 | none |
| LV3 | the spewer's custom anim at each spew | `inst:178` (SendGameObjectCustomAnim in SpewLarva, `:172-181`) | 1353303 step 0, PLAY_CUSTOM_ANIM 89 on GameObject 32892 under 43001 (update 20261117070000) | trt's wire log has no GO anim line: a shot of the spewer before each kill (k1i, k2i, the idle loop) and one right after the death line (k1s, k2s), judged by eyes against it | E | = | ma-larva |
| LV4 | slot 0 = 3 stops the larva for good | `inst:77-87` (it respawns and disappears at once), with the as_rows the cmd 37 gated (`rows:107`) | `rows:107`, `:105` gated, no respawn | `.debug instancedata 0 3` (FALLBACK, d3); kill (k3); `.debug instancedata 0` at k3+4: E `Instance data 0 = 3` (a07); at k3+8 E `larva=none\|dead`, F `larva=alive` | M | D14 (a `seen` may tick on C++) | ma-larva |
| LV5 | a player disarms the spewer (lock 99) and so sets slot 0 = 3 | core hook | the same hook (generic store) | none: lock 99 is in the client DBC (its skill unknown here) and One is a warrior; LV4's GM write stands in | U | = | none |
| LV6 | the larva carries Radiation 21862 | base template aura | the same | `.list auras` at lv+2: E `id: 21862 eff: 0 type: ` | M | = | ma-larva |
| LV7 | the larva's Noxious Catalyst 5413 | base 1353301 | the same | none: the one-hit GM kill means the larva is never in combat alive; base on both | M | = | none |

## 1.9 The corrupted vines (quests 7029 / 7041 "Vyletongue Corruption"), "VV"

Base: the Coated Cerulean Vial 17693 (7029's source item) casts 21884 Collect Orange Crystal Liquid at the focus 1203 (the orange
crystal pool) and gives the Filled Cerulean Vial 17696; 17696 casts 21885 Heal Vylestem Vine (effect 86, activate the target GO) on a
corrupted vine 178905, whose trap spell 21883 summons the healed vine 178904 and a Noxxious Scion 13696 (the quest kills eight). C++ only:
`inst:60-75` keeps the healed vine's guid and `inst:186-193` removes the closest corrupted vine within `INTERACTION_DISTANCE` on the next
update. Rows: nothing (the generic store has no `OnGameObjectCreate`). Marks: `fv` the fill, `hv` the heal, `ks` the Scion's death.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| VV1 | the coated vial at the pool gives the filled one | base 21884, focus 1203 | the same | bag scan at fv+4: E `bag 17696=1` | M | = | ma-vines |
| VV2 | the filled vial on a corrupted vine: the healed vine and a Scion | base 21885 (target 40: the server takes the nearest scripted object, no cursor) -> trap 21883 | the same | the item use alone (no click); E `seen 13696 hp` in hv..hv+8; E `go+ 178904` in hv..hv+4; `.gobject near 10` at g3: E `Healed Celebrian Vine` (230 point 8; it stands 6.1 yd from One, round r48) | M | = | ma-vines |
| VV3 | the corrupted vine is gone after the heal | `inst:186-193` | none (the trap's charges 1 may do it) | E `go- 178905` in hv..hv+4 (both worlds); `.gobject near 10` at g3: F `Vylestem Vine` (32907 the only corrupted vine within 25 yd; the grid read sees a despawned GO, not a removed one) | M | D6 | ma-vines |
| VV4 | the Scion's Catalyst 5413 and Corruption 21068 | base 1369601-1369602 (event 9: 5413 at 0-5 yd every 30-45 s, 21068 at 0-30 yd every 14-21 s; 230 point 6) | the same | Scion held 24 s at GM off, Divine Shield off: E `21068 by 13696` any `5413 by 13696` in sc..sc+25 | M | = | ma-vines |
| VV5 | a Scion's death counts for 7041 | base `quest_template` 7041 (13696 x8) | the same | `trtq` at ks+2: E `qlog 7041 1/8` | M | = | ma-vines |

## 1.10 Noxxion (13282), "NX"

C++ (`nx`): `Reset` (`:46-53`) Volley 7 s, Uppercut 16 s, Adds 19 s; Toxic Volley 21687 every 9 s (`:95-96`), Uppercut 22916 every 12 s
(`:104-105`); at 19 s and every 40 s (`:110-125`): interrupt, faction 35, NOT_SELECTABLE, display 11686, five 13456 by
`DoSpawnCreature(13456, 8, TIMED_OR_CORPSE_DESPAWN, 90000)` each with `AttackStart` (`:62-67`), 15 s aside; while aside `UpdateAI`
returns early (`:81-86`, the timers stand); at the end faction 14, selectable, display 11172 (`:71-79`); `JustDied` (`:55-60`)
demorph, template faction, selectable. Rows: 1328201-1328202 (phase mask 2: not in phase 1), 1328203 (`rows:43`, `:69-79`: interrupt,
phase 1, faction 35, the flag, morph 11686, five 13456 on a ring at 8 yd, 0/72/144/216/288 deg, for 90 s, generic 1328203 at +15:
`rows:95-98` faction 14, selectable, morph 11172, phase 0), 1328204 death (`rows:80-82`). Marks: `a` the pull, `s` = a+19 (the aside),
`b` = s+15 (back), `d` the death.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| NX1 | Toxic Volley 21687 at 7 s | `nx:95-96` | `rows:41`, `:67` | E `21687 by 13282` in a+6..a+9 | M | = | ma-noxxion |
| NX2 | Uppercut 22916 at 16 s | `nx:104-105` | `rows:42`, `:68` | E `22916 by 13282` in a+15..a+18 | M | = | ma-noxxion |
| NX3 | at 19 s he stands aside: friendly and not selectable | `nx:113-116` | `rows:71-72` | `TargetByName('Noxxion')` at s+3: E `nox=aside` (no hostile Noxxion targeted) | M | = | ma-noxxion |
| NX4 | his other shape 11686 while aside | `nx:117` | `rows:73` | shot `aside` at s+3 | E | = | ma-noxxion |
| NX5 | five Noxxion's Spawn come | `nx:62-67`, `:119-120` | `rows:74-78` | E `seen 13456 hp` mn 5 in s-1..s+3 | M | = | ma-noxxion |
| NX6 | 15 s on he is back: hostile, selectable | `nx:71-79` | `rows:95-98` | `TargetByName` at b+2: E `nox=hostile` (`UnitCanAttack`); E `21687 by 13282\|22916 by 13282` in b..b+14 | M | = (D7 the timing) | ma-noxxion |
| NX7 | no Volley and no Uppercut while aside | `nx:81-86` | phase mask 2 | F `21687 by 13282` and F `22916 by 13282` in s+1..b-1 | M | = | ma-noxxion |
| NX8 | the timers after the return: paused (C++) or run down (rows, a guess) | `nx:81-86` | EventAI timers | none: which second a spell comes back is D7 | M | D7 | none |
| NX9 | the Spawn attack at once | `nx:66` `AttackStart` | none, they aggro by range on a ring at 8 yd | E `attack start by 13456` mn 3 in s-1..s+5 | M | D5 (the clause takes either way) | ma-noxxion |
| NX10 | the Spawn go after 90 s | `nx:64` | `rows:74-78` 90000 | none: a 90 s hold for one line; the card kills them | M | = | none |
| NX11 | his corpse: own faction and selectable | `nx:55-60` | `rows:80-82` | `TargetByName` the corpse at d+2, `.npc info`: E `Faction: 16` | M | = | ma-noxxion |
| NX12 | an evade inside the 15 s leaves him faction 35, unselectable, shape 11686 | `nx:46-53` (module defect 5) | `rows:95-98` runs anyway | none: the C++ is wrong here; the module task | M | module defect | none |
| NX13 | which world | `boss_noxxionAI` | `CreatureEventAI` | premise `.npc aiinfo` at Noxxion | M | world proof | ma-noxxion, ma-larva, ma-vines |

## 1.11 Landslide (12203), "LS"

C++ (`ls`): `Reset` (`:47-49`) Knock Away 8 s, Trample 2 s; Knock Away 18670 every 15 s (`:60-61`), Trample 5568 every 8 s (`:68-69`); under
50 % (`:74`, `GetHealthPercent() < 50.0f`) an interrupt and Landslide 21808 every 60 s (`:78-80`). Rows: 1220301-1220303 (`rows:38-40`,
`:63-66`; the HP event at 49). 21808 is a periodic 21809 that summons Theradrim Shardlings 11783. Marks: `a`, `h5` (pushed to 52), `h`
(pushed to 48).

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| LS1 | Knock Away 18670 at 8 s | `ls:60-61` | `rows:38`, `:63` | E `18670 by 12203` in a+7..a+10 | M | = | ma-landslide |
| LS2 | Trample 5568 at 2 s | `ls:68-69` | `rows:39`, `:64` | E `5568 by 12203` in a+1..a+4 | M | = | ma-landslide |
| LS3 | Landslide 21808 under half health, not above | `ls:74-80` (< 50) | `rows:40` (49) | F `21808 by 12203` in a..h; E `21808 by 12203` in h..h+3 (`hp_to` 48: the client rounds up) | M | D3 (48 holds both) | ma-landslide |
| LS4 | Landslide brings Shardlings | base 21808 -> 21809 | the same | E `seen 11783 hp` in h..h+10 | M | = | ma-landslide |
| LS5 | Landslide again every 60 s | `ls:80` | `rows:40` 60000 | none: a minute under half health for one line | M | = | none |
| LS6 | which world | `boss_landslideAI` | `CreatureEventAI` | premise `.npc aiinfo` at Landslide | M | world proof | ma-landslide |

## 1.12 Princess Theradras (12201) and Zaetar's Spirit (12238), "TD", "ZS"

C++ (`pt`): `Reset` (`:50-54`); Dust Field 21909 every 14 s (`:86-87`), Boulder 21832 on a random target, the target turned and restored
2.75 s on, every 10 s (`:66-80`, `:92-103`), Repulsive Gaze 21869 every 20 s (`:110-111`), Thrash 3391 every 18 s (`:118-119`); `JustDied`
(`:57-60`) Zaetar's Spirit at 28.067 61.875 -123.405 for 10 min. Rows: 1220101-1220105 (`rows:45-49`, `:83-87`). Zaetar's Spirit: gossip
50006 (text 6336, no options), quest 7066 "Seed of Life" (to Keeper Remulos 11832, outside). Marks: `a`, `d`.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| TD1 | Dust Field 21909 at 8 s | `pt:86-87` | `rows:45`, `:83` | E `21909 by 12201` in a+7..a+10 | M | = | ma-theradras |
| TD2 | Boulder 21832 on a random attacker at 2 s | `pt:92-103` | `rows:46`, `:84` | One backs off past 28 yd before the pull (SpellRange 54 = 5-30 yd; premise `range far=true`); E `21832 by 12201` in a+1..a+5 | M | = | ma-theradras |
| TD3 | after a Boulder she turns back to her victim | `pt:66-80` | none | none: One alone is both the random target and the victim | U | D4 | none |
| TD4 | Repulsive Gaze 21869 at 23 s | `pt:110-111` | `rows:47`, `:85` | E `21869 by 12201` in a+22..a+25 | M | = | ma-theradras |
| TD5 | Thrash 3391 at 5 s | `pt:118-119` | `rows:48`, `:86` | E `3391 by 12201` in a+4..a+7 | M | = | ma-theradras |
| TD6 | at her death Zaetar's Spirit stands at 28.1 61.9 | `pt:57-60` | `rows:49`, `:87` | E `seen 12238 hp` in d..d+4 | M | = | ma-theradras |
| TD7 | which world | `boss_ptheradrasAI` | `CreatureEventAI` | premise `.npc aiinfo` at Theradras | M | world proof | ma-theradras |
| TD8 | her death counts for 7065 "Corruption of Earth and Seed" (the Alliance one; 7064 is the Horde twin) | base `quest_template` (kill 12201) | the same | `trtq` at d+3: E `qlog done=1` | M | = | ma-theradras |
| ZS1 | Zaetar's menu: text 6336, no options | base gossip 50006 | the same | `gossip_read` (One on her summon spot; she wanders about it, round r52): E `I greet you,` (8921 "I greet you, $r.", base `broadcast_text`), E `options=0` | M | = | ma-theradras |
| ZS2 | Zaetar offers 7066 "Seed of Life" | base `creature_questrelation` | the same | E `Seed of Life` among `GetGossipAvailableQuests()` | M | = | ma-theradras |
| ZS3 | Zaetar is gone after 10 min | `pt:59` 600000 | `rows:87` | none: a ten-minute hold, not scaled for one line | U | = | none |

## 1.13 The other bosses (base rows only; one card each, world any)

| # | Mechanic | Source | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|
| VY1 | Lord Vyletongue's Smoke Bomb 7964 (8-12 s, then 14-18) | base list 122360 | E `7964 by 12236` in a+7..a+13 | M | = | ma-vyletongue |
| VY2 | his Blink 21655 (20-30 s) | base list 122360 | E `21655 by 12236` in a+19..a+31 | M | = | ma-vyletongue |
| VY3 | his Multi-Shot 21390 and Shoot 16100 | base list 122360 | none: ranged spells on a melee One may not come (min range) | M | = | none |
| VY4 | the two Putridus Shadowstalkers pull with him | base `creature_groups` 54579, flags 2 | E `attack start by 11792` mn 2 in p..p+12 (review 9.1) | M | = | ma-vyletongue |
| RZ1 | Razorlash's Cleave 15584 (7-11 s) | base 1225802 | E `15584 by 12258` in a+6..a+12 | M | = | ma-razorlash |
| RZ2 | his Thrash 3391 (8-12 s) | base list 122580 | E `3391 by 12258` in a+7..a+13 | M | = | ma-razorlash |
| RZ3 | his Puncture 15976 (85 %) | base list 122580 | E `15976 by 12258` in a..a+25 | M | = | ma-razorlash |
| GL1 | Gizlock's yell at the pull and the zone in combat | base 1360101, text 8852 | E `Mine! Mine! Mine! Gizlock is the ruler of this domain!` in a..a+3 (chat) | M | = | ma-gizlock |
| GL2 | his Bomb 9143 (2-3 s) | base list 136011 | One walks 13 yd out along his facing to 147.6 -316.5 and pulls from 11-30 yd, keeping the spot to a+4 (SpellRange 54; premise `range mid=true`; round r3, 9.4); E `9143 by 13601` in a+1..a+4 | M | = | ma-gizlock |
| GL3 | his Goblin Dragon Gun 21833 (7-8 s) | base list 136011 | E `21833 by 13601` in a+6..a+9 | M | = | ma-gizlock |
| GL4 | his Flash Bomb 29419 (5 s) | base list 136011 | E `29419 by 13601` in a+4..a+7 | M | = | ma-gizlock |
| RG1 | Rotgrip's Fatal Bite 16495 (11-15 s) | base 1359601 | E `16495 by 13596` in a+10..a+16 | M | = | ma-rotgrip |
| RG2 | his Puncture 15976 (7-9 s) | base 1359602 | E `15976 by 13596` in a+6..a+10 | M | = | ma-rotgrip |
| MS1 | the pool: Meshlok or the Cavern Lurker at 731.1 -77.0 | base pool 34901 | `TargetByName` either: E `rare=Meshlok the Harvester\|rare=Cavern Lurker` | M | = | ma-rares |
| MS2 | Meshlok's War Stomp 15593 (11-16 s) | base list 122370 | E `15593 by 12237` in a+10..a+17 | M | = | ma-rares |
| MS3 | his Strike 13446 | base 1223701 | E `13446 by 12237` in a..a+20 | M | = | ma-rares |
| KH1 | the Amulet of Spirits 17757 (21960) on the Spirit of Maraudos makes Maraudos | base 1224201 (spell hit 21960, update entry 13739) | a hop to the spirit's live spot right before the use (he patrols; 21960 is 20 yd, 5 s; round r52); E `21960 by player` (premise); E `attack start by 13739 on player` in u1..u1+20 (the wire names him by the new entry; the client may keep the spirit's name; review 9.1) | M | = | ma-khans |
| KH2 | the same on the Spirit of Veng makes Veng | base 1224301 (13738) | E `attack start by 13738 on player` in u2..u2+20 | M | = | ma-khans |
| KH3 | Maraudos fights: Net 6533, Sinister Strike 15667, Throw 15795 | base list 137390 | E `6533 by 13739\|15667 by 13739\|15795 by 13739` in m..m+15 | M | = | ma-khans |
| KH4 | Veng fights: Hooked Net 14030, Multi-Shot 18651, Shoot 15620 | base list 137380 | E `14030 by 13738\|18651 by 13738\|15620 by 13738` in v..v+15 | M | = | ma-khans |
| KH5 | a khan backs away 15 yd from a rooted target | base 1224202, 1224302, 1373801, 1373901 (event 33, condition 2428 distance 8) | `.aura 12747` on One (FALLBACK: One roots nothing), premise `rooted=yes` (the icon on One), E `move 13738` within r..r+5 | M | = | ma-khans |
| KH6 | the khans' gems and the Amulet of Union (7067) | base loot | none: loot | M | = | none |

## 1.14 The state after a load ("L")

C++: `Save` (`inst:89-92`) and the save string of every DONE write (`inst:144-157`); `Load` (`inst:94-105`) turns IN_PROGRESS into
NOT_STARTED; at creation the Redeemed is shown and the larva goes when the slots are DONE (`inst:41-58`), the spewer stands in state 2
(`inst:69-72`). Rows: the generic store saves each slot (B221); 1222501 does not fire for a dead Cursed; 1353304 and
`gameobject_spawn_state` 32892 act on slot 0 = 3 (`rows:32`, `:113`). Read on i2 / i3 only (unload delay 20000 ms; 1800000 on i1, w1,
w2). Marks: `out`, `in` (back through 3134).

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| L1 | slot 1 = 3 survives a load | `inst:144-157`, `:94-105` | generic save | `.debug instancedata 1` at in+5: E `Instance data 1 = 3` | M | = | ma-reload |
| L2 | the Redeemed is there after a load | `inst:46-49` (not hidden) | 1222501 not fired | `.go creature 55105` (SETUP hop), `redeemed=Celebras the Redeemed` | M | = | ma-reload |
| L3 | slot 0 = 3 survives a load | the same | the same | E `Instance data 0 = 3` at in+5 | M | = | ma-reload |
| L4 | the spewer stands in state 2 after the load | `inst:69-72` | `rows:113` | `.gobject info` at 32892: E `GO State: 2` | M | = | ma-reload |
| L5 | the larva is gone after the load | `inst:51-55` | `rows:32`, `:55` | at the spewer E `larva=none\|dead`, F `larva=alive` | M | D14 | ma-reload |
| L6 | IN_PROGRESS reads NOT_STARTED after a load | `inst:101-102` | none | none: no C++ path stores IN_PROGRESS (slot 0's 1 is an order, slot 1 is written 3 only) | U | = | none |
| L7 | the Cursed stays dead | base instance corpse save | the same | `TargetByName('Celebras the Cursed')`: E `cursed=dead\|none` | M | = | ma-reload |

## 1.15 Trash, objects and areatriggers ("T", "X")

| # | What | Source | Class | Card |
|---|---|---|---|---|
| T1 | trash EventAI: 11783 Strike, 11790 Gouge, 11792 Hamstring, 12206 Behemoth (6 events), 12207 Aqua Jet, 12216 flees at 15 %, 12217 Catalyst / Corruption, 12218 Larva Goo, 12219 Thorn Volley, 12220 Roots, 12221 / 12222 clouds, 12223 Knockdown, 12224 Knockdown + Wild Regeneration at 75 %, 13141 Strike, 13142 Thorns on spawn + Roots, 13323 Sonic Burst, 13599 Spikes on spawn; lists 11791 / 11793 / 11794 | base `creature_ai_events`, `creature_spells` | M | none: base, the same rows on both worlds, outside the module |
| T2 | creature groups with flags 15 (FORMATION + AGGRO + EVADE + RESPAWN together): 11784 (55466, 55471, 55465, 89047, 56485, 56501, 56515), 11793 / 11794 (53991, 54129, 54327, 54566), 13599 (55117, 55129), 12217 (55085), 12221 (54580, 54336), 11791 (54647); the rest flags 2 | base `creature_groups` | M | none; the rule in 5.1 (a GM `.combatstop` near such a pack drags the group into evade) |
| T3 | the Spore Trees (trap 21547) | base `gameobject` | M | none: base trap |
| T4 | the Corruption Spewer 32906 by Noxxion | base `gameobject`, no script | M | none: decoration |
| T5 | herbs and ore, pool 34902 | base pool | M | none |
| T6 | Elder Splitrock 15556 (Lunar Festival 8635, gossip 6906) | base | U | none: the game event is off in the lab |
| T7 | the drop quests 7028 Twisted Evils (17684 x25), 7068 / 7070 Shadowshard Fragments (17756 x10), 7067 The Pariah's Instructions (17758), 41052 Harness of Chimaeran (61748, Turtle) | base `quest_template` | M | none: loot |
| T8 | the quest givers outside map 349: 7029's start script (8923, Vark Battlescar 11823), 7041's (Talendria 11715), 7044 (Cavindra 13697), 7064 / 7065 (13699 / 13698), 7066 turned in to Remulos 11832 | base `quest_start_scripts` | M | none: map 1 / 0, not this dungeon |
| T9 | the Theradrim Guardian 11784's death brings a Shardling | base 1178401 | M | none: base |
| T10 | critters 2914, 4076, 6145 (NullAI), 13321 (ReactorAI); Deep Borer 11789 x98 (no AI) | base | M | none |
| T11 | Landslide, Theradras and the others' paths and wander | base `creature` / `creature_movement` | M | none: base |
| T12 | the Meeting Stone at the Maraudon portal (map 1) | base | M | none: outside |
| X1 | 3134 in (Purple): lands at 755.078 -617.696 | base `areatrigger_teleport` | M | ma-reload (`wi1 inside` after the walk alone; `.gps` at in+2: E `X: 755`, a read of the landing) |
| X2 | 3126 out (Purple) | base | M | ma-reload (`wx1 outside` after the walk alone; `.gps` at out+3: E `Map: 1 (`: the reply's last line `(Map: 1 VMap: 1)` holds `Map: 1` on any map) |
| X3 | 3131 out (Orange) | base | M | none: the second door, base, the same on both worlds |
| X4 | 3133 in (Orange) | base | M | none: the same |

## 1.16 Parity differences (D)

| D | What differs | C++ | Rows | Seen by |
|---|---|---|---|---|
| D1 | slot 0 after a larva death | not stored, reads 0 (`inst:128-131`) | 1 (`rows:107` lets the base cmd 37 store it) | nobody (LV2); a07 Krok 2 read 1, a rows-only value |
| D2 | how the Redeemed is kept away while the Cursed lives | VISIBILITY_OFF, then ON (`inst:46-49`, `:139-140`) | despawn 1 s after the Cursed spawns, respawn by guid at his death (`rows:94`, `:58`) | CC1 / CC6 read the same on both (`redeemed=nil`, one `seen 13716`) |
| D3 | Landslide's threshold | < 50 % (`ls:74`) | HP event 49 (`rows:40`) | LS3 pushes to 48: both |
| D4 | Theradras' target after a Boulder | restored 2.75 s on (`pt:66-80`) | not restored | nobody (TD3 U, One alone) |
| D5 | Noxxion's Spawn | random within 8 yd and `AttackStart` (`nx:62-67`) | a ring at 8 yd, no `AttackStart` (`rows:74-78`) | NX9 takes any attack start inside 6 s; a rows spawn aggroes by range |
| D6 | the corrupted vine after a heal | removed (`inst:186-193`) | not removed: the trap's charge despawns it (client `go- 178905` 2.0 s after the hit on both worlds) and it stays in the grid for its respawn (round r48) | VV3; a red rows run there is a rows defect |
| D7 | Noxxion's spell timers after the aside | paused, resume where they stood (`nx:81-86`) | EventAI timers of masked events (a guess: they run down and fire at the return) | nobody (NX8); NX6 takes either spell in b..b+14 |
| D8 | the escort's party | the group | the starter alone (`cr:11-12`) | nobody (CE18 U) |
| D9 | the gossip at the escort's end | pushed (`cs:192-193`) | none (`cr:14`) | nobody (CE19) |
| D10 | the summoned Blue Aura's life | to WP9 (`cs:112-113`) | 12 s (`cr:68`) | nobody (CE17) |
| D11 | the emote when the tome is read first | played (`cs:166`) | skipped (`cr:79` under 349013) | CE9: the card clicks after the emote, so both play it |
| D12 | the tome after a timeout | stays (`cs:161`, respawn -1) | removed (`cr:81`) | nobody (CT5; the C++ is module defect 2) |
| D13 | the spewer's custom anim | played (`inst:178`) | played since update 20261117070000 (1353303 step 0) | closed; LV3 E on ma-larva |
| D14 | the larva with slot 0 = 3 | respawns and disappears at once (`inst:77-87`), or no respawn with the as_rows' gate on cmd 37 | no respawn; at a load despawned by its spawn event (`rows:32`) | LV4 / L5 read `larva=none\|dead`; no `seen 13533` clause after k3 |
| D15 | the escort out of range | `npc_escortAI`'s player check (its fail rule unread here) | ESCORT 230126 at 100 yd fails 7046 (`cr:90-92`) | nobody (CT7) |

Equal by construction: the four bosses' spells, their timers and targets (`rows:35-49` copy `cc`, `ls`, `nx`, `pt` one to one; the
target types 1 victim, 4 random, 0 self), slot 1 = 3 at the Cursed's death, Zaetar's spawn point and life, Noxxion's faction 14 after the
first aside on both (not his template 16: `nx:73` and `rows:95` write 14), the escort's lines, its path (`cr:115-197` are the
`script_waypoint` points), its pauses (WP2 8 s, WP5 3 s, WP6 4 s, WP10 3 s), the creator's use and the credit at WP13 + 3 s.

## 1.17 Under the loaded module (what the as_rows state adds on a C++ world)

| Rows the package writes | Acts on a C++ world? | Why |
|---|---|---|
| `ai_name` EventAI on 12201, 12203, 12225, 13282 (`rows:15-18`), 13716 (`cr:19`) | no | the script name wins in `selectAI` |
| the boss events 1220101-1328204 and the generic 1222550 / 1328203 | no | their creatures run C++ AIs |
| 1353304 (the larva's spawn under 532000) | yes | the larva has no script: EventAI on both; with slot 0 = 3 it despawns a larva the C++ also removes (`inst:51-55`): the same end |
| the cmd 39 to 1353303 on 1353302, and its cmd 37 gated by 349002 (`rows:105`, `:107`) | yes | the larva's own rows; while the spewer works both respawn the same guid 54127 at +4 (a07 Krok 5 saw one larva, `seen 13533` mx 2); with slot 0 = 3 the gate stops the C++ order too (D14) |
| `gameobject_spawn_state` 32892 under 532000 (`rows:113`) | yes | the same state 2 the C++ sets (`inst:69-72`) |
| `quest_template` 7046 StartScript and `quest_start_scripts` 7046 (`cr:107-113`) | no | over at once under 230121 (the C++ loaded) |
| the DB tome 1371690 and its `gameobject_scripts` (`cr:98-101`, `:203`) | no | spawntime -60: spawned by script only, and only 1371620 spawns it; the C++ tome is a summon of the same entry, which `go_book_celebras` serves |
| `creature_movement_template` 13716 (`cr:115-197`) | no | the C++ escort walks `script_waypoint`; the Redeemed's spawn is not a waypoint mover |

Verdict: a C++ world carrying the as_rows runs the C++ behaviour; the only rows that act there (the larva's) give the C++ result.

## 2. Existing cards (read)

| Old card | Covers | Measures what it claims? | Replaced by |
|---|---|---|---|
| a07 (166 lines, two-mode) | the Redeemed hidden and shown, the larva's respawn and slot 0, `.debug instancedata 0 3`; Krok 5 on C++ by a `module load` | partly: Krok 2 reads `Instance data 0 = 1` (D1, rows-only); Krok 5 switches the world ( forbids) | ma-celebras-cursed (CC1, CC5, CC6), ma-larva (LV1, LV4), ma-reload |
| a07-d6 (173) | a07 plus a B175 forbid | the same | the same |
| a07i3 (137) | a07 Krok 1-4 on i3 | the same as a07 Krok 1-4 | the same |
| a41 (254, generated by `maraudon_celebras_split.py`, rows on i1) | the escort: the accept, the walk, the tome, the stone, the credit, the turn-in; Krok 5 the timeout | yes; its reads are kept (npcFlags, `trtfollow`, the tome click by `object_entry`, `stone line heard`, `GO State`, `gn redeemed=gone`); the world proof forbids the C++ class (a twin) | ma-escort, ma-escort-timeout |
| a41c (254, C++ on i2) | a41's twin | yes; the twin form is gone | ma-escort, ma-escort-timeout |
| ar08 (117, C++ only) | accept, walk, tome, emote, the timeout | yes; its notes (the X-as-Z `ResetEscort`, the tome left after a timeout) went to 8.4 | ma-escort, ma-escort-timeout |

Rewritten 4 (ma-celebras-cursed and ma-larva from a07; ma-escort and ma-escort-timeout from a41 / a41c / ar08), new 11, removed 6 (all
six old cards; none kept).

## 3. Gap classes (every E and U line)

- **E** (3): CE22 (the stone scene), NX4 (Noxxion's other shape), LV3 (the spewer's anim; no wire line, a shot at each spew).
- **U** (8): CE18 (the escort's party; One alone), CE21 (an evade on the path; nothing hostile left), CT8 (where `ResetEscort` puts him),
  LV5 (lock 99 is DBC; One a warrior), TD3 (the Boulder restore; One alone), ZS3 (a ten-minute
  hold), L6 (no path stores IN_PROGRESS), T6 (Lunar Festival off).

## 4. Party spec

One alone (`party = ["One"]`, `group = false`), a level 60 warrior, `.god on` in the setup (the fights are read, not survived). GM only
for the setup and for reads (`.gm on/off`, `.god on`, `.instance unbind 349`, `.go creature|xyz`, `.damage`, `.die`, `.additem`,
`.quest add|remove`, `.modify rep`, `.debug instancedata`, `.gobject info|near`, `.list auras`, `.npc info`, `.npc aiinfo`, `.npc summon`,
`.aura`, `.combatstop`), each that stands in for a player act marked `# FALLBACK`. A pull is One at `.gm off` 2 yd from the unit; a
click or a gossip is One at `.gm off` within 3 yd; the whole escort runs at `.gm off` (the ESCORT condition and the C++ player check see
the player; `.gm on` hides him from NEARBY_PLAYER-type checks). No bot.

**Lead faction:** the lead follows the faction of the content (Maraudon is neutral; the cards play One unless an NPC or a quest is faction-gated), and a quest added by a GM command is the lead's own side's form.
- `ma-vines`: One. The quest is 7041 "Vyletongue Corruption" (RequiredRaces 589, Alliance, giver Talendria 11715), not 7029 (RequiredRaces 434, Horde, Vark Battlescar 11823); the same source item 17693 and the same 13696 x8 kill.
- `ma-theradras`: One. Only 7065 is taken (RequiredRaces 589); 7064 is Horde only and is not added.

## 5. Card plan (15 cards, the whole of Maraudon)

| Card | Group | World | Steps | Measures | Est |
|---|---|---|---|---|---|
| ma-celebras-cursed | `Celebras` | both | Setup; Fight; Death | CC1-CC8 | 140 s |
| ma-escort | `Celebras` | both | Setup; Legends; Accept; Tome; Stone; End; Lost | CE1, CE3-CE16, CE20, CE22, CE23, GS1-GS4 | 420 s |
| ma-escort-timeout | `Celebras` | both | Setup; Accept; Unread; Back; Again | CE7, CE9, CE23, CT1-CT4, CT6 | 260 s |
| ma-larva | `Larva` | both | Setup; Spew; Again; Stopped | LV1, LV3, LV4, LV6, NX13 (proof) | 140 s |
| ma-vines | `Vyletongue` | both | Setup; Vial; Heal; Scion | VV1-VV5, NX13 (proof) | 190 s |
| ma-noxxion | `Noxxion` | both | Setup; Fight; Aside; Back; Death | NX1-NX7, NX9, NX11, NX13, CE2 | 160 s |
| ma-landslide | `Landslide` | both | Setup; Fight; Half; Death | LS1-LS4, LS6 | 120 s |
| ma-theradras | `Theradras` | both | Setup; Fight; Death; Zaetar | TD1, TD2, TD4-TD8, ZS1, ZS2 | 140 s |
| ma-reload | `_dungeon` | both, i2 or i3 only | Setup; Done; Out; In; Reads; Control | CC8, L1-L5, L7, X1, X2 | 200 s (+ the wait) |
| ma-vyletongue | `Vyletongue` | any | Setup; Fight | VY1, VY2, VY4, CE2 | 100 s |
| ma-razorlash | `Razorlash` | any | Setup; Fight | RZ1-RZ3 | 70 s |
| ma-gizlock | `Gizlock` | any | Setup; Fight | GL1-GL4 | 60 s |
| ma-rotgrip | `Rotgrip` | any | Setup; Fight | RG1, RG2 | 60 s |
| ma-rares | `Rares` | any | Setup; Meshlok | MS1-MS3 | 80 s |
| ma-khans | `Khans` | any | Setup; Maraudos; Veng; Rooted | KH1-KH5 | 170 s |

"both" = a card whose rows differ between the worlds (the module's units, the instance's slots and objects); "any" = no module line and
no slot read. The lab runs every card on a C++ and a rows world either way. Known reds to expect on rows only: VV3 if the corrupted vine
stays (D6, a rows defect then).

### 5.1 Card spec for `ma_cards.py`

Write `test-cases/Maraudon/ma_cards.py` on the pattern of `ZulFarrak/zf_cards.py` and `Sunken-Temple/st_cards.py` (their `wait_for`,
`pick`, `pick_alive`, `pick_foe`, `clear_target`, `gossip_read`, `hp_to`, `lab_proof`, `gm_kill`, `minion_sweep`, `reload_steps`) and
`Uldaman/uld_cards.py` (`reload_steps` with `RELOAD_UNLOAD_DELAY_MS` 20000, `GM_HIT = ".damage %d 1 585"`, `plain_boss`, `render`,
`write_card`, `update_map`, `retire`), `Wailing-Caverns/wc_cards.py` (`gated_dmg`, `kill_nearby`, `EC`), and a41's Lua (`trtaccept`,
`trtfollow`, `trtq`, `trtwatch`). `OUTSIDE`, `UNBIND`, `ENTRANCE` as in 1.3. Each card's `[card]`: `dungeon = "Maraudon"`,
`suites = ["Maraudon"]`, `covers = ["modules/mod-maraudon/"]`, `depends` = core module, `rows:Maraudon`, `trt:crates/trt/`; `[env] party =
["One"]`, `group = false`. Quotes cite the row ids. Card text, step names and comments in English. `retire` removes the six old cards and
their `MAP.tsv` (lines 201-206) / `INDEX.md` (21-23, 349 and the a41c / ar08 lines) entries.

Rules every card keeps:
- Every Setup opens with the lint's lab proof (`{mark="ai"}`, `.npc aiinfo` at the card's unit, `wait 2`); the "both" cards' premise
  accepts `<C++ class>|CreatureEventAI` (ma-larva and ma-vines at Noxxion by a SETUP hop and back; ma-reload at the Cursed).
- Every NPC aura is a `.list auras` read in the form `id: <spell> eff: 0 type: `; a faction is `.npc info` `Faction: N`; npc flags
  `npcFlags: N.` (a41); a GO is `.gobject info` `GO State: N` or `.gobject near R` by name.
- Every slot is `.debug instancedata N` -> `Instance data N = V`, read after a `.gps` chat line inside the window; only slots 0 and 1,
  slot 0 only at 3. `.debug instancedata 0 3` is the only slot write, a FALLBACK quoted "the disarm by GM: lock 99 is not One's (LV5)".
- Every kill is an `until` on `UnitName('target')` first; a GM kill of a unit the card does not fight is marked FALLBACK; GM hits are
  `.damage N 1 585`, in steps small enough that an HP event fires at its mark (the client's percent rounds up: push to 48, not 50).
- A summon reaches a `.gm off` client about 3 s late: every pick of a summoned unit (13743, 13456, 12238, 13696, 11783, the khans after
  their update) is a `pick_alive` loop, never a single `TargetByName`.
- `.gm on` hides One from NEARBY_PLAYER and escort checks: the escort, the tome, every pull and every gossip run at `.gm off`.
- GM `.damage` in spell form passes immunity; any immunity probe is `.cast <id> triggered` and reads `Immune` (none planned here).
- benilla Lua has no `GetItemCount` (bags are scanned with `GetContainerNumSlots` / `GetContainerItemLink`) and no
  `GetNumGossipAvailableQuests` (count with `table.getn({GetGossipAvailableQuests()})/2`).
- A creature group with AGGRO + EVADE together (flags 15, 1.15 T2) drags the group into evade: no `.combatstop One` within 40 yd of a
  living flags-15 pack; the setup hops land at spots cleared by `kill_nearby` first.
- Quests that need reputation get `.modify rep` in the Setup (section 6 point 10 names any; 7046 / 7044 / 7064 / 7065 / 7066 / 7029 carry
  none in the base read).
- `seen <entry>` fires when a unit enters the client's view or at its death, not on a later GM hop: every `seen` window opens at a mark
  set before the unit can appear, with One already in range.
- Mobs that follow the player interrupt casts: before a reading hold every living trash within 30 yd is swept (`minion_sweep`, ST).
- The player walks into reach (3 yd) before every click and every gossip; the menus open out of combat.
- Every window is bounded by marks inside its step; every chat forbid has a chat line inside its window (a `.gps`); yells that reach
  only chat take `anchor_log = "chat"`.
- Triggered or self-cast spells (21909, 21968, 21808, 21687) are read as `X by Y`, not `start`.
- Premises are `premise=True`. The `.god on` One never dies: no kill yell is read.

**ma-celebras-cursed** (CC1-CC8), timeout 300
- Setup: new instance, `OUTSIDE`, `UNBIND`, `ENTRANCE`, `.go creature 55104` (SETUP hop, mark `ci`), lab proof at the Cursed (premise E
  `celebras_the_cursedAI|CreatureEventAI`); `.debug instancedata 1`: premise `Instance data 1 = 0`; `redeemed=nil` (CC1) at ci+2.
- "Fight": `.gm off`, pull the Cursed (mark `a`), hold in melee 34 s (`pick_alive` on the Cursed; the Forces swing), `redeemed=nil` at
  a+30. Checks: CC7 (a..a+4), CC3 (a+1..a+4), CC2 (a+7..a+10), CC4 (a+29..a+33 and `seen 13743` a+29..a+36), CC1 F `seen 13716 hp` ci..d.
- "Death": the Forces (three plus the summoned) by `kill_nearby` (`.damage 3000 1 585`, FALLBACK: the Forces are not the card's), then
  the gated kill of the Cursed (mark `d`), `.debug instancedata 1` at d+3, `redeemed` Lua at d+5, shot `redeemed` at d+6. Checks: CC5,
  CC6.

**ma-escort** (CE1, CE3-CE16, CE20, CE22, CE23, GS1-GS3), timeout 720
- Setup: new instance, the Cursed's spot as above, the Forces and the Cursed by GM (FALLBACK: their fight is ma-celebras-cursed's), the
  Redeemed's `pick_alive` (premise E `seen 13716 hp`), lab proof at him (premise `celebrasSpiritAI|CreatureEventAI`).
- "Legends": `.quest add 7044`, `.additem 17703`, `.additem 17702` (FALLBACK: the two parts are loot, CE2); `.gm off`; walk into reach;
  `gossip_read` (GS1); turn 7044 in (mark `t44`). Checks: GS1, CE1.
- "Accept": `.npc info` (mark `f0`, premise `npcFlags: 3.`), take 7046 (`trtaccept`, mark `acc`), `.npc info` at acc+3 (mark `f1`),
  `trtq` (mark `qa`). Checks: CE3, CE4, `qlog done=nil` premise.
- "Tome": follow (`trtfollow('Read this tome', '.go creature 55105')`, STALL FALLBACK as a41), `wait_for` "Read this tome" (mark `rd`),
  `.gobject near 5` at rd+2, `.gobject info` at 32917 at rd+5 (mark `g0`), `wait_for` the emote (mark `em`), walk to 652.5 77.0 (2.9 yd
  north of the tome, clear of him), click `{ object_entry = 178965 }` at em+1 (mark `tk`), `.gobject near 5` at tk+3. Checks: CE5,
  CE6, CE7, CE8, CE9, CE10 (premise), CE11, CE12, CE13.
- "Stone": follow until his stone line (`trtwatch`, mark `w5`), `.gobject near 20` at w5, follow until "My scepter" (mark `gd`),
  `.gobject info` at 32917 at gd+2, shot `stone` at gd+3. Checks: CE14, CE15, CE22.
- "End": follow to the end (`trtfollow(nil, ...)`, mark `end`), `trtq` at end+5, `.npc info` at end+6, turn 7046 in (mark `t46`), `trtq`,
  bag scan. Checks: CE16, CE20.
- "Lost": `gossip_read` (GS2), delete 17191 (Lua), `gossip_read`, option 0 (mark `ls`), bag scan at ls+5. Checks: GS2, GS3.
  FERR from Setup.

**ma-escort-timeout** (CE7, CE9, CE23, CT1-CT4, CT6), timeout 480
- Setup: as ma-escort's, `[setup] quests_rewarded = [7044]` (a41).
- "Accept": as ma-escort (mark `acc`).
- "Unread": follow to "Read this tome" (mark `rd2`), the emote (CE9), shot `tome_unread` at rd2+3, wait 38 (no click). Checks: CE7, CE9,
  CT4 (F to the step's end; the `.gps` at rd2+40 is the chat line inside it).
- "Back": `gn` Lua at rd2+41, `trtq`, `until` he is targetable (every 4 s, 20 tries, mark `rb`), `.npc info` at rb+1. Checks: CT1, CT2,
  CT3.
- "Again": abandon 7046 (Lua `SelectQuestLogEntry` + `SetAbandonQuest` + `AbandonQuest`, mark `ab`), walk into reach, accept again
  (mark `acc2`). Check: CT6.

**ma-larva** (LV1, LV3, LV4, LV6; NX13 proof), timeout 300
- Setup: new instance, `ENTRANCE`, `.go creature 54445` (SETUP hop), lab proof at Noxxion, `.go xyz 935.5 -372.0 -50.4 349` (SETUP hop by
  the spewer, mark `lv`; the trash within 30 yd by `kill_nearby`, FALLBACK), `.list auras` at the larva at lv+2 (LV6), `larva=alive`
  premise.
- "Spew": `.gm off`, a shot of the spewer (`k1i`, the camera on GameObject 32892), gated kill of the larva (mark `k1`), a shot of the
  spewer right after the death line (`k1s`), `larva` Lua at k1+7. Checks: LV1 (k1), LV3 (eyes on `k1s` against `k1i`).
- "Again": the same (marks `k2`, `k2i`, `k2s`). Checks: LV1 (k2), LV3 (`k2s`).
- "Stopped": `.debug instancedata 0 3` (FALLBACK, mark `d3`), gated kill (mark `k3`), `.gps` and `.debug instancedata 0` at k3+4, `larva`
  Lua at k3+8. Check: LV4.

**ma-vines** (VV1-VV3, VV5; NX13 proof), timeout 300
- Setup: new instance, proof at Noxxion, `.quest add 7041`, bag scan for 17693 (`.additem 17693` if absent), `.go xyz` by the orange
  crystal pool (point 7 gives focus 1203's spot; until then `.additem 17696`, FALLBACK, and VV1 is "nelze posoudit").
- "Vial": `.gm off`, use 17693 (`UseContainerItem`) at the pool (mark `fv`), bag scan at fv+4. Check: VV1.
- "Heal": `.go xyz 941.8 -133.6 -61.1 349` (SETUP hop 3 yd from the vine 32907), `kill_nearby` first, `.gm off`, use 17696 and click the
  vine `{ click = 32907 }` while `SpellIsTargeting()` (mark `hv`), `.gobject near 5` at hv+3. Checks: VV2, VV3.
- "Scion": `pick_alive('Noxxious Scion')`, gated kill (mark `ks`), `trtq` at ks+2. Check: VV5.

**ma-noxxion** (NX1-NX7, NX9, NX11, NX13), timeout 300
- Setup: new instance, `ENTRANCE`, `.go creature 54445` (SETUP hop), `kill_nearby` 30 yd (FALLBACK), lab proof at Noxxion.
- "Fight": `.gm off`, pull (mark `a`), melee hold to a+19. Checks: NX1, NX2.
- "Aside": mark `s` at a+19, `TargetByName('Noxxion')` at s+3, shot `aside` at s+3, the Spawn by `pick_alive` and gated kills (`.damage
  1000 1 585`, FALLBACK) until s+14. Checks: NX3, NX4, NX5, NX7, NX9.
- "Back": mark `b` at s+15, `TargetByName` at b+2, melee hold to b+14. Check: NX6.
- "Death": gated kill (mark `d`), the corpse and `.npc info` at d+2. Check: NX11.

**ma-landslide** (LS1-LS4, LS6), timeout 240
- Setup: new instance, `ENTRANCE`, `.go creature 89018` (SETUP hop), `kill_nearby`, lab proof at Landslide.
- "Fight": `.gm off`, pull (mark `a`), hold to a+11. Checks: LS1, LS2.
- "Half": `hp_to` 52 (mark `h5`), then 48 (mark `h`), hold to h+10. Checks: LS3, LS4.
- "Death": gated kill, the Shardlings by `kill_nearby`, `.combatstop One` (no flags-15 pack within 40 yd here).

**ma-theradras** (TD1, TD2, TD4-TD8, ZS1, ZS2), timeout 300
- Setup: new instance, `ENTRANCE`, `.quest add 7065`, `.go creature 55342` (SETUP hop), `kill_nearby`, lab
  proof at Theradras.
- "Fight": `.gm off`, pull (mark `a`), hold to a+26. Checks: TD1, TD2, TD4, TD5.
- "Death": gated kill (mark `d`), `trtq` at d+3. Checks: TD6, TD8.
- "Zaetar": `pick_alive('Zaetar''s Spirit')`, walk to 3 yd, `gossip_read`. Checks: ZS1, ZS2.

**ma-reload** (CC8, L1-L5, L7, X1, X2), timeout 420, i2 / i3 only
- Setup: new instance, `ENTRANCE`, `.go creature 55104` (SETUP hop), lab proof at the Cursed.
- "Done": the Forces and the Cursed by GM (FALLBACK), `.debug instancedata 0 3` (FALLBACK), `.debug instancedata 0` and `1` (premises 3
  and 3).
- "Out": `ENTRANCE` hop, walk south into 3126 (mark `out`), `.gps` at out+3 (X2), `reload_steps()` (the unload delay, a marker).
- "In": walk into 3134 (-1182.0 2862.0, mark `in`), `.gps` at in+2 (X1).
- "Reads": `.debug instancedata 1` and `0` at in+5 (L1, L3), `.go creature 55105` (SETUP hop): `redeemed` Lua (L2), the Cursed's state
  (L7), `.go xyz 935.5 -372.0 -50.4 349`: `.gobject info` at 32892 (L4), `larva` Lua (L5).
- "Control": the marker and the run id (as uld-reload).

**ma-vyletongue**, **ma-razorlash**, **ma-gizlock**, **ma-rotgrip** (VY1, VY2, VY4; RZ1-RZ3; GL1-GL4; RG1, RG2), world any
- `plain_boss`: new instance, `ENTRANCE`, SETUP hop to the spawn guid (54579, 54474, 56538, 89002), `kill_nearby` 30 yd (FALLBACK),
  `.gm off`, pull (mark `a`), melee hold to the last window's end, gated kill. Gizlock's yell is read in chat (`anchor_log = "chat"`).

**ma-rares** (MS1-MS3), world any
- Setup: new instance, `.go xyz 731.1 -74.0 -57.5 349` (SETUP hop). MS1: `TargetByName` either. If the Lurker holds the pool,
  `.npc summon 12237` (FALLBACK, quoted "the pool gave the Lurker; Meshlok by GM for his spells"), `pick_alive`.
- "Meshlok": pull (mark `a`), hold to a+20, gated kill. Checks: MS2, MS3.

**ma-khans** (KH1-KH5), world any
- Setup: new instance, `.additem 17757` (FALLBACK: the amulet is 7067's chain), `.go xyz` 3 yd from 54684 (SETUP hop).
- "Maraudos": `.gm off`, `TargetByName('Spirit of Maraudos')`, use 17757 on the target (`UseContainerItem`, then `SpellTargetUnit('target')`
  if `SpellIsTargeting()`, mark `u1`), `pick_alive('Maraudos')` at u1+3, melee (mark `m`) to m+15, gated kill. Checks: KH1, KH3.
- "Veng": the same at 53970 (marks `u2`, `v`), hold to v+12. Checks: KH2, KH4.
- "Rooted": while Veng lives, `.aura 12747` on One (FALLBACK, mark `r`), `.gps` at r+4, gated kill. Check: KH5.

## 6. Open SELECTs (the lab, read-only)

Answered (the lab, 2026-11-02): the port notes `## Resolution` and the port notes;
folded into the cards and the rows above by the review (9.1, "the lab’s answers").

The questions are in the port notes; the answers go to
the port notes and then to a section 6.1 here. Points, in short:

1. `creature_template` (`ai_name`, `script_name`, `health_max`, `faction`, `npc_flags`, `unit_flags`, `spell_list_id`, `flags_extra`) of
   12201, 12203, 12225, 13282, 13716, 13533, 12236, 12258, 13596, 13601, 12237, 12242, 12243, 13738, 13739, 12238, 13456, 13743, 13696 on
   each world: which carry the package.
2. `instance_data_slot` WHERE `map` = 349 (the slots the generic store types).
3. `map_template` 349 `script_name` per world.
4. `gameobject_spawn_state` WHERE `guid` = 32892; `gameobject` 32892, 32917, 1262070, 1371690 (state, spawntime).
5. `conditions` 532000, 349002, 349003, 349006, 349010, 349011, 349013-349015, 230000, 230121, 230126, 230130, 53490-53502 (the INSERT
   IGNORE entries another package may have written first; the menu's conditions).
6. `creature_ai_events` / `_scripts` on 13533, 12225, 13716, 13282, 13696 per world (the timers of VV4).
7. `spell_script_target` and `conditions` for 21885, 21960, 21884; the position of a `gameobject` with `gameobject_template` type 8 and
   data0 1203 on map 349 (the orange crystal pool, ma-vines' walk).
8. `gameobject_template` 178905, 178904, 178559, 178965, 178964 (names for the `.gobject near` reads, the trap's charges, lock 99's
   data); `lock` 99 if the table exists.
9. `creature` 54127 / 55105 spawn times; `pool_template` / `pool_creature` 34901.
10. `quest_template` 7046, 7044, 7029, 7041, 7064-7067 (`RequiredMinRepFaction`, `RequiredRaces`, `SrcItemId`) and their
    `creature_questrelation` / `creature_involvedrelation`.
11. `script_waypoint` 13716 against `creature_movement_template` 13716 (the C++ path and the rows path the same).
12. `npc_text` 6373, 6375, 6354, 6336; `broadcast_text` 8852, 8948-8955 (the exact chat lines).
13. `creature_groups` with leader 55104, 54579 and the flags-15 groups of 1.15 T2.
14. `creature_spells` 122360, 122580, 136011, 137380, 137390, 122370 (the windows of 1.13).
15. `creature_loot_template` / `reference_loot_template` rows with item 17702, 17703, 17757, 17191 (CE2, KH6).

`Instance.UnloadDelay` is known (20000 on i2 / i3, 1800000 on i1 / w1 / w2): no SELECT.

## 7. Notes for the first runs (guesses, said)

- NX3: whether `TargetByName` refuses a NOT_SELECTABLE unit in the 1.12 client is a guess; if it still targets him, the Lua returns
  `UnitCanAttack('player','target')` false and the clause takes `nox=aside` from either.
- NX6 / D7: on rows the masked Volley and Uppercut may fire at once at b; on C++ they resume their remaining time. The window b..b+14
  holds both (Volley's 9 s repeat).
- NX9 / D5: a rows Spawn has no `AttackStart`; at 8 yd from a fighting One it aggroes by range in a tick. If a rows run shows no
  `attack start by 13456` in s-1..s+5, it is a rows defect (D5), not the card.
- VV3 / D6: the corrupted vine's trap has charges 1; whether a used trap despawns by itself is not read here. If the rows run still
  lists the corrupted vine, D6 is a rows defect (the generic store has no `OnGameObjectCreate`).
- VV2 (settled by the review): 21885's target 40 is chosen by the server (the nearest scripted object within range), no cursor is
  raised; the item use alone casts it, and a click on the trap would stop the run.
- LV4 / D14: on C++ with the as_rows applied the cmd 37 is gated, so nothing respawns; on a C++ world without them the larva respawns
  and disappears at once (`inst:77-87`): `larva=none|dead` holds both; no `seen 13533` clause after k3.
- CT1: the C++ leaves 30 s after the emote, the rows at rd + 36: a41 Krok 5 measured both inside rd2+41.
- CT3 (corrected by the review): `ResetEscort` ends in `DisappearAndDie`, so both worlds bring him back by the 60 s respawn of 55105
  (230 point 9); the `until` takes 80 s. CT8 (the X-as-Z teleport) is moot: he dies in the same call.
- CT7 / D15: the C++ `npc_escortAI` player check and its fail are not read in this sheet (section 6 point 11 does not cover it); left
  for the module task.
- KH5: event 33 reads the khan's target rooted and condition 2428 a distance of 8; `.aura 12747` roots One. A premise reads the root on
  One (`rooted=yes`, the icon); if the khan then does not move, KH5 is red.
- The 15 cards make 15 new instances: at most 5 an hour per account, so the lab spaces them.
- A `creature_ai_*` change on a lab world needs a world restart before the next run (trt `type5-skip-missing` README).

## 8. Coverage check (Opus, 2026-11-02)

Board task MA1 box 1. An independent inventory of map 349 from the base SQL and the updates: every `creature` entry with a script name,
an EventAI, a spell list, a path, a group or a pool; every `gameobject` with a script, lock, trap spell or spawn state;
`areatrigger_teleport`, the quests that start, end or count on a map-349 unit or object, `gossip_menu` 5349 / 50006 / 6906; against the
module C++ (7 names) and the d6 as_rows packages at 307ee7c97.

### 8.1 Every row to its card

| Card | Rows |
|---|---|
| ma-celebras-cursed | CC1-CC8 |
| ma-escort | CE1, CE3-CE16, CE20, CE22, CE23, GS1-GS4 |
| ma-escort-timeout | CE7, CE9, CE23, CT1-CT4, CT6 |
| ma-larva | LV1, LV3, LV4, LV6, NX13 |
| ma-vines | VV1-VV5, NX13 |
| ma-noxxion | NX1-NX7, NX9, NX11, NX13, CE2 |
| ma-landslide | LS1-LS4, LS6 |
| ma-theradras | TD1, TD2, TD4-TD8, ZS1, ZS2 |
| ma-reload | CC8, L1-L5, L7, X1, X2 |
| ma-vyletongue | VY1, VY2, VY4, CE2 |
| ma-razorlash | RZ1-RZ3 |
| ma-gizlock | GL1-GL4 |
| ma-rotgrip | RG1, RG2 |
| ma-rares | MS1-MS3 |
| ma-khans | KH1-KH5 |
| none (M) | CE17, CE19, CT5, CT7, LV2, LV7, NX8, NX10, NX12, LS5, VY3, KH6, T1-T5, T7-T12, X3, X4 |
| none (U) | CE18, CE21, CT8, LV3, LV5, TD3, ZS3, L6, T6 |

### 8.2 Verdict per card

| Card | Verdict |
|---|---|
| ma-celebras-cursed | a07's Redeemed reads kept; the spells new; no slot 0 |
| ma-escort | a41's reads kept, plus the Legends turn-in, the menus and the lost scepter; one card for both worlds |
| ma-escort-timeout | a41 Krok 5 and ar08, plus the second escort |
| ma-larva | a07's larva reads without D1 (slot 0 read only at 3) and without the module load |
| ma-vines, ma-noxxion, ma-landslide, ma-theradras, ma-reload | new; the module's other pieces |
| the six "any" cards | new; base rows, the whole dungeon |

### 8.3 Facts the check corrected

- The rows header (`rows:11-12`, "Celebras the Redeemed keeps his C++ escort in the core") is stale: `cr` writes the escort as rows,
  and `celebras_spirit.cpp` is in the module (README:18).
- The module README's "Module off" (README:22-24: the 7046 escort "can never be completed") is stale for the same reason.
- a07 Krok 2's `Instance data 0 = 1` is rows-only (D1): the C++ never stores the larva's 1.
- Noxxion comes back from his first aside as faction 14, not his template 16 (`nx:73`, `rows:95`): equal on both, a note only.
- The C++ `GetData` answers slot 0 and 1 only; a07's slot-0 read at 3 holds on both, at 1 only on rows.

### 8.4 Rows defects and module defects

Rows defects: none known before a run. D6 (the vine) and D5 (the Spawn's attack) become rows defects if their clauses go red on rows.
D8, D9, D10, D11, D12 are the divergences `cr:11-17` accepts.

Module defects (C++, for a separate module task; no null dereference found: every pointer in the seven scripts is checked before use):

1. `cs:56-62`: `Reset` runs on every escort evade (`ScriptedEscortAI.cpp:197-211` calls it) and zeroes `m_uiPhase`, `Event_Timer`,
   `auraGUID` and `m_bBookRead`: an evade while paused at WP4 leaves him paused for good, and the summoned aura's guid is lost (a leak
   until the instance unloads).
2. `cs:161`: the tome is summoned with respawn -1 and `ResetEscort` never removes it: after a timeout it stays, and a second escort
   summons a second tome on the same spot.
3. `cs:92-99`: WP5 shows two Blue Auras (the DB one respawned for 6 min and a summoned one); the rows copy it (`cr:66-68`).
4. Dead code: `cs:33` `SPELL_CHANNEL` 21916 (never cast) and the commented cast at `cs:165`; `auraGUID` kept as a raw `uint64`.
5. `nx:46-53`: `Reset` clears `Invisible` without undoing `nx:113-117`: an evade inside the 15 s leaves Noxxion faction 35, not
   selectable, in shape 11686 until he dies or respawns (no one can attack him to make him die).
6. `inst:198`: a redundant `bRespawnSpewedLarva &&` inside its own branch; `inst:192` zeroes `vineGuid` even when no corrupted vine was
   found (one try only).
7. Core, not the module: `ScriptedEscortAI.cpp:343` `NearTeleportTo(fRetX, fRetY, fRetX, o)` passes X as Z.
8. Stale texts: `rows:11-12` and README:22-24 (8.3).

### 8.5 Rules carried in from the ZF and ST reviews

| Lesson (source) | In this spec |
|---|---|
| a card tests only its own mechanic (BFD 9.1, ZF 8.5) | the Cursed's fight is ma-celebras-cursed's; ma-escort kills him by GM (FALLBACK) |
| a world premise accepting either line (RFK 9.1) | every "both" card |
| the lone level 60 warrior One (SFK 9) | `.god on`; CE18, TD3 U; LV5 U (lock 99) |
| NPC auras by `.list auras`, the form `id: S eff: 0 type: ` (RFK 9.1) | LV6 |
| walk into reach before a click (RFK round 2) | the tome, the vine, every gossip |
| spell-form GM hits `.damage N 1 585`, small steps; push to 48 (ZF 7) | every gated kill and `hp_to`; LS3 |
| windows bounded by marks inside their step; chat-only lines take anchor_log chat (SFK 9) | `ci`, `a`, `d`, `rd`, `em`, `tk`, `w5`, `gd`, `s`, `b`, `h`, `k1`-`k3`, `hv`, `in` |
| the lint's lab proof opens every Setup (SFK 8.5) | every card |
| at most 5 new instances an hour (BFD round 2) | section 7: 15 instances |
| a load inside a card through the unload delay, a marker and a control step (uld-, zf-reload) | ma-reload |
| only slots the C++ `GetData` answers (ZF) | 0 (at 3 only) and 1 |
| a summon reaches a GM-off client about 3 s late: pick in a loop (ST 9.2) | every summoned unit by `pick_alive` |
| `.gm on` makes a player invisible to NEARBY_PLAYER conditions (ST 9.2) | the escort and every pull at `.gm off` |
| GM `.damage` in spell form passes immunity; probe with `.cast <id> triggered`, read `Immune` (ZF 9.3) | no immunity read planned; the rule in 5.1 |
| benilla Lua has no `GetItemCount` and no `GetNumGossipAvailableQuests` (ST 9.3) | bag scans; `table.getn({GetGossipAvailableQuests()})/2` |
| a creature group with AGGRO + EVADE together drags the group into evade (ZF 9.3) | 1.15 T2; no `.combatstop` near a flags-15 pack |
| quests may need reputation, `.modify rep` (ST 9.3, rep 910) | section 6 point 10; none known |
| `seen` fires on entry or at death, not on a later GM hop (ST 9.3) | `seen` windows open before the unit can appear |
| mobs that follow the player interrupt casts: minion sweep (ST 9.3) | `minion_sweep` before every reading hold |
| no `.go` past a door the card has not opened (feedback "card plays like a player") | Maraudon has no door on the way; the hops are marked SETUP |

### 8.6 The gaps checklist (`agent-wiki/gaps-checklist.md`), the ten questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | every M row names a read a wrong world or a broken script changes (a slot value, a line, a `seen`, a cast, a flag); the F clauses (CC1, CE11, CE13, CT4, LS3, NX7, VV3, LV4) fall on a script that fires too eagerly or not at all |
| 2. GM-set vs played | played: the pulls, the 7044 / 7046 turn-ins, the escort, the tome, the vial, the amulet, the walk out and in. GM-set: slot 0 = 3 (LV5 U), the parts and the amulet, the Cursed's death in the escort cards, Meshlok's summon, the root on One |
| 3. places a player cannot reach | none: every hop is to a spawn or a point inside a door-less dungeon |
| 4. which world | the lab proof premise in every "both" card |
| 5. shortcut kills | every boss to its windows in melee, then a gated kill; the Forces and the Spawn by `kill_nearby` / gated hits |
| 6. anchored windows | every window hangs on a mark set by the act or a `wait_for` (`a`, `rd`, `em`, `tk`, `gd`, `d`, `k1`), not on counted seconds from Setup |
| 7. scaled | nothing scaled (ZS3, LS5, NX10 left out instead) |
| 8. what the card does not see | the two E shots (stone, aside) and the nine U rows |
| 9. console errors | FERR from Setup in every card |
| 10. staleness | `depends` = the module, `rows:Maraudon`, `trt:crates/trt/` |

## 9. Review

### 9.1 Opus review (MA1 box 2, 2026-11-02)

The builder's `ma_cards.py` (d29a605ee: 15 cards, MAP.tsv and INDEX.md, the 6 old cards removed) was read against these sources:
- sections 1.1-1.17, 5.1, 6, 7 and 8 of this sheet;
- the lab’s answers (the port notes `## Resolution`, the port notes);
- the gaps checklist (`agent-wiki/gaps-checklist.md`);
- mod-maraudon `src/` (read only) and the core's `ScriptedEscortAI.cpp`, `Unit.cpp` (visibility), `Player.cpp` (`GetGossipTextId`,
  `CanAddQuest`);
- the base dumps (`spell_template` 21884 / 21885 / 21960, `gameobject` 178905 / 178907, `gossip_menu` 5349, `conditions` 53490-53493,
  `broadcast_text` 8921-8930, `mangos_string` 101).

The fixes are in the generator, and the cards were regenerated from it (none is hand-made; `ma_cards.py --check` covers all 15):
- lint-cards: 15 clean, 0 errors;
- `play --dry`: ok on all 15;
- `cases list --index`: clean (only the two retitled Maraudon lines change).

**Findings fixed**

1. ma-celebras-cursed, Fight. A second `.gm off` stood before the mark `p`. It pulled the Cursed before `p`, so the premise
   `attack start by 12225` after `p`, and every window anchored on it, would have missed. The second `.gm off` is gone; `.gm off` at
   `p` is the pull.
2. ma-celebras-cursed, CC1. A GM sees every unit, a VISIBILITY_OFF one too (`Unit.cpp` "GMs see ... all units"). On a C++ world a
   GM-on One sees the hidden Redeemed, and each GM-on hop shows him again as a new `seen 13716`.
   - The first read `r0` now comes after the pull, at GM off.
   - The forbid `seen 13716` now reads `p..fe`. Before, it read s1..s1+40, a window that held the GM-on hop.
   - CC7 reads `attack start by 13743` mn 3 in p..p+12; it was anchored at att+0..4, and a Force may open before the Cursed.
   - The redeemed shot now has `watch = { entry = 13716 }`.
3. ma-vines, Heal. 21885 is TARGET_FOCUS_OR_SCRIPTED_GAMEOBJECT (40): the server takes the nearest scripted object, so no cursor is
   raised. The card's right-click on the trap 32907 had nothing to do, and that stops the run. Now:
   - the item use alone casts the spell; the premise `21885 by player` stays;
   - before both item casts (map 1's pool and the vine) the reach is swept (10 / 20 ticks) and One wears Divine Shield 642 (the ST
     rule: a hit aborts an item cast);
   - the shield comes off as soon as the cast is out.
4. ma-vines, VV4 (230 point 6). The Scion is held 24 s at GM off with the shield off: E `21068 by 13696` any `5413 by 13696` in
   sc..sc+25. Corruption repeats every 14-21 s, so a first cast lost to the shield still has a repeat inside the window.
5. ma-escort, CE14. The monster-say record now names the speaker (`arg2: arg1`), and the stone line is read as
   `Celebras the Redeemed: Shal myrinan ishnu daldorah`. The player's own words at the tome (CE11) are the same text. On a world that
   says them by a talk script they would end the Stone step's `until` and pass the read before WP5. The stone shot has
   `watch = { object = 32917 }`.
6. ma-escort, GS4 (230 point 12). The menu shows the text with the highest fitting condition (`Player.cpp:14411`). At g1 (7044 taken)
   only 6354 fits: E `At last, I am free of the corruption` (8925). At g2m (7046 rewarded) 53493 fits: E
   `Thank you for what you have done` (8926). 6375 / 8930 (7046 available) has probability 0 and is not read.
7. ma-escort-timeout, CT1 / CT3 / CT6. `ResetEscort` ends in `DisappearAndDie` (`ScriptedEscortAI.cpp:345`), not in `Reset`. Both
   worlds bring him back by the 60 s respawn of 55105 (230 point 9). The quotes and SHEET rows are corrected; the clauses stand. The
   tome shot has `watch = { object_entry = 178965 }`.
8. CE2 (230 point 15: quest drops -100). 7044 is taken (`.quest add`; `[setup] quests_absent = [7044]` on ma-vyletongue) and the part is
   deleted from the bags first. The player loots the corpse with auto-loot:
   - ma-vyletongue reads E `bag 17703=1 end`;
   - ma-noxxion's Death step reads E `bag 17702=1 end`.
9. ma-noxxion: the aside shot has `watch = { entry = 13282 }`. He is not selectable while aside, so a face cannot turn One to him.
10. ma-vyletongue, VY4: E `attack start by 11792` mn 2 in p..p+12 (the same reason as CC7).
11. ma-rares, Meshlok. The tidy's `.gm off` stood 3 yd from Meshlok, and the next mark `p` came after his aggro, so the premise would
    miss. `.gm on` now follows the tidy (he lets go and walks home), and `.gm off` at `p` is his first pull.
12. ma-khans, the update entry. The wire names the khan by his new entry (`who()` reads OBJECT_FIELD_ENTRY). The 1.12 client may keep
    the spirit's name, so `khan=Maraudos` and the picks by "Maraudos" / "Veng" could fail on a working world. Now:
    - KH1 / KH2 read E `attack start by 13739` / `13738 on player` in u..u+20;
    - the picks take either name once the unit is hostile;
    - the kills wait on `hp- 13739 0/` / `hp- 13738 0/`;
    - the amulet cast gets the sweep and Divine Shield (the Setup had no tidy; guards stand at 7-30 yd);
    - KH5 gets a premise `rooted=yes` (the Entangling Roots icon on One).
13. ma-reload, X1 / X2. Between the walk's `until` and the GM fallback's `until`, a Lua read (`wx1 outside`, `wi1 inside`) now proves
    the walk alone took One through. The `.gps` map read is now `Map: 1 (` with `literal`: the reply's last line
    `Have height data (Map: 1 VMap: 1)` made `Map: 1` true on map 349 as well. The spewer's larva is read at GM on: no `.gm off` in the
    12218 pack, and `DisappearAndDie` leaves nothing a GM could see.
14. ma-theradras, ZS1: "I greet you," is 8921 "I greet you, $r." (base `broadcast_text`); the quote names it.

**Per card**

| Card | Verdict |
|---|---|
| ma-celebras-cursed | fixed (findings 1, 2); C++ and rows |
| ma-escort | fixed (5, 6); GS4 now read |
| ma-escort-timeout | quotes fixed (7); clauses unchanged |
| ma-larva | accepted as built |
| ma-vines | fixed (3, 4); VV4 now read |
| ma-noxxion | fixed (8, 9); CE2 read |
| ma-landslide | accepted as built |
| ma-theradras | quote fixed (14) |
| ma-reload | fixed (13) |
| ma-vyletongue | fixed (8, 10); CE2 read |
| ma-razorlash, ma-gizlock, ma-rotgrip | accepted as built |
| ma-rares | fixed (11) |
| ma-khans | fixed (12) |

**The builder's departures and guesses, judged**

| Departure | Ruling |
|---|---|
| the orange pool on map 1, the hop out and back | accepted: 178907's only spawn is guid 99893 on map 1; 230 point 7 found none on 349 |
| LS3's forbid s2..h | accepted: a window across two steps is refused; the Fight step ends at 12 s, long before the half |
| CE5 from the monster-say record | accepted (the line comes before the follow); the record now names the speaker (finding 5) |
| `.gobject near` radius 10 | accepted: One stands beside him; 32917 and the tome are within 10 yd |
| the tome's absence at tk+9 | accepted |
| the Lost step opens the menu twice | accepted (the frame is stale after the delete) |
| NX7 anchored on `s` | accepted: s+13 ends before his return at s+15 |
| ENTRANCE unused by the fights | accepted: no doors in Maraudon; ma-reload uses it for the marker and the fallback |
| windows on `attack start by <entry> on player` | accepted (the RFK/ZF form); CC7 and VY4 moved to `p` (findings 2, 10) |
| `.gps` reads | `X: 755` accepted; `Map: 1` fixed (finding 13) |
| `.combatstop One` as the tidy's end | accepted: no boss is in a flags-15 group; the packs within 40 yd (54580 by Vyletongue, 54647 by the rare pool, 54327 by the vine) do not reach a level-60 One standing still |
| 7029 by `.quest add` | superseded by the lead-faction rule: One holds 7041 (Alliance, the same source item and the same 13696 x8 kill), so no race-illegal quest is added |
| Meshlok summoned when the pool gave the Lurker | accepted; the GM-on order fixed (finding 11) |
| the amulet on the cast target | accepted; sweep and shield added (finding 12) |
| KH5 by `.aura 12747` | accepted with the new premise (finding 12) |
| NX3 by `UnitCanAttack` | accepted (either a refused pick or a friendly pick reads `nox=aside`) |
| the escort's Lua follow, the STALL hop | accepted: `.go creature 55105` follows the live spot |

**the lab’s answers folded in**
- Point 1: health_max matches the HP dict, and the generator's comment says so. 13716 has EventAI on w1 only (the package).
- Point 6: VV4 is read (finding 4). The event_flags 1 / 0 difference of 1222501 and 1353304 between w1 and w2 is the package's.
- Point 7: there is no focus 1203 on 349, which confirms the map-1 hop.
- Point 8: the names `Healed Celebrian Vine` / `Vylestem Vine` are confirmed. Lock 99 has no item key (LV5 stays U).
- Point 9: 55105 respawns in 60 s; CT3 is corrected (finding 7).
- Point 11: `script_waypoint` 13716 has points 0-14 on both worlds; `creature_movement_template` 13716 has 1-14 on w1 and is empty on w2
  (the package is not on w2).
  - The C++ escort stops at WP13 (`Stop()`, `cs:115-117`), so it never reaches point 14.
  - The rows path's point n is the C++ point n-1, and rows point 5 waits 3000 where C++ point 4 waits 0 (the tome pause; the cards read
    lines, not the walk's timing).
- Point 12: GS4 is read (finding 6), and ZS1's text is confirmed.
- Point 15: CE2 is read (finding 8).

**First-run notes for the lab**
- ma-vines: whether 21884 lands at the map-1 pool (premise `21884 by player`). The shield and the sweep cover the casts; if
  `.aura 642` is refused, the cast may still go through.
- ma-khans:
  - the name the client shows after the update entry (`khan=` is an info line, not a check);
  - whether `UnitDebuff` gives the Roots icon (`StrangleVines`);
  - whether Veng's `move 13738` comes from the root and not from his ranged AI. A pass without a visible back-away goes to the
    owner’s look.
- ma-noxxion / ma-vyletongue: the loot click on the corpse by name. One stands in melee, so the corpse is in reach.
- ma-escort: whether `arg2` holds the speaker for CHAT_MSG_MONSTER_SAY in benilla (if it is nil, the Stone step's read is red on both
  worlds: a card defect, not a world one).
- ma-reload: needs i2 or i3 (UnloadDelay 20000), C++ and rows.

**M rows no card reads (25)**

CE17, CE19, CT5, CT7, LV2, LV7, NX8, NX10, NX12, LS5, VY3, KH6, T1-T5, T7-T12, X3, X4. The reasons are in their rows. LV7's reason is
new: the one-hit GM kill means the larva is never in combat alive.

**World split for the lab**
- C++ world and rows world, each once: ma-celebras-cursed, ma-escort, ma-escort-timeout, ma-larva, ma-vines, ma-noxxion, ma-landslide,
  ma-theradras.
- i2 and i3 only, C++ and rows: ma-reload.
- Any world (base rows only): ma-vyletongue, ma-razorlash, ma-gizlock, ma-rotgrip, ma-rares, ma-khans.

### 9.2 Round r48 (the lab’s first lab round, 2026-11-02)

Runs i1/i2-20261102-020914, i3-20261102-020911, w1/w2-20261102-020849; after the ma-rows apply (d6 893159b3c on w1)
i2-20261102-022948, w1-20261102-022923 and w1-20261102-023454. Fixed in `ma_cards.py`; each red is a card defect unless it says D.

| card / clause | world | cause | fix |
|---|---|---|---|
| ma-escort, ma-escort-timeout: Setup premise `seen 13716 hp` after kc | i1, i3 | One killed the Cursed with GM on, and a GM sees the hidden (C++ VISIBILITY_OFF) or despawned (rows) Redeemed: `seen` logged once at the entry and never at kc | the Cursed dies at GM off (`player()` before `gm_kill`), so the Redeemed's appearance is a fresh create on both worlds |
| ma-escort: "no service on creature 55105" | i3 | the click came back NoAction (client cursor Point) at 1.6 yd while `.npc info` said npcFlags 3, alive: a stale client view of the unit the GM had seen while despawned | the GM-off kill above; a diagnostic Lua read (name, dead, friend, reach) right before the Legends click |
| ma-escort Legends GS1 | i1 | condition 53502 is QUESTTAKEN 7044 value2 1 = incomplete only (`Player::IsCurrentQuest`); the card added both parts before the read, so 7044 was complete and the option was hidden | the menu is read with 7044 taken and the parts not yet added; then the gossip closes, the parts come, a second click turns 7044 in |
| ma-escort Accept CE3 window, Tome CE5/CE6/CE9 | i1 | CE3's `a1+30` window held the Accept step 19.9 s; the escort unpaused at acc+5 (`cs:129-134`) and he said WP1/WP3 out of hearing; the follow until ran its 120 s; `rd` came late and the emote wait aborted | CE3 in a1..f1 (8952 is said in `QuestAccepted`, rows delay 0); the Tome until also ends on "Read this tome"; both waits count from `fl`; CE6/CE7 bounded by `te`, CE9 anchored on the 8950 line (+0..6 s, `cs:157-166`); Stone CE15 bounded by `g2` |
| ma-escort-timeout Back CT1 | i1 | CE7/CE9 `within=130` after fl2 held Unread to fl2+130; he went at emote+32 s (C++ right) and had respawned before the `gn` read | CE7 bounded by `gp`, CE9 anchored on 8950; new E `gone 13716` in rd2..gp (wire); Unread waits 40 s; CT6 in a2..e2 |
| ma-theradras TD2 | w1, i2 | Boulder 21832 is SpellRange 54 (5-30 yd) with a 2 s cast: on a melee One it cannot start on any world | One backs off past 28 yd (GM on, facing her) and pulls from there: at 2 s (`pt:92-103`) she is still on her way in; premise `range far=true`; windows unchanged |
| ma-gizlock GL2 | i2 | Bomb 9143 is SpellRange 54: the same | the same back-off (`plain_boss(..., ranged=True)`) |
| ma-vines VV2 | w1, i2 | the heal worked on both worlds (`go+ 178904`, 2-3 `seen 13696`), but the healed vine stands at the trap spot 939.8 -139.4, 6.1 yd from One: `.gobject near 5` could not list it | `.gobject near 10` (vines stand >= 45 yd apart); new E `go+ 178904` in hv..hv+4 |
| ma-vines VV3 | w1 rows, after the apply | the client lost 32907 2.0 s after the hit on both worlds (`go- 178905`: the trap's charge). `.gobject near` walks the grid with no spawned check (`AllGameObjectsInRange`), so it lists a GO despawned for its respawn and not one taken off the map. i2 listed none, w1 listed 32907 0.7 s after its `go-`: rule 1369603's REMOVE_OBJECT (AddObjectToRemoveList, the same as `inst:186-193`) did not take effect on w1 | D6 still open on rows: a package / world question, not a card one. New E `go- 178905` (both worlds) beside the F |
| ma-noxxion NX9 | i2 | old C++ state; green after i2's restore | none (dropped) |
| ma-larva LV1 | i3, w1 rows | the rows revive the same larva at +3.6 s (`hp+ 13533 <full>`, no gone/seen); the C++ drops the corpse at +2 s and makes him anew at the spewer at +3.6 s (`gone`, `seen`) | the clause takes `seen 13533 hp` or `hp+ 13533` (he is dead at the mark, so any hp+ is the revive). A form only, no D: he is back alive 3.6 s after the death on both, `larva=alive` at k+7 on both |
| ma-khans premise `21960 by player` | w2 | `amulet used` came back, and the wire had no 21960, no start and no `cast failed`: the client sent no cast. Unexplained | diagnostics: the use returns the target, its reaction, attackable, the cursor before and after; a UI_ERROR_MESSAGE watcher and a read 1.5 s after the use; premise `amulet used`; F `cast failed 21960` names a server refusal |

**Reruns:** ma-escort and ma-escort-timeout on i1 (C++) and a rows world (i3 or w1); ma-theradras on i2 and w1; ma-gizlock and ma-khans
on any world (w2 for khans' repeat); ma-vines on i2 and w1 (VV3 on w1 stays red until D6 takes effect there); ma-larva on w1.

### 9.3 Round r52 (the lab’s second and last lab round, 2026-11-02)

Runs w1/w2-20261102-030625 (w1 rows with ma-rows, not ma-rows-2; w2 C++), i1/i2-20261102-030650 (C++), i3-20261102-030648 (rows).
Green: ma-escort-timeout on i1 and i3, ma-larva on w1, ma-vines on i2. The reds were root-caused and the logs rejudged offline, no
third blind run. Fixed in `ma_cards.py` unless it says D.

| card / clause | world | cause | fix | offline rejudge of r52 |
|---|---|---|---|---|
| ma-escort Tome, F CE11 | i1 C++, i3 rows | `.gobject near` walks the grid with no spawned check (core GridNotifiers.h:1425), and the DB tome 1371690 (spawntime -60, `cr:203`) is in the grid on both worlds: listed before it is spawned and after it is used. The C++ deletes its summon (`pGo->Delete()`, `cs:216`; i1 guid 7003998 is gone from the g9 list), the rows tome despawns by its use (i3 `go~ 178965 state 1 -> 0`, then off for a respawn that spawntime -60 never brings). For a player both are gone: the client destroys 178965 2.0 s after the Opening hit (i1 `go-` 03:12:01.058, i3 03:11:17.132). CE8's grid read had the same flaw on rows (it listed the DB row, spawned or not) | CE8 = E `go+ 178965` in fl..tk; CE11 = E `go- 178965` in tk..te and F `go+ 178965` in tk..te; the two `.gobject near` reads and the `.gps` go (te = tk+12). The GM's own sight of the unspawned DB tome at the entry (`go+` at `in`, `go-` at the GM off before kc) lies before `fl` | **pass on both**: CE8 i1 `go+` 03:11:46.987 (summon 7003998), i3 03:11:03.077 (1371690), both in fl..tk; CE11 `go-` in tk..te on both, no `go+` after tk. The rest of the card was already green: ma-escort is green on i1 and i3 with no new run |
| ma-vines Heal, F VV3 | w1 rows | D6: the r52 w1 world has ma-rows (893159b3c) only. Its rule 1369603 runs REMOVE_OBJECT from the Scion's SPAWNED event before the Scion is in the world, so the search finds no vine and SKIP_MISSING keeps the miss silent (ma-rows-2 README). The log fits that state: `go- 178905` 03:08:12 (the trap's charge, the same on both worlds) and 32907 still in the grid at g3 03:08:13, as a despawned-for-respawn GO is; on i2 C++ (`inst:186-193`, AddObjectToRemoveList) nothing was listed | none: VV3 stays the removal check (a GO off the map is not in the grid; a despawned one is). ma-rows-2 removes the used vine by generic script 3490060 (REMOVE_OBJECT, TARGET_SELF, from the vial's use) | red as expected before ma-rows-2; VV2 green. **Needs a run after ma-rows-2 is applied on a rows world**: that is the package's proof, not a card retry |
| ma-theradras Zaetar | w1 rows, i2 C++ | not the back-off: after the death One was 26.4 / 22.6 yd from her and the walk reached 28.0 64.9 on both. Zaetar's Spirit wanders about her summon spot 28.07 61.88 (`pt:59`): wire `move 12238 walk to` 25.6 58.0 (w1 03:08:09) and 29.4 58.9 (i2 03:10:32), every 10-12 s, up to 4.6 yd off. `face` measured 7.3 / 6.1 yd, past the client's NPC service reach 5.56 yd (benilla cursor_mode.rs SERVICE_RANGE_SQ), so the click was refused (OutOfRange) and the run stopped | One walks onto her summon spot (28.07 61.88). A creature cannot be followed (benilla's follow start gate refuses one) and `.go creature` takes no summon. From the spot her wander keeps her within ~5 yd (r52: 4.6 yd on w1, 3.3 yd on i2 at the click's moment) | Fight **pass on both**: premise `range far=true` (w1 03:07:28, i2 03:09:52), TD2 `start 21832 by 12201 at player` 2 s after her attack start (w1 03:07:33, i2 03:09:58), TD5, TD1, TD4 green; Death (TD6, TD8) green. ZS1/ZS2 never played: **needs a run** (the first that reaches the Zaetar step; the click range is the only open point) |
| ma-gizlock Fight, premise `range far=true`, GL2 | i2 | `.go creature` keeps One's old heading (`HandleGoHelper` gets no orientation, Commands.cpp:9204) and puts him on the unit's spot: by-name 0.0 yd, `face` turned 0 deg at 0.0 yd, so the walk backwards went wherever One looked. It went west into the rock behind Gizlock (spawn 56538 faces 6.07 rad, east) and stopped at 1.9 yd (the melee hold's first look: 1.9 yd, 0 walks in); `range far=false` at 03:10:01, so Bomb 9143 could not be cast. Theradras was green because her pull spot put One 16.2 yd from her, with a bearing | `back_off(lead=)`: One first walks 8 yd out along Gizlock's facing (142.7 -315.4, GM on), so the face has a bearing and the walk backwards goes east into the room (the packs walk its floor: 2914 to 156.8 -340.8, 11789 to 168.6 -287.8 and 180.2 -305.1) | GL1, GL4, GL3 green; GL2 0x under a failed premise: **needs a run** (GL2 has never played at range) |
| ma-khans Maraudos, premise `21960 by player` | w2 | the r48 diagnostics answer it: `amulet used target=Spirit of Maraudos ... cursor=nil` and 1.5 s on `uierr=Out of range. casting=nil near=nil` (lua 03:07:31-32); by-name put the spirit 88.0 yd off (trt.log 02:07:29). The client refused the cast, so nothing went out (no 21960, no `cast failed`; r48 the same). Both spirits walk a 40-point patrol with no pause (base `creature` 54684 / 53970 movement type 2, walk speed 0.8; wire `move 12242 walk to` 819.0 -470.0, 830.8 -448.4) while the sweep takes ~15 s. Manifest Spirit 21960: range index 3 (20 yd), cast 5 s (index 6), interrupt flags 31, effect DUMMY on a unit (base `spell_template`); the server takes the range again at the end with 6.25 yd of give (Spell.cpp CheckRange) | `amulet_cast(spirit, guid, ...)`: the sweep, the shield and the bag check first, then a hop to his live spot (`.go creature 54684` / `53970`, GM on, wait 2; `.go creature` takes the live position, Commands.cpp:9201-9202), GM off, the pick, the use: about 5 s after the landing he is ~10 yd off, at the cast's end ~20 yd, inside 26 | Maraudos, Veng, Rooted never played: **needs a run** (the amulet has never been cast in either round; KH1-KH5 are unread) |

**A third run** (the two-round rule's exception, each with its reason): ma-theradras (i2 and w1) and ma-gizlock (any world) never reached
the clause in question, ZS1/ZS2 behind a stopped click and GL2 behind a failed premise; ma-khans (any world) never cast the amulet. Each
cause is a card movement, now read from the logs, not a guess. ma-escort needs none (rejudged green on i1 and i3). ma-vines on a rows world
waits for ma-rows-2's apply (the package's proof, D6).

### 9.4 ma-gizlock after r3

Runs r52 i2-20261102-030650 (C++, One from Gizlock's own spot) and r3 w2-20261102-033117 (C++, after the r52 lead walk). Both
red only on the premise `range far=true` (0x in 3 s after rg); in r3 GL1-GL4 were all green, GL2 included. Root-caused from
trt.log, wire.log and lua.log, no further blind run.

| question | evidence | answer |
|---|---|---|
| did the lead walk happen | w2 trt.log 02:32:08 `walk 8.0 yd -> walked 8.0 yd, reached X 142.8 Y -315.4`; by-name 8.1 yd, `face target -> turned -180 deg (8.0 yd)` 02:32:09 | yes: One stood 8 yd east of him, facing him |
| did the back-off move One | w2: the until ran its 30 ticks (02:32:10 to `stopped` 02:32:25), the next `face` 02:32:28 still 8.0 yd; wire.log has no move of One (it logs none) and the reads say none. i2: `face` 0.0 yd at 02:09:45, 1.9 yd at the pull; the 1.9 yd is Gizlock stepping off One's spot at the pull (`move 13601 walk to 136.8 -313.7` 03:10:03.402), not One | **no, never, on any world.** benilla's MoveBackwardStart/Stop (and every movement verb) sit behind the reference's hardware-event gate `0x494a50`: `in_binding(lua)` (benilla-ui script/input_verbs.rs, `install`'s held verbs) is true only inside a key binding's body, and a card's Lua is not one, so the call is silently refused. 9.3's "west into the rock at 1.9 yd" was a misread |
| does the read compute what the card thinks | lua.log `range far=false` (w2 03:32:25.583, i2 03:10:01.821); Gizlock was the target (by-name pick 02:32:08, `face` on him) | the read was right, the premise wrong: CheckInteractDistance 4 is 30 yd centre to centre (benilla-ui script/inspect.rs INTERACT_DIST_SQ {10, 11.11, 10, 30}^2), and "past 30 yd" is not what Bomb needs |
| what Bomb needs (C++ / base rows) | `creature_spells` 136011 (base tw_world_creature_spells.sql): 29419 castTarget 4 initial 5-5 repeat 7-8; 21833 castTarget 1 initial 7-8; 9143 castTarget 4 initial 2-3 repeat 7-8; 16100 castTarget 1 flags 8 (CF_MAIN_RANGED_SPELL) repeat 2-4. `spell_template` 9143 range 54, cast index 5 (2 s); 16100 range 54; 29419 range 3 (20 yd); 21833 range 1 | castTarget 4 = TARGET_T_HOSTILE_RANDOM (ScriptMgr.cpp:5799): `SelectAttackingTarget(RANDOM, .., pSpellInfo)` -> `MeetsSelectAttackingRequirement` -> `SpellEntry::IsTargetInRange` (SpellEntry.cpp:1189-1194: GetCombatDistance in [5, 30)). A lone One at melee is no target, and the timer stays at 0 (no target: Creature::TryToCast returns BAD_IMPLICIT_TARGETS, Creature.cpp:3823-3824, and DoSpellsListCasts resets the cooldown only on OK or TRY_AGAIN), so Bomb starts the first update One is 5-30 yd of combat distance. Shoot 16100 (CF_MAIN_RANGED_SPELL) on a target 5-30 yd off stops him and turns off his combat movement |
| does he chase One into melee first | w2 wire 03:32:27.187: `attack start`, `run to 141.1 -315.1`, `start 16100 at player`, `stop at 134.9 -313.7` in one packet burst; `start 9143 by 13601` 03:32:29.786 (a+2.6); the card's melee hold walked One in at 02:32:30.2-31.0 (a+3.0..3.8) | no: at 8 yd his Shoot holds him at his spot and Bomb comes at a+2.6. GM state plays no part (GM on during the walk, `.gm off` is the pull at p) |
| room geometry | the 8 yd walk reached its point to 0.1 yd; the packs walk the floor further east (2914 to 156.8 -340.8, 11789 to 168.6 -287.8) | not the blocker |

**Fix** (`ma_cards.py`: `stand_off`, `mid_premise`, `plain_boss(stand=, stand_hold=)`): One walks 13 yd out along his facing
6.07 rad to 147.6 -316.5 (the runner's `walk_to`, which moves him), picks and faces him, and reads the band at rg:
`range mid=` true when past CheckInteractDistance 2 (11.1 yd; with both combat reaches that leaves over 5 yd of combat distance)
and inside CheckInteractDistance 4 (30 yd), followed by the two raw reads. The pull is the same (`.gm off`, the GM hit as the said
fallback; a player would open with a ranged shot). One keeps his spot 3 s more after the attack-start wait (to about a+4, GL2's
window end) before the melee hold walks him in. Premise `range mid=true`; windows unchanged. `back_off` is left as it is for
ma-theradras (its toml is byte-equal): there the read came true because the Princess walked her own path away (r52 i2
`move 12201 walk to 27.9 83.2` 03:09:52.776, `range far=true` 03:09:52.873), so her until is a wait on her walk; it stays green
by her path, not by One. Its docstring says so.

**Offline rejudge of r3 w2:** GL2 `start 9143 by 13601` 03:32:29 in a+1..a+4 with One at 8.0 yd (trt.log `face` at the pull,
02:32:28): green on C++; GL1, GL3, GL4 green. Under the new card the r3 lua.log has no `range mid=` line, so the premise stays
unreadable for that run; r52 i2 (One at 1.9 yd, 0x Bomb) is the expected melee result, not a rows or C++ fault.

**One run is justified**, on any world (base rows only), best a rows world (i3, or w1), since GL2 at range is already seen on
w2 C++: it proves the 13 yd walk, the band read and the 3 s hold in one go. If `walk_to` stops short of 147.6 -316.5 the band read
says so (`range mid=false in11=1`) and the run is a card-movement red, not a GL2 one.

## Mechanic count

130 rows: M 119 (94 read by a card after the review, the world proofs CC8, CE23, NX13, LS6, TD7 among them; 25 with no card: CE17,
CE19, CT5, CT7, LV2, LV7, NX8, NX10, NX12, LS5, VY3, KH6, T1-T5, T7-T12, X3, X4; the review added CE2, GS4, VV4), E 2 (CE22, NX4), U 9 (CE18, CE21, CT8, LV3, LV5, TD3, ZS3,
L6, T6). The six old cards read 25 of the 130 (CC1, CC5, CC6, CC8; CE3-CE12, CE14-CE16, CE20, CE23; CT1-CT4; LV1, LV4), two of them
(a07's slot 0 = 1, its module load) in a form does not take. 15 cards (ma-celebras-cursed, ma-escort, ma-escort-timeout,
ma-larva, ma-vines, ma-noxxion, ma-landslide, ma-theradras, ma-reload, ma-vyletongue, ma-razorlash, ma-gizlock, ma-rotgrip, ma-rares,
ma-khans): 4 rewritten, 11 new; the 6 old cards removed, none kept. D1-D15: D3, D11 and D14 held by the clause form on both worlds; D5 and
D6 read (a red rows run is a rows defect); the rest known differences with no failing read.

### 9.5 After ma-rows-3 (the lab, i3-20261102-045331)

ma-escort rows i3 on fc60ab4c8: all green but CE15 (8955 0x in w5..g2). The chat log has it at 04:58:01.275, 0.7 s before the Stone step's first mark w5 (04:58:02.007): the Tome step's tail ran past WP6. A card defect, not ma-rows-3 (8955 and the creator use are 1371607, untouched; the creator opened). A window cannot cross into the Tome step (lint window-step), so CE15 now reads the chat memory at gd (`scepter line heard=true`, as CE14 does). CE14's quote now names the DB aura alone (D10 closed by MA2 + ma-rows-3). Reruns: rows i3 now; C++ with the MA2 build.
