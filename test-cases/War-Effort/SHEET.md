# War Effort (map 0 Ironforge, map 1 Orgrimmar, Silithus and the crystal zones): the audit sheet

Opus 5.5 (the coverage check of the event module). Same structure as `test-cases/Scourge-Invasion/SHEET.md` and
`test-cases/Elemental-Invasions/SHEET.md` (events with `game_event` rows), with the lessons of their REVIEW-cards.md, of
`test-cases/Mirage-Raceway/SHEET.md`, the world-boss sheets and the zone sheets `test-cases/Moonglade/SHEET.md` and
`test-cases/Silithus/SHEET.md`. the owner’s rule: an event is done like a dungeon, by its module and not by the flat cards;
measure the C++ first, then make the rows identical (rows that differ from the C++ are a rows defect unless the C++ is proven
wrong). This is an EVENT (board decision), not a world boss module. Row ids (C4, S12 ...) are cited in the quotes of the
cards to be generated; D-numbers are the parity differences of section 1.11.

It covers the whole module `modules/mod-event-war-effort` (1343 + 144 lines of C++, a 22-line loader): **eight registered
names** (`we:1296-1343`), every one of them used by a creature row, **no dead struct**:
- `npc_AQwar_collector` (`npc_AQwar_collectorAI` plus the gossip and quest-reward hooks) on the 30 resource collectors, 15 in
  Ironforge's Military Ward and 15 in Orgrimmar's Valley of Spirits: the turn-in adds to a saved stock counter, a 60 s tick
  shows the goods piles ("the stacks of goods") by how full the stock is, and at the goal the collector stops taking quests.
- `npc_resonating_Crystal` on the twelve Resonating Crystals 15769 (Silithus, Tanaris, the Barrens, Thousand Needles, Un'Goro,
  Feralas): with two or more players within 55 yd it pulls all of them and charms a random one with Whisperings of C'Thun.
- `npc_ironforge_infantry`, `npc_orgrimmar_infantry`, `npc_orgrimmar_rifleman`, `npc_priestess` (all on `npc_infantrymanAI`) on
  the troops at Cenarion Hold: they take a battle line when the Cenarion Hold attack starts and follow Saurfang to the gate in
  the final battle.
- `npc_aqwar_ch_attack` on the wave trigger 21010: a wave of eight Qiraji every 15 min against Cenarion Hold.
- `npc_aqwar_saurfang` on High Overlord Saurfang 987000: the warning, the final-battle speech, the march to the gate of
  Ahn'Qiraj, and his fight (seven timed spells).

`GOWarEffort`, `WarEffortGossip` and `MovementPath` are data structs (tables), not scripts; `npc_infantrymanAI` is the base of
four registered AIs, not dead code. **The parades and the troops in the cities:** the module has none; the cities show only the
collectors and their piles (event 22) and the reputation officers (event 52, world rows, out of scope).

**The module never starts or ends anything by itself.** The War Effort's clock is the core's hardcoded `WarEffortEvent`
(`he:1166-1539`, game_event 84): it keeps the stage in saved variable 30050 and, on every game-event pass, starts the stage's
`game_event`s and stops and disables every other one (`he:1395-1470`). Every War Effort `game_event` has `occurence` 1 and
`length` 2592000, so no window opens or closes by itself; 84, 83 and 86 are hardcoded and skipped by the plain loop. The module's
creatures exist only while their stage's events run. **`.event start` cannot drive this event** (a stage update stops and
disables a foreign War Effort event on the next pass, and `.event start` refuses a disabled one): every card moves the stage with
`.wareffort setstage N` (`cmd:19185`, applied at once) and puts it back in its Restore. The stage, the stock counters, the gong
time and the transition time are **world state shared by every player and saved over restarts**: every card that writes them
runs alone, on a world trt owns (i1 C++, i3 rows), and restores what it moved (section 5).

No struct keeps a `Creature*` or `Player*` across updates: Saurfang is looked up by entry each time a follower needs him
(`GetClosestCreatureWithEntry`, 400 yd), the crystal picks its target from its threat list per cast, the collector holds
nothing. **No dangling-pointer risk**; the rows copy the same lookups (target types, no stored pointer).

**The sources.** Read as files on `fork/1181dev` (95737e76c; the module's last commit bbfb06301); no database was opened.
- `we` = `modules/mod-event-war-effort/src/event_wareffort.cpp`: the collector `we:82-441` (constructor `we:89-112`, tick
  `we:113-148`, piles `we:149-247`, goal `we:248-330`, world states `we:336-365`, gossip `we:366-398`, reward `we:399-437`),
  the crystal `we:449-597`, the infantry base `we:601-824` (wave slot `we:704-773`, `SetRespawnNearSaurfang` `we:774-808`), the
  three troop AIs `we:825-867`, the priestess `we:869-929` (static index `we:873`, `we:883`), the wave trigger `we:931-998`,
  Saurfang `we:1000-1294` (texts and spells `we:1000-1024`, the gate path `we:1026-1047`, constructor `we:1068-1082`, Reset
  `we:1083-1096`, UpdateAI `we:1136-1264`), `AddSC` `we:1296-1343`.
- `wc` = `war_effort_collector.h`: the gossip text table `wc:20-53` (item, progress Alliance, progress Horde, complete Alliance,
  complete Horde; 0 falls back to text 2), the pile tables `wc:61-140` (five tiers per type and faction: bars 180780-180784 /
  180839-180843, skins 180692-180696 / 180813-180817 and the rest).
- `ldr` = `mod_event_war_effort_loader.cpp` (option `mod-event-war-effort.Enable`); `cnf` = `conf/mod-event-war-effort.conf.dist`
  (`Enable = 1`); `rdm` = the README (eight names, from the core's `src/scripts/events`).
- `he` = `src/game/HardcodedEvents.cpp` (`WarEffortEvent::Update` `he:1179-1306`: COLLECTION reads the 40 objectives, READY
  10 min, MOVE_1-5 one day each, GONG_WAIT / GONG_RUNG, BATTLE 4 h, CH_ATTACK 4 h, FINALBATTLE until 10 h after the gong time;
  `UpdateWarEffortCollection` `he:1307-1357`; `UpdateStageEvents` `he:1395-1470`; `GetNextUpdateDelay` `he:1485-1499`, 10 s in
  stages 7-8; `UpdateHiveColossusEvents` `he:1522`). `wes` = `src/scripts/events/war_effort_state.h/.cpp` (the stages 0-12, the
  saved variables 30024-30033 shared stock, 30050 stage, 30051 transition time, 30052 gong time, 30053 gong bang times, 30054
  auto-complete time, 30055 hive bits; a faction objective's counter is its item id; the 40 objectives and their goals;
  `BuildWarEffortWorldStates`, sent by `Player.cpp:9958` while event 84 runs).
- `cmd` = `Commands.cpp`: `.wareffort info` 19057, `setgongtime` 19172, `setstage` 19185 (all SEC_DEVELOPER, `Chat.cpp:182-184,
  903`), `.wareffortget` / `.wareffortset <item> <amount> [team]` (SEC_ADMINISTRATOR, `Chat.cpp:935-936`), `.quest remove` 4158
  (also clears "rewarded"). `GE` = `GameEventMgr.cpp` (`EnableEvent` writes `game_event.disabled` to the world DB).
- `ge` = `game_event` 22 (2020-08-03 to 2030-12-31), 52, 53, 54-58, 59, 60, 61, 62-65, 85 (start 0), 83 / 84 / 86 (hardcoded;
  83's end moved to 2031 by a dated world update), 164 "1.9 Patch: Quests" (2023-03-30 to 2030-03-30): all `occurence` 1.
  `gec` / `geg` / `geq` = `game_event_creature` / `_gameobject` / `_quest`: event 22 holds the 30 collectors, Field Marshal
  Snowfall 15701 and Warlord Gorchuk 15700, the four heralds 15702-15704 / 15707-15709, 15539 / 15458 and four guards (44
  creatures) and the 50 piles plus 9 other objects; 52 the eight reputation officers 15731-15739; 54-58 the Cenarion Hold troops
  (19-24 each; Saurfang 987000 guid 113001 in 54); 59 the wave trigger 21010 (guid 113132); 61 eight Qiraji 15743 / 15744 at the
  gate; 62-64 the colossi; 65 the twelve crystals 15769 with about fifteen Qiraji each (235 creatures, 20 objects); 83 the gate
  (4 objects); 85 the gong; 86 one creature and 30 quests; event 164 gates every collector quest.
- `ct` = `creature_template`: the collectors (faction 12 / 55 / 80 / 875 Alliance, 29 / 104 / 1074 Horde; `npc_flags` 3,
  `gossip_menu_id` 0, `ai_name` ''); 15769 level 35, faction 370, `unit_flags` 33554496; 15853 / 15861 / 15855 / 15634 / 987000
  faction 777, `unit_flags` 36864 (15634 `ai_name` EventAI with row 1562911 Mass Healing); 987000 level 62; 21010 faction 35;
  15743 `generic_spell_ai`, 15744 EventAI (fear). `cr` = `creature`: Sergeant Stonebrow 15383 guid 110004 (-4925.28 -1224.36
  501.64), Snowfall guid 110000 (-4988.58 -1222.35, waypoints), Gorchuk guid 111000 (1578.58 -4181.86 38.77), the tin collector
  15460 and the Horde thick-leather collector 15522 in Orgrimmar; crystals guids 112007-112018 (Silithus 112007 -6976.43 1634.07,
  112008 -7310.71 619.72); Saurfang guid 113001 (-6774.63 814.61 55.75, respawn 260-400 s); the trigger guid 113132 (-7067.77
  966.62 4.56, respawn 300 s). `go` = `gameobject`: the 50 piles, one spawn each within 50 yd of their collector,
  `spawntimesecs` -1209600 or -25.
- `qt` = `quest_template`: 60 collector quests 8492-8616, a pair per collector (the first, `PrevQuestId` 8795 Alliance / 8792
  Horde, rewards 10 Commendation Signets 21436 / 21438 and War Effort Supplies 21509; the repeatable "More" one, `SpecialFlags`
  1, `PrevQuestId` the first, rewards 1 + 1), 20 of the item (10 for leathers), RequiredRaces 589 / 434, `CompleteScript` 0;
  8795 "The Alliance Needs Your Help!" (herald to Snowfall) and 8792 (herald to Gorchuk), talk quests. Copper 8492 / 8493 at
  Stonebrow; tin 8542 / 8543 at 15460; thick leather 8590 / 8591 at 15522.
- `nt` = `npc_text`: all 59 text ids of `wc` (7823-7930) exist; text 2 does not (the C++ fallback). `stx` = `script_texts`
  -1780300 (the warning), -1780301..-1780310 (the speech; -1780310 a zone yell), -1780311 (the final-battle world text), -1780312
  (the victory text, core), -1000008 (the crystals, core). The client is benilla: every text, page and speaker below is
  **unverified** until a first run reads it.
- `st` = `spell_template`: Saurfang's Execute 7160, Mortal Strike 12294, Cleave 15284, Berserker Charge 22886, Thunderclap 23931,
  Saurfang's Rage 26339, Battle Shout 26043; the crystal's Whisperings of C'Thun 26259 (Barrens), 26258 (Thousand Needles), 26195
  (Desolace, no crystal there), 26197 (Feralas, Tanaris, Un'Goro), 26198 (default: Silithus), charm aura 6 plus aura 79 and 138.
  The two `Mount` numbers (9695, 10278) are display ids, not spells.
- `d6r` / `d6u` = `sql/d6/war_effort_as_rows.sql` (1827 lines) and `war_effort_restore.sql` on fork/1181dev: the rows of the
  earlier work (section 2.1). `b310` = trt `Claude outputs/b310-war-effort-rows-spec.md` (its inventory W/K/N/P/T/S and defaults).

## 1. Inventory

### 1.1 Units, objects, texts

| Who | Entry | Where | Module name |
|---|---|---|---|
| 30 collectors | 15383, 15431, 15432, 15434, 15437, 15445, 15446, 15448, 15450-15453, 15455-15457 (Alliance); 15459, 15460, 15469, 15477, 15508, 15512, 15515, 15522, 15525, 15528, 15529, 15532-15535 (Horde) | Ironforge / Orgrimmar, event 22 | `npc_AQwar_collector` |
| 50 piles | `wc:61-140` | within 50 yd of their collector, event 22 | (objects of the collector) |
| Resonating Crystal | 15769 | 12 spawns, event 65 | `npc_resonating_Crystal` |
| Ironforge Elite Infantryman | 15861 | Cenarion Hold, 54-58 | `npc_ironforge_infantry` |
| Orgrimmar Elite Infantryman | 15853 | Cenarion Hold, 54-58 | `npc_orgrimmar_infantry` |
| Tauren Rifleman | 15855 | Cenarion Hold, 56-58 | `npc_orgrimmar_rifleman` |
| Priestess of the Moon | 15634 | Cenarion Hold, 2 per event 54-58; also summoned by Moonglade | `npc_priestess` |
| AQ War Cenarion Hold Wave Trigger | 21010 | guid 113132, event 59 | `npc_aqwar_ch_attack` |
| High Overlord Saurfang | 987000 | guid 113001, event 54 | `npc_aqwar_saurfang` |
| Colossal Anubisath Warbringer / Imperial Qiraji Destroyer | 15743 / 15744 | the trigger's summons; 8 at the gate in event 61 | (summons, world rows AI) |

### 1.2 The way in (the stages)

| Stage (30050) | Name | Events running (`he:1395-1470`) | What the module shows |
|---|---|---|---|
| 0 | COLLECTION | 22, 52, 83 | collectors, piles by stock |
| 1 | READY | + 53 | the same; MOVE_1 after 10 min |
| 2-6 | MOVE_1-5 | + 54 ... 58, one more per stage | piles by the day (tier 5 on day 1 down to tier 1 on day 5); troops gather at Cenarion Hold |
| 7 / 8 | GONG_WAIT / GONG_RUNG | 52, 53, 54-58, 85 (+ 83 in 7) | no collectors (22 stopped); the gong (Silithus sheet) |
| 9 | BATTLE | + 65 | the crystals |
| 10 | CH_ATTACK | + 59 | the warning, the battle line, the waves |
| 11 | FINALBATTLE | 61 instead of 59 | the speech, the march, the gate fight |
| 12 | COMPLETE | 52, 53, 86 | nothing of the module |

### 1.3 Which world, "W"

| Id | Mechanic | Module | Rows | Measure | M/E/U | D | Card |
|---|---|---|---|---|---|---|---|
| W1 | The loader registers the eight names when `mod-event-war-effort.Enable` is 1 (default) | `ldr`, `cnf` | none | | E (the W2 read proves it) | | |
| W2 | A script found by name comes before `ai_name`: on a loaded world the collectors and troops run the C++; on a rows world `ai_name` | `we:1296-1343`, `CreatureAISelector` | `d6r` sets `ai_name` EventAI | `.npc aiinfo` on the subject: the C++ class on i1, EventAI on i3, recorded | M | D1-D5 | all |
| W3 | Eight registered names, three data structs, one base AI: no dead code | `we:1296-1343` | | | E | | |
| W4 | `module unload` at run time makes every creature a new AI: Saurfang's speech and march state is lost (S17) | `we:1068-1082` | | | U (not a card's subject) | | |

### 1.4 The collectors, "C" (`npc_AQwar_collector`)

| Id | Mechanic | Module | Rows (`d6r`) | Measure | M/E/U | D | Card |
|---|---|---|---|---|---|---|---|
| C1 | The team from the faction: 12 / 55 / 80 / 875 Alliance, every other Horde | `we:89-100` | per entry | | E (every Alliance collector has one of the four) | | |
| C2 | At creation the quest-giver flag goes if the goal is already reached | `we:105-109` | SPAWNED rule | | E (same function as C3) | | |
| C3 | Every 60 s: the piles (C4 / C5), then the flag goes if the goal is reached | `we:113-148` | TIMER_OOC 60 s, repeatable | Leather step: stock set to the goal, the quest frame gone within 65 s | M | | we-collector-org |
| C4 | While no day event (54-58) runs, the tier is the type's summed stock against its summed goal, own faction only, in fifths (tier 1 at one fifth, tier 5 at 100 %) | `we:149-230` | conditions 70 on up to three counters | Goal step: copper 14980 with iron and thorium at 0 gives tier 1 (180780 near, 180781 not) | M | | we-collector-if |
| C5 | While a day event runs, the tier is the latest day's: day 1 tier 5 ... day 5 tier 1 | `we:149-230` | conditions 12 on 54-58 | Day step: stage 2 gives all five bar piles, stage 6 only 180780 | M | | we-collector-if |
| C6 | A pile in tier is spawned (`SetRespawnTime` 14 days), out of tier despawned, the nearest within 50 yd | `we:231-247` | SET_GO_STATE / respawn steps | `.gobject near 50` lists, after `.gm off` and 2 s | M | | we-collector-if |
| C7 | The goal of the quest's item: a shared counter (30024-30033 by the player's team) or the faction counter (the item id) | `we:248-324` | condition 70 per item | | E (C9 reads both kinds) | | |
| C8 | Gossip: at the goal the complete text and a bow; else, while the flag stands, the world states, the quest menu and the progress text; else nothing | `we:366-398` | gossip_menu 31000-31029, gossip_scripts | the text, `emote 2 by <entry>` on the wire, `n=` quest lines | M | D20 | both collector cards |
| C9 | The turn-in adds the item count to the counter (saved), and at the goal removes the flag and cheers | `we:399-437` | quest_end_scripts SET_SERVER_VARIABLE ADD | `.wareffortget` before and after (+20, never +40); `emote 4 by <entry>` | M | D19 | both |
| C10 | Nothing gives the flag back: a stock lowered below the goal leaves the collector mute until it respawns | `we:325-330` | the same | | U (module defect 6; the Restore respawns) | D20 | |
| C11 | The gossip text table; the other team's 0 falls back to text 2 (no npc_text 2); Thick Leather's Horde complete text is 7846, the Alliance one | `wc:20-53` | the menus drop the text-2 rows | Leather step: the complete text of 15522 recorded | M (recorded) | D21 | we-collector-org |
| C12 | An item missing from the table logs an error and uses row 0 | `we:40-60` | | | E (every collector's item is in the table) | | |
| C13 | The world states sent with the gossip (the stock numbers in the text) | `we:336-365` | SEND_WORLD_STATE 111 | | U (the client fills `$...w`; no eyes clause) | | |
| C14 | The quest pair: the first rewards 10 signets + 1 supplies, the repeatable 1 + 1 | `qt` (world rows) | the same | the bag count of 21436 / 21438 and 21509 after each turn-in | M | | both |
| C15 | The start: 8795 / 8792 rewarded opens the pair (`PrevQuestId`) | `qt` | the same | the herald quest turned in at Snowfall / Gorchuk, then the first quest offered | M | | both |
| C16 | Event 164 gates every collector quest | `geq` | the same | | E (164 runs until 2030) | | |
| C17 | The collectors and piles exist only in stages 0-6 (event 22) | `he:1395-1470` | the same | | E (core) | | |
| C18 | The Horde branch: a faction item's counter is the item id (tin 3576) | `we:248-324`, `wes` | condition 70 on 3576 | `.wareffortget 3576 horde` +20 | M | | we-collector-org |
| C19 | Every pile change is written into the world DB (`SaveToDB`: `REPLACE INTO gameobject`) | `we:238`, `we:243` | not copied | | U (module defect 8; open check 6.4) | D12 | |

### 1.5 The crystal, "K" (`npc_resonating_Crystal`)

| Id | Mechanic | Module | Rows | Measure | M/E/U | D | Card |
|---|---|---|---|---|---|---|---|
| K1 | The spell by zone, chosen when the AI is made (Silithus 26198) | `we:473-515` | one rule per zone condition | `spell 26198 by 15769` | M (Silithus; the other zones E by reading) | | we-crystal |
| K2 | No combat movement | `we:484-490` | combat movement off | | E | | |
| K3 | `playerDetected` follows the last live non-GM player seen moving within 55 yd; it can stay true after everyone left sight | `we:516-523` | | | U (cost only, module defect 11) | | |
| K4 | Every 2 s, with two or more live non-GM players within 55 yd, it adds threat and combat to all of them | `we:527-570` | NEARBY_PLAYER min count 2 | One and the bot both in combat within 2.5 s (rows 3.9 s) of the bot's arrival | M | | we-crystal |
| K5 | With fewer than two it evades | `we:557-570` | the reverse condition | One alone within 55 yd: no combat for 6 s; after the bot leaves, out of combat within 2.5 s | M | | we-crystal |
| K6 | In combat with two near: Whisperings on a random attacker 1 s after the pull, again 20 s after each successful cast; a failed cast retries every update. The 26198 charm lasts 30 s and a caster holding a charm cannot cast another (Spell.cpp:6680), so the second cast lands when the first charm ends, about 30 s after it | `we:572-588` | TIMER 1 s / 20 s, target random | the cast at pull + 1 s and 20 s later (windows 5.1) | M | | we-crystal |
| K7 | It recasts at once if its charmed victim is polymorphed | `we:582` | not copied | | U (gap; needs a polymorph on a charmed player) | D16 | |
| K8 | GMs do not count | `we:518`, `we:531` | the condition counts no GM | | E (the card's `.gm off` before the reads) | | |
| K9 | The crystals and their Qiraji exist only in stages 9-11 (event 65) | `he:1395-1470` | the same | | E (core) | | |

### 1.6 The troops, "N" (`npc_infantrymanAI` and its three registered children)

| Id | Mechanic | Module | Rows | Measure | M/E/U | D | Card |
|---|---|---|---|---|---|---|---|
| N1 | A hostile in line of sight is attacked | `we:629-640` | EventAI aggro | `attack start by 15861` or `15853` against a wave summon | M | | we-ch-attack |
| N2 | When event 59 starts: home rotated 90 degrees about the origin (Ironforge clockwise about -6969.21 962.33, Orgrimmar and the riflemen counter-clockwise about -6975.30 940.14), the ready emote state at the slot | `we:677-773`, `we:810-816` | one rule per guid, MOVE_TO the slot | `.gps` on two infantrymen of each kind against the computed slot (2 yd) | M | | we-ch-attack |
| N3 | When event 61 starts: follow Saurfang (distance and angle from its home against his wave position) | `we:677-703`, `we:718-772` | follow by target type | an infantryman within 15 yd of Saurfang at two `hop_to` reads of the march | M | | we-final-battle |
| N4 | A dead follower's new home is the offset alone, not added to Saurfang's position (near the map origin) | `we:646-654`, `we:774-808` | not copied | | U (module defect 3) | D14 | |
| N5 | Evade: follow again if following, else go home | `we:657-676` | | | E | | |
| N6 | At home: the ready emote state (Ironforge READY1H, Orgrimmar READY2H, riflemen READYRIFLE) | `we:810-816`, `we:825-867` | SET_EMOTE_STATE | | E (wire has no emote state; recorded by `.npc info`) | | |
| N7 | A respawn ends the follow | `we:817-823` | | | E | | |
| N8 | The rifleman is the Orgrimmar infantry with another emote | `we:854-867` | | | E | | |
| N9 | Reset does nothing | `we:641-645` | | | E | | |

### 1.7 The priestess, "P" (`npc_priestess`)

| Id | Mechanic | Module | Rows | Measure | M/E/U | D | Card |
|---|---|---|---|---|---|---|---|
| P1 | Her slot is on the line -6952.21 955.01 to -6968.14 926.90 by a static index that grows with every priestess AI ever made | `we:869-917` | a fixed slot per guid | `.gps` on the two priestesses of event 54 against slots 1 and 2 (recorded: the index depends on the world's history) | M (recorded) | D13 | we-ch-attack |
| P2 | Aggro dismounts | `we:889-894` | | | U (needs a priestess in a fight while mounted) | | |
| P3 | Reset remounts (display 9695) while following | `we:895-902` | | | E | | |
| P4 | The follow mounts her (display 9695) | `we:918-925` | MOUNT_TO_ENTRY_OR_MODEL | `.npc info` mount display on one priestess during the march (recorded, unverified output) | M | | we-final-battle |
| P5 | Her EventAI Mass Healing row 1562911 runs only with the module off | `cae` 1562911 | `d6r` deletes it | | E (D6) | D6 | |
| P6 | The Moonglade summons of 15634 also get this AI on a loaded world | `we:926-929`, Moonglade rows 5501216.. | | | U (cross-module, module defect 13) | D17 | |

### 1.8 The wave trigger, "T" (`npc_aqwar_ch_attack`)

| Id | Mechanic | Module | Rows | Measure | M/E/U | D | Card |
|---|---|---|---|---|---|---|---|
| T1 | The first wave 60 s after the AI is made (the trigger spawns with event 59) | `we:942-953` | TIMER_OOC 60 s | 8 `seen 15743` / `seen 15744` 58-62 s (rows 63.9 s) after the stage mark | M | | we-ch-attack |
| T2 | A wave is eight summons, 5 in 6 a 15743, else a 15744, in a +-15 yd box round the trigger, corpse-timed 4 min | `we:966-986` | 8 TEMP_SUMMON, 12.5 / 15 yd disc | the eight within 22 yd of 113132 at their creation | M | D7 | we-ch-attack |
| T3 | Each summon's home is -6959.35 940.41 14.55 and it runs there | `we:941`, `we:980-986` | SET_HOME + MOVE_TO | a summon's `.gps` within 10 yd of the point 40 s after the wave, unless it fights | M | | we-ch-attack |
| T4 | The next wave 15 min later | `we:987-990` | the same timer | | E (the T1 code path; DECISIONS 5) | | |
| T5 | Only eleven waves (the count starts at 1 and stops at 12) | `we:952`, `we:962` | copied | | U (2.75 h; module defect 5) | | |
| T6 | The summons outlive the trigger (no link) | `we:980` | the same | the Restore counts them and kills each (eight `dies`) | M | | we-ch-attack |

### 1.9 Saurfang, "S" (`npc_aqwar_saurfang`)

| Id | Mechanic | Module | Rows | Measure | M/E/U | D | Card |
|---|---|---|---|---|---|---|---|
| S1 | Event 59: the warning -1780300 and home to his wave position -6985.67 956.06 (once) | `we:1140-1148`, `we:1278-1283` | SPAWNED / condition 12 on 59 | the say line within 3 s of the stage mark; `.gps` within 3 yd of the spot 30 s later | M | | we-ch-attack |
| S2 | Event 61: not attackable and immune to NPCs, mount 10278, the ten speech lines from 120 s, one every 10 s | `we:1150-1180` | TIMER_OOC 120 s, then 10 s | each line in its window (5.1) | M | D10 | we-final-battle |
| S3 | After the tenth line: the world text -1780311, flags off, run | `we:1178-1185` | TALK chat type 8 | the world text 210-212 s (rows 213.4 s) after the stage mark | M | | we-final-battle |
| S4 | The march: twelve points to -8079.99 1523.19, home set to each point | `we:1026-1047`, `we:1186-1194` | waypoints 1-12 | `hop_to` Saurfang every 45 s, `.gps` along the path | M | | we-final-battle |
| S5 | At the last point: not moving, unmounted, home at the end | `we:1117-1133` | the last point's script | `.gps` within 5 yd of the end | M | | we-final-battle |
| S6 | A fight pauses the march; the march stalls if the fight broke a leg (he goes home to the point he was walking to and never walks on) | `we:1098-1103`, `we:1117-1126`, `we:1285-1288` | the rows resume (R1) | the eight event-61 Qiraji sit at the gate: whether he still reaches S5 after their fight is recorded | M (recorded) | D18 | we-final-battle |
| S7 | A respawn while marching starts again from point 0 | `we:1265-1276` | | | U (needs Saurfang killed, 2.1 M health) | | |
| S8 | A hostile in line of sight is attacked | `we:1105-1115` | EventAI aggro | `attack start by 987000` | M | | we-ch-attack, we-final-battle |
| S9 | Execute 7160: checked every 2 s, cast while the victim is at or below 20 % | `we:1196-1205` | HP-target rule | recorded only (the victim's health is not on the wire) | M (recorded) | D9 | we-ch-attack |
| S10 | Mortal Strike 12294: 13 s, then 13 s | `we:1206-1214` | TIMER 13 / 13 | window 5.1 | M | | we-ch-attack |
| S11 | Cleave 15284: 9 s, then 7 s | `we:1215-1222` | TIMER 9 / 7 | window | M | | we-ch-attack |
| S12 | Berserker Charge 22886: 8 s, then 9 s, only with the victim 8 yd or more away; when the timer runs out with the victim closer, the timer underflows and Charge never comes again | `we:1228-1236` | TIMER 8 / 9 with a distance condition | no Charge expected; one recorded if seen | M (recorded) | D8 | we-ch-attack |
| S13 | Thunderclap 23931: 9 s, then 9 s | `we:1237-1244` | TIMER 9 / 9 | window | M | | we-ch-attack |
| S14 | Saurfang's Rage 26339: 8 s, then 8 s | `we:1245-1252` | TIMER 8 / 8 | window | M | | we-ch-attack |
| S15 | Battle Shout 26043: 30 s, then 30 s, on himself | `we:1253-1260` | TIMER 30 / 30 | window | M | | we-ch-attack |
| S16 | `m_movingToGate` is read by Reset before it is set (may mount him at spawn) | `we:1068-1086` | not copied | | U (undefined behaviour, module defect 2) | | |
| S17 | A new AI at stage 11 replays the speech | `we:1068-1082` | | | U (W4) | | |
| S18 | Straight into stage 11 he takes his wave position without the warning | `we:1156-1163` | the same | a forbid on -1780300 from the stage mark to the first speech line | M | | we-final-battle |

The timed spells use `DoCastSpellIfCan`: a failed cast (out of range, casting) still resets its timer, so a cast is skipped, never
late. All seven timers run only while he has a victim (`we:1196`). With the 2.1 M health and level 62 he is never in danger.

### 1.10 The stages and the core, "G" (both modes, not the module)

| Id | Mechanic | Core | Measure | M/E/U | Card |
|---|---|---|---|---|---|
| G1 | `.wareffort setstage N` writes 30050 and 30051 and runs the update at once | `cmd:19185` | `.wareffort info` "Stage:" before and after | M | every card |
| G2 | The stage starts its events and stops and disables the rest (writes `game_event.disabled`) | `he:1395-1470`, `GE` | `.event info` of the card's events after the stage and after the Restore | M | every card |
| G3 | `.event start` is refused for a disabled War Effort event, and a hand-started one is stopped on the next pass | `he:1395-1470`, `Cmd .event start` | | E (why the cards use setstage) | |
| G4 | READY 10 min, MOVE one day each, BATTLE and CH_ATTACK 4 h each | `he:1208-1270` | | U (days; core) | |
| G5 | No War Effort `game_event` window opens or closes by itself | `ge` | | E | |
| G6 | The world states while event 84 runs | `Player.cpp:9958`, `wes` | | U (client) | |
| G7 | The auto-complete (rate 0.0: off) | `he:1307-1314` | | E | |
| G8 | FINALBATTLE ends 10 h after the gong time; with an old or 0 gong time stage 11 turns COMPLETE on the first update | `he:1272-1282` | | E (the final-battle card sets the gong time first) | |
| G9 | COLLECTION turns READY when all 40 goals are reached | `he:1315-1356` | | E (no card fills 40 counters) | |

### 1.11 Parity differences (D)

What a rows world (module off, i3 / w1) shows against a C++ world (module loaded, i1 / i2 / w2). **Today no rows world has the
War Effort rows**: `d6r` is a hand-applied d6 file on fork/1181dev, not a dated update (section 2.1), so a 1181dev world built
from `sql/base` plus `sql/database_updates` runs the base `ai_name` (empty) on every unit but the priestess.

| D | What | C++ | Rows today | After R1 | Class |
|---|---|---|---|---|---|
| D1 | Collectors | count, piles, texts, cheer, flag | plain quest givers: nothing counted, no piles move, the default gossip | equal | rows wrong (R1) |
| D2 | Crystal | pull of two, Whisperings | no AI: never casts | equal | rows wrong (R1) |
| D3 | Troops | battle line, follow | stand at their spawn | equal | rows wrong (R1) |
| D4 | Wave trigger | eight every 15 min | nothing | equal (with D7) | rows wrong (R1) |
| D5 | Saurfang | warning, speech, march, seven spells | melee only, no text | equal (with D8-D10, D18) | rows wrong (R1) |
| D6 | Priestess heals | never | Mass Healing 1562911 | deleted | rows wrong (R1) |
| D7 | Wave spread | +-15 yd box | none | 12.5 / 15 yd disc | open (DECISIONS 6) |
| D8 | Charge | underflows, then never | none | no underflow | module wrong (defect 1) |
| D9 | Execute | a 2 s check | none | at once at 20 % | rows wrong (R1 adds the 2 s repeat) |
| D10 | The speech in a fight | runs on | none | TIMER_OOC pauses | rows wrong (R1 adds the in-combat twin) |
| D11 | The march start rule | on the AI's update | none | TIMER_OOC in phase 0 | equal (mechanism only) |
| D12 | Pile state in the world DB | written on every change | not written | not written | module wrong (defect 8) |
| D13 | Priestess slot | grows with every AI | none | fixed per guid | module wrong (defect 4) |
| D14 | A dead follower's home | near the map origin | none | not copied | module wrong (defect 3) |
| D15 | Saurfang mounted at spawn | undefined | none | never | module wrong (defect 2) |
| D16 | Recast on a polymorphed charm | yes | none | no | open (DECISIONS 9) |
| D17 | Moonglade's 15634 on a loaded world | the priestess AI; the Moonglade rows' EventAI 5501216.. never run | the Moonglade rows | the Moonglade rows | module wrong (defect 13) |
| D18 | The march after a fight | stalls | none | resumes | module wrong (defect 7) |
| D19 | The turn-in counted twice | no | no | no: the hook returns true, `quest_end_scripts` do not run | equal |
| D20 | The flag after a lowered stock | never back | none | never back | equal (defect 6 on both) |
| D21 | The other team's text 2 | text 2 (missing page) | none | the text-2 menu rows deleted | accepted (no player of the other team reaches a collector) |

### 1.12 Other Ahn'Qiraj content (not this module: out of scope)

| What | Where | Why out |
|---|---|---|
| The stage clock, the world states, `.wareffort` | core `he`, `wes`, `cmd` | core; the same on both modes; used by every card (G rows) |
| Anachronos and the Crystalline Tear, the Scarab Gong and the gate opening (stages 7-9), the hive colossi 62-64 | `mod-zone-silithus`, `test-cases/Silithus/SHEET.md` (si-tear, si-gong, si-colossus) | another module |
| The heralds, Snowfall, Gorchuk, 8795 / 8792 and their siblings 8793 / 8794 / 8796 / 8797 | world rows, event 22 | used by the collector cards' Setup (C15) |
| The reputation officers and the signet quests | world rows, event 52 (15731-15739) | no module code |
| The Qiraji camps at the crystals (15747-15759, 15806-15818, 15743 / 15744) | world rows, event 65 | no module code; the crystal card stands outside their pull |
| The eight gate Qiraji of event 61, the post-war 15693 and 30 quests of event 86 | world rows | no module code; met by Saurfang (S6) |
| The other Cenarion Hold troops (15854, 15857-15860, 15862, 15866-15870) | world rows, 54-58 | no script name |
| The Ruins and the Temple of Ahn'Qiraj | `test-cases/Ruins-of-AhnQiraj`, `Temple-of-AhnQiraj` | their own sheets |

### 1.13 Under the loaded module (what R1's rows do on a C++ world)

The rows sleep: the script name wins over `ai_name`, so no EventAI rule runs; the collector's `pGossipHello` returns true, so
gossip menu 31000-31029 is never sent; `pQuestRewardedNPC` returns true, so the rows' `quest_end_scripts` never run and a
turn-in is counted once (b298w's `forbid "Current [140]"` was green on this). The new conditions, scripts and menus are
loaded but unused. Two exceptions: the priestess's Mass Healing row is deleted on both (the C++ never ran it), and Moonglade's
15634 summons get the C++ priestess AI on a loaded world (D17).

## 2. Existing cards and earlier work (read)

| Card | Where | What | Verdict |
|---|---|---|---|
| b298w | flat `karty/test/b298w.toml` (i2, 226 lines) | Stonebrow's copper turn-in, Krok 1 module loaded, Krok 2 `module unload` in the card | **Rewrite** as we-collector-if, then delete: it loads and unloads the module in the card (parity now runs by world), Krok 1 was blocked by the missing 8795 premise, clauses 3 / 6 are eyes clauses, it writes the shared copper counter on i2 without `--trt-owns-world`, and it reads `Current [15000]` from a goal it set by hand. Keep it untouched until we-collector-if is green on both modes (DECISIONS 7). |
| a30p6lg, a30p6lgc | flat | a Naxxramas card; the hit is spell 15431, not the collector | not this module |
| mg-nightmare | `test-cases/Moonglade/Keeper-Remulos/` | seven `seen 15634` | overlap only (D17): on a world with this module loaded and Moonglade's off, its priestesses run the C++ AI; not touched |
| si-colossus, si-gong, si-tear | `test-cases/Silithus/` | set the War Effort stage and 30055 | overlap: "not with" every we- card (one stage per world) |

`Fireworks-Show/SHEET.md` and `Ironforge/SHEET.md` list b298w as another module's card and keep it; nothing else in
`test-cases/` touches the module's entries.

### 2.1 Earlier work (the parity task of October)

- **Reached fork/1181dev:** the core items C1-C5 (`SET_SERVER_VARIABLE` 54 with ADD / NOW and the no-save and next-tick flags,
  `CONDITION_SAVED_VARIABLE` 70, `SCRIPT_COMMAND_SEND_WORLD_STATE` 111, `CONDITION_NEARBY_PLAYER` with a minimum count,
  `CHAT_TYPE_WORLD_TEXT` 8), all in `src/game`; and `sql/d6/war_effort_as_rows.sql` / `war_effort_restore.sql` (commits
  4e51e9850, b9f224c68, 89ff8ddcb; the thirty goal rules made repeatable in c21252518).
- **Not reached:** the rows as a dated update. No row of `d6r` is in `sql/base` or `sql/database_updates` (15383's `ai_name` is
  still ''); the generator `scripts/tier2/war_effort.py` lives only on the trt branch `github-backup/b310-war-effort-rows`, not
  on trt main; no `d6-wip` package exists.
- **What the module still does in C++:** everything (sections 1.4-1.9); nothing was removed from it.
- **What `d6r` holds:** `ai_name` EventAI on the 30 collectors and 15634, 15769, 15853, 15855, 15861, 21010, 987000;
  `gossip_menu_id` 31000-31029; 390 conditions (310000-329030); 134 creature_ai_events and 134 creature_ai_scripts
  (1538331-3100868, Saurfang's 3100801..); 24 generic_scripts (3100100-3100600); 30 gossip_scripts (3100000-3100029); 30
  `quest_end_scripts` under the first quest of each pair, shared by both quests through `CompleteScript`; 30 gossip menus;
  the deletion of 1562911. Its header lists the deviations D7, D8 (as a fix), D9, D10, D11 and leaves out C19, N4, S16, K7.
  Every one of these ids is free on fork/1181dev today (checked against every INSERT of `sql/base` and
  `sql/database_updates/world`) and in the other `d6-wip` packages.
- **What R1 must still write:** section 6.

## 3. Gap classes (every E and U line)

| Class | Rows |
|---|---|
| E, the same code path is measured elsewhere | C2 (C3), C7 (C9), C12, T4 (T1), N5, N7, N8, N9, P3, K1 other zones |
| E, reading of rows or core that act on both modes | C16, C17, K9, G3, G5, G7, G8, G9, W1, W3 |
| E, reading of C++ the cards show indirectly | K2, K8, N6, P5 |
| U, a module defect recorded, not measured | C10, C19, K3, N4, S16, T5 |
| U, needs a second state a card cannot reach cheaply | K7 (polymorph), P2, S7 (Saurfang killed), G4 (days), W4, S17, P6 |
| U, client only | C13, G6 |

## 4. Party

| Card | Lead | Why |
|---|---|---|
| we-collector-if | One (Alliance) | Ironforge, Sergeant Stonebrow, the Alliance quests 8795 / 8492 / 8493 |
| we-collector-org | Orko (Horde) | Orgrimmar, the tin and thick-leather collectors, the Horde quests 8792 / 8542 / 8543 / 8590 |
| we-crystal | One, with the bot Pali | the crystal is hostile to both factions (neutral content: One); the bot is the second player |
| we-ch-attack | One | Cenarion Hold, faction 777 troops of both factions: neutral content |
| we-final-battle | One | the same |

One and Orko at level 60, `.god on` for the fight and crystal cards. **Second player:** only the crystal needs one; a
TortoiseBots bot is a player to `MoreThanOnePlayerNear` and only has to follow and stand, no gossip (a bot picks gossip only from
`gossip_menu` rows). Every other card is One or Orko alone.

## 5. Card plan (5 cards)

| Card | Folder | Lead | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|---|
| we-collector-if | `Ironforge` | One | i1 | i3 | Setup; Herald; Gossip; Turn-in; Repeat; Goal; Day; Restore | W2, C4, C5, C6, C8, C9, C14, C15, G1, G2 | about 9 min |
| we-collector-org | `Orgrimmar` | Orko | i1 | i3 | Setup; Herald; Turn-in; Repeat; Leather; Restore | W2, C3, C8, C9, C11, C14, C15, C18 | about 6 min |
| we-crystal | `Crystals` | One | i1 | i3 | Setup; Alone; Pair; Whisper; Leave; Restore | W2, K1, K4, K5, K6, G1, G2 | about 5 min |
| we-ch-attack | `Cenarion-Hold` | One | i1 | i3 | Setup; Warn; Line; Wave; Fight; Restore | W2, N1, N2, P1, T1, T2, T3, T6, S1, S8-S15, G1, G2 | about 7 min |
| we-final-battle | `Cenarion-Hold` | One | i1 | i3 | Setup; Mount; Speech; March; Gate; Restore | W2, N3, P4, S2-S6, S8, S18, G1, G2 | about 12 min |

**Any lab world, alone on it.** Every card writes world state shared by every player (the stage 30050, a stock counter, the gong time), so
each runs with `--trt-owns-world`, **alone on its world**: i1 (C++) and i3 (rows) are defaults, any C++ / rows lab world, Linux or Windows (w2 / w1 included), is allowed: the state is the War Effort stage and the
named counter ("not with" every other we- card, si-colossus, si-gong, si-tear and b298w). `.wareffort setstage` /
`setgongtime` / `.wareffortset` are world-wide commands like `.event start`, hence alone on the world (DECISIONS 4; the owner’s 2026-11-24 ruling: Linux and Windows worlds are equal).
Every card plays on both modes; no `-cpp` twin; every clause expects the C++ value.

Expected:
- Green on i1, except the clauses that read a module defect (C11's 7846, P1's slot, S6's stall, S12's Charge), recorded, not
  expect-failed.
- **Red on i3 today** from the first module clause: no rows exist (D1-D5). Each such clause carries a per-world `expect_fail` on
  i3 naming R1 (`we-rows`); P1 and S6 carry none (recorded on both). G1 / G2 / C14 / C15 are green on both (core and world rows).

**Prefix.** `we-` is free in `test-cases/` (MAP.tsv, INDEX.md, every folder), in the flat cards and in the generators. The
generator is `test-cases/War-Effort/we_cards.py`; the card folders sit under `test-cases/War-Effort/`.

**Within one world:** the five cards all move the stage: one at a time. **No cut into sub-cards:** each is one subject and at
most 12 min (the final battle's 210 s speech and 1395 yd march cannot be split: the march starts only after the speech).

### 5.1 Card spec

Build them with `we_cards.py`, copying the `.wareffort` premise and Restore of `test-cases/Silithus/si_cards.py`
(si-colossus: read the stage, judge only from COLLECTION, put back what was moved), the quest click / accept / turn-in and the
bag scan of the newest zone generator, the `gps_probe` of `test-cases/Blackrock-Spire/bs_cards.py` (`TargetUnit('player')`
first, then `.gps`), the `hop_to` of `test-cases/Elemental-Invasions/ei_cards.py`, and the fight windows of
`test-cases/Lord-Kazzak/` and `test-cases/Scourge-Invasion/sx_cards.py`.

Each card's `[card]`: `dungeon = "War-Effort"`, `family = "we"`, `suites = ["War-Effort"]`, `covers =
["modules/mod-event-war-effort/", "sql:world.game_event:22,52-65,83-86", "sql:world.creature_template:<the card's entries>",
"sql:world.quest_template:<the card's quests>"]`; `depends` = `core:modules/mod-event-war-effort/`, `rows:<stamp of we-rows>`
(once R1 has its dated update), `trt:crates/trt/`; a header naming the C++ run (i1), the rows run (i3), the world proof (W2), the
`expect_fail`s, the state it holds alone ("the War Effort stage and <counter>; not with ...") and the lead faction line, for
example `Lead faction: One (Alliance content: Ironforge's collector Sergeant Stonebrow, quests 8795 / 8492 / 8493)`. No task ids
in the generator or the card comments.

**The common Setup and Restore.** Setup: `.gm on`; premise `.wareffort info` prints "Stage: Collection" (else cannot_judge; the
Restore still runs) and the start values are recorded (stage, the card's counters with `.wareffortget`, the gong time);
`.go xyz` to the spot; `.gm off`, then **2 s before any `seen` / `gone` / `.gobject near` read** (a GM is sent unspawned objects;
they leave at the next visibility pass). Restore: `.wareffort setstage 0`, `.wareffortset` back to each recorded start value,
`.wareffort setgongtime <start>` where moved, `.quest remove` of the quests the card turned in (`cmd:4158` clears "rewarded", so
the next run starts the same), `.die` then `.respawn` on a collector whose flag was removed (C10); then reads `.wareffort info`
"Stage: Collection" and `.event info 59` / `61` / `65` not active. The events are started only by the stage and stopped by the
stage: nothing is left running. **What stays:** the transition time 30051 (setstage writes it; COLLECTION does not read it), the
`game_event.disabled` flags rewritten to their stage-0 values (open check 6.3), the pile rows in `gameobject` rewritten by
`SaveToDB` on the C++ world (C19, open check 6.4), corpses of the card's kills (gone within 4 min), and the signets and supplies
in the lead's bags.

Windows: the C++ timer, plus one rows tick (1.35 s) on the late side, plus 0.5 s on each side; every window closes on its step's
end mark. A fight clock: Saurfang's fights are NPC against NPC, so there is no PLAYER_REGEN_DISABLED; the clock is the wire line
`attack start by 987000` itself (checks anchored on that line, not a Lua stamp taken after a `wait_for`, which runs about 3.3 s
late), with a logged fallback a forbid makes red. No `wait_for` on a line the rows world may never produce today: the waits are
plain waits with a maximum, and the clauses carry the `expect_fail`.

**we-collector-if** (spot: 8 yd in front of Stonebrow, guid 110004, -4925.28 -1224.36 501.64):
1. **Setup.** The common one; `.wareffortget 2840`, `3575`, `12359` recorded; `.wareffortset 2840 100`, `3575 0`, `12359 0`
   (the bar type's other two counters, so the tier is known); `.quest remove 8795`, `8492`, `8493`; `.additem 2840 60`. World
   proof: `.npc aiinfo` on Stonebrow, recorded (W2).
2. **Herald.** `.quest add 8795` (the herald stands in another part of the city; the shortest legal way is the quest itself), walk
   to Snowfall (guid 110000, on waypoints: pick him, `.gps`, walk to him), turn in; `.quest status 8795` rewarded (C15).
3. **Gossip.** Click Stonebrow: the progress text 7824 "I need more copper bars!" (unverified) and the quest line 8492 (C8, C15).
4. **Turn-in.** Accept and turn in 8492: rewarded; the bag gains 10 x 21436 and 1 x 21509 (C14); `.wareffortget 2840`
   "Current [120]", forbid "Current [140]" (C9, D19).
5. **Repeat.** Accept and turn in 8493 from the same NPC: rewarded, 1 + 1 (C14); "Current [140]".
6. **Goal.** `.wareffortset 2840 14980`; wait 65 s (C3's tick); `.gobject near 50` after `.gm off` + 2 s lists 180780 and not
   180781 (C4: 14980 of 41000 is tier 1, C6); `.additem 2840 20`; turn in 8493 again: "Current [15000]", `emote 4 by 15383`
   within 3 s (C9); click: the complete text 7823 "We have all the copper bars that we need.", `emote 2 by 15383` (the bow), no
   quest line, no quest frame (C8).
7. **Day.** `.wareffort setstage 2` (event 54 starts: tier by day 1 = 5); wait 65 s; `.gobject near 50` lists all five
   180780-180784 (C5); `.wareffort setstage 6` (day 5: tier 1); wait 65 s; only 180780 (C5). `.event info 54` active, `.event
   info 22` active (G2).
8. **Restore.** The common one; wait 65 s more, then `.gobject near 50` shows the start's piles (the next tick put them back).

**we-collector-org** (Orko; spots: 8 yd in front of the tin collector 15460 and of the thick-leather collector 15522):
1. **Setup.** The common one; `.wareffortget 3576 horde` and `4304 horde` recorded; `.quest remove 8792`, `8542`, `8543`;
   `.additem 3576 40`.
2. **Herald.** `.quest add 8792`, walk to Gorchuk (guid 111000), turn in (C15).
3. **Turn-in.** Click 15460: the progress text 7870 (unverified), accept and turn in 8542: rewarded, 10 x 21438 + 1 x 21509
   (C14); `.wareffortget 3576 horde` start + 20, forbid start + 40 (C9, C18).
4. **Repeat.** 8543: start + 40 (C9).
5. **Leather.** `.wareffortset 4304 13333 horde` (the goal); click 15522 at once: the complete text 7846 recorded (C11: the
   Alliance id in the Horde column), `emote 2 by 15522`, no quest line (C8); wait 65 s; the quest-giver flag is gone (no `!`,
   `UnitIsQuestGiver`-style read recorded) (C3).
6. **Restore.** The common one; `.die` + `.respawn` on 15522 (C10), then click: the progress text 7912 and a quest line again.

**we-crystal** (One with the bot Pali following; crystal 112008 in Silithus, -7310.71 619.72; spot 40 yd from it on open
ground, outside the ~23 yd pull of its Qiraji camp, inside the crystal's 55 yd; open check 6.5 names the spot):
1. **Setup.** The common one; `.god on` for One and for the bot (selected); `.wareffort setstage 9` (BATTLE starts event 65);
   `.event info 65` active (G2); wait 5 s; `.go xyz` to the spot, the bot left 150 yd away; `.gm off` + 2 s; `seen 15769` (K9).
2. **Alone.** One alone at the spot for 6 s: forbid `attack start by 15769` and no combat flag (polled every 0.25 s) (K5).
3. **Pair.** Call the bot to follow (it arrives within 40 yd): both in combat within 2.5 s (rows 3.9 s) of its arrival, read as
   One's PLAYER_REGEN_DISABLED stamped in the watcher frame armed first, and the bot's combat from `.npc`-style `.pinfo` read
   (K4).
4. **Whisper.** `spell 26198 by 15769` within 0.5-2.85 s of the pull (1 s timer), on One or the bot; again 19.5-21.85 s after
   the first (K1, K6). If One is charmed, `.god on` keeps the bot alive; the charm ends with its duration.
5. **Leave.** Walk both 80 yd away (out of 55 yd): combat ends within 2.5 s (K5; rows 3.9 s).
6. **Restore.** The common one (stage 0 stops 65: the crystal and its camp leave), `.god off` for the bot.

**we-ch-attack** (spot: 25 yd east of the wave point -6959.35 940.41 on open ground, open check 6.5):
1. **Setup.** The common one; `.god on`; `.go xyz` to the spot.
2. **Warn.** `.wareffort setstage 10` (mark st): `.event info 59` active (G2); Saurfang's say -1780300 "Sandstorm coming from the
   south..." within 3 s of st (S1); after 30 s `hop_to` Saurfang: `.gps` within 3 yd of -6985.67 956.06 (S1).
3. **Line.** `.gps` on two Ironforge and two Orgrimmar infantrymen of event 54 and on its two priestesses: each within 2 yd of the
   slot computed from its spawn by `we:704-773` (N2) and of slots 1 / 2 on the priestess line (P1, recorded).
4. **Wave.** Eight `seen 15743` / `seen 15744` 58-62 s after st (rows 63.85 s) (T1), each within 22 yd of 113132 (T2); 40 s
   later two of them `.gps` within 10 yd of the wave point unless in a fight (T3).
5. **Fight.** Clock: the wire `attack start by 987000` (S8). Windows from it: Saurfang's Rage 26339 at 7.5-9.85 s and every 8 s;
   Cleave 15284 at 8.5-10.85 s, then 7 s; Thunderclap 23931 at 8.5-10.85 s, then 9 s; Mortal Strike 12294 at 12.5-14.85 s, then
   13 s; Battle Shout 26043 at 29.5-31.85 s; for each a forbid before its first window (S10, S11, S13, S14, S15). Charge 22886 and
   Execute 7160 are counted and recorded, not judged (S12, S9). `attack start by 15861` / `15853` on a summon (N1). The step lasts
   45 s from the clock.
6. **Restore.** The common one (stage 0 stops 54-59, 65, 85: the trigger and the troops leave); the summons stay (T6): each guid
   taken from its creation is selected and `.die`d, eight "dies" lines counted (more if a second wave came), `gone` within the
   corpse time.

**we-final-battle** (spot: 30 yd from Saurfang's wave position; the gate end -8079.99 1523.19 for the Gate step):
1. **Setup.** The common one; `.god on`; `.wareffort setgongtime <now>` (Lua `time()`; G8: with an old gong time stage 11 turns
   COMPLETE on its first update); premise `.wareffort info` shows the gong time.
2. **Mount.** `.wareffort setstage 11` (mark st): `.event info 61` active, 59 not (G2); forbid -1780300 from st to the first
   speech line (S18); Saurfang `.gps` within 3 yd of his wave position after 30 s; `.npc info` on him: mounted, recorded (S2).
3. **Speech.** The ten lines -1780301..-1780310 at st + 120 s, 130 s, ... 210 s, each in a window 119.5-121.85 s and so on (S2);
   the world text -1780311 at 209.5-213.35 s (S3), unverified text.
4. **March.** `hop_to` Saurfang every 45 s, `.gps` each time; an infantryman within 15 yd of him at two reads (N3); one priestess
   mounted (`.npc info`, P4, recorded); his path within 10 yd of the line through the twelve points (S4).
5. **Gate.** `attack start by 987000` on an event-61 Qiraji (S8); the fight's windows as in we-ch-attack, recorded; then whether he
   reaches the last point within 5 yd and stays there for 30 s (S5), or stalls at the point he was walking to (S6, recorded:
   module defect 7). The step ends 400 s after the world text at the latest.
6. **Restore.** The common one plus `.wareffort setgongtime <start>`; the eight gate Qiraji leave with event 61.

## 6. Rows package plan, R1 (`we-rows`)

**What it is:** turn `d6r` into a dated update package in trt `Claude outputs/d6-wip/we-rows/` (wip_updates per table, the
`update/<stamp>_world.sql`, an undo, a README, the GO review), generated by the October generator ported to trt main and run
against a clean 1181dev world (never against a world that already has `d6r`). It keeps `d6r`'s rows and adds:
- **the fixes of the decisions:** the Execute repeat check every 2 s (D9), the in-combat twin of the speech timers (D10), the
  march resuming after a fight if the module is fixed (D18, DECISIONS 3), the wave spread as the module ends up (D7);
- **one quest end script per quest under its own entry** (60 ids, the 60 quest entries 8492-8616; none has a `quest_end_scripts`
  row or a `CompleteScript` on fork/1181dev), `CompleteScript` = the quest's own entry (DECISIONS 2);
- the guards of the package gate (`scripts/package_gate.py` PASS), conditions that check the module's script names before each
  change, and the strict MySQL column ranges.

**Ids.** `d6r`'s ids are kept (DECISIONS 1): conditions 310000-329030, creature_ai_events / scripts 1538331-3100868,
generic_scripts 3100100-3100600, gossip_scripts 3100000-3100029, gossip_menu 31000-31029: all free on fork/1181dev (every
INSERT of `sql/base` and `sql/database_updates/world` read) and in every `d6-wip` package. **New rows take 5503101-5503199.**
That block is free: no hit in `sql/`, `modules/` or `src/` on fork/1181dev (the one textual hit is a 20-digit
`object_scaling` guid, not an id), in no other `test-cases/*/SHEET.md` on fork/tc/cards-new-way, in no `d6-wip` package (the
taken blocks run to 5503099); it is below 16777215.

**What the rows can say** (all on the line today): the counters by SET_SERVER_VARIABLE ADD, the goals and tiers by condition
70 on up to three counters and condition 12 on the day events, the world states by command 111, the crystal's pull by
NEARBY_PLAYER with a minimum count, the random target by the target type, the slots as one MOVE_TO per guid, the follow by a
target type, the waves as eight TEMP_SUMMONs on a timer, the speech and the world text by TALK 8, the march as waypoints.
**What they cannot:** K7 (a recast when the charmed victim is polymorphed: no condition reads the charm's auras) - the exact
core request if DECISIONS 9 takes the alternative: "CONDITION: the source's charmed unit has an aura with mechanic
MECHANIC_POLYMORPH". The `SaveToDB` world-DB write (C19) is not copied on purpose. Nothing else needs a core change.

**Rows defects:**
1. **The rows are not on the line** (high): `d6r` is a hand-applied d6 file; every rows world lacks them (D1-D6).
2. **Execute fires at once at 20 %** (low, D9): add the 2 s repeat.
3. **The speech pauses in a fight** (low, D10): add the in-combat twin.
4. **A shared quest end script per quest pair** (low): one under each quest's entry.
5. **The generator is only on a backup branch** (process): port it to trt main with the package.

## 7. Open checks (the lab, read-only)

1. `.wareffort info` on i1 and i3: the stage (must be Collection), the transition time, the gong time; `SELECT * FROM variables
   WHERE index BETWEEN 30024 AND 30055 OR index IN (3575, 12359, 3576)` (characters DB).
2. Whether `d6r` was ever applied by hand to i3 or w1: `SELECT entry, ai_name, gossip_menu_id FROM creature_template WHERE entry
   IN (15383, 15769, 987000)`; `SELECT COUNT(*) FROM conditions WHERE condition_entry BETWEEN 310000 AND 329030`.
3. `SELECT entry, disabled FROM game_event WHERE entry IN (22, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 83, 84,
   85, 86)` on i1 and i3 (the stage updates write it).
4. `SELECT guid, id, spawntimesecsmin, spawntimesecsmax FROM gameobject WHERE id BETWEEN 180600 AND 180850` on i1 against
   `sql/base` (C19's drift).
5. The spots: `creature` rows of event 65 within 60 yd of guid 112008 (`movement_type`, `wander_distance`), the floor 40 yd from
   it; the floor 25 yd east of -6959.35 940.41; `creature_template.speed_run` of 987000 (the march time); `spell_template` 26198
   `spellLevel` / `maxTargetLevel` (a charm on a level 60).
6. One's and Orko's `character_queststatus` for 8795, 8492, 8493, 8792, 8542, 8543 on i1 and i3.
7. Which modules are loaded on i1 and i3 (`mod-event-war-effort` on i1 only; `mod-zone-moonglade` state for D17).
8. `SELECT entry, CompleteScript FROM quest_template WHERE entry BETWEEN 8492 AND 8616` on i3.

**Lab questions for the first runs:** the exact output of `.wareffortget`, `.wareffort info` and `setstage`; the wire tags
of NPC-against-NPC spells and attacks (`spell <id> by 987000`, `attack start by 987000`); whether `.gobject near` lists a
despawned pile; whether the client shows the progress texts' numbers.

## 8. Coverage check (Opus)

### 8.1 Every M row to its card

| Card | M rows |
|---|---|
| we-collector-if | W2, C4, C5, C6, C8, C9, C14, C15, G1, G2 |
| we-collector-org | W2, C3, C8, C9, C11, C14, C15, C18 |
| we-crystal | W2, K1, K4, K5, K6, G1, G2 |
| we-ch-attack | W2, N1, N2, P1, T1, T2, T3, T6, S1, S8, S9, S10, S11, S12, S13, S14, S15, G1, G2 |
| we-final-battle | W2, N3, P4, S2, S3, S4, S5, S6, S8, S18, G1, G2 |

Every M row has a card; S8 is read twice (the CH fight and the gate fight).

### 8.2 Module defects and rows defects

Module defects (the module's C++; each fix in the module, then R1 copies the fixed behaviour):
1. **Charge underflow** (medium, S12, D8): `if (timer < diff && dist >= 8) ... else timer -= diff` subtracts past zero when the
   victim is close, so Charge never comes again. Fix: `if (timer <= diff) { if (dist >= 8) { cast; timer = 9000; } } else timer
   -= diff;`.
2. **Uninitialised `m_movingToGate`** (medium, undefined behaviour, S16): read by Reset from the constructor. Fix: set it false
   before `Reset()`.
3. **A dead follower's home near the map origin** (medium, N4, D14): `SetRespawnNearSaurfang` sets home to the offset alone.
   Fix: add Saurfang's x / y.
4. **The priestess index grows forever** (low, P1, D13): every priestess AI (Moonglade summons, respawns) moves the slots further
   down the line, past its end after ten. Fix: the slot from the guid's place among the ten spawns.
5. **Eleven waves, not twelve** (low, T5): the count starts at 1 and stops at 12. Fix: start at 0, or document eleven.
6. **The flag never comes back** (low, C10): a lowered stock leaves the collector mute until a respawn. Fix: re-add the flag on
   the tick when the goal is not reached.
7. **The march stalls after a fight** (medium, S6, D18): `MovementInform` sets `m_movePointReached` only for point motion, but
   after a fight he goes home by home motion, so he never walks on; the event-61 Qiraji at the gate trigger it every time. Fix:
   set `m_movePointReached = true` in `JustReachedHome` while marching.
8. **The pile state written into the world DB** (medium, C19, D12): `SaveToDB` on every tier change rewrites the world's
   `gameobject` rows at run time (a dev and lab world drifts from its SQL). Fix: drop both calls (the tick recomputes the piles
   within 60 s of a start).
9. **Thick Leather's Horde complete text is 7846** (low / doc, C11): the Alliance text in the Horde column. Fix: the Horde id,
   if one exists, else document.
10. **No page when the flag is gone and the goal is not reached** (low, C8): `GossipHello` returns true with nothing sent. Fix:
    return false (the default gossip).
11. **`playerDetected` can stay true** (low / doc, K3): the 2 s check runs on after everyone left; cost only.
12. **A new AI replays the speech** (low, S17, W4): the state lives in the AI. Fix: none needed for play; document.
13. **Moonglade's priestesses get the War Effort AI** (medium, P6, D17): `npc_priestess` is on the template, so every 15634
    anywhere runs it, and on a world with this module loaded and Moonglade's unloaded the Moonglade rows' EventAI never runs.
    Fix: `GetAI_npc_priestess` returns nullptr outside Silithus (to verify that the selector then falls back to `ai_name`), or
    a separate entry for the Cenarion Hold priestesses (world rows).

No dangling-pointer risk (no stored `Creature*` / `Player*`). Rows defects: 5 (section 6).

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes)

1. Every check can fall: the counters on a world without rows, the windows on a timer change, the slots on a rotation change.
2. GM-only: the stage, the counters, the gong time and the items are GM premises (no player can fill 40 goals); the quests, the
   clicks, the walks and the fights are played.
3. Every spot is reachable on foot (city floors, Silithus open ground); the march is followed by `hop_to` (an escort on
   waypoints).
4. The world is proven by `.npc aiinfo` (W2) in every card.
5. No boss is killed by shortcut; Saurfang is never fought by the player.
6. The fight windows anchor on the wire line, not on hand-counted seconds after a Lua stamp.
7. No scaled timer: the longest wait is the 210 s speech; T4 and T5 stay E / U (DECISIONS 5).
8. Not seen: the texts' world-state numbers (C13), emote states (N6), the mount displays (P4 by `.npc info`).
9. `forbid_err` on the console in every card; event 152 makes map-0 errors between 02:00 and 03:00: the Ironforge card does not
   run then.
10. `depends` on the module, the rows stamp and trt.
11. The Setups do only what the subject needs (no herald walk across the city, no camp kill at the crystal).
12. Leads by content: One for Ironforge and the neutral Silithus content, Orko for Orgrimmar.

## DECISIONS (for the reviewer; the default first)

1. R1's ids.
   - Default: keep `d6r`'s ids (free on fork/1181dev and in every package); new rows in 5503101-5503199.
   - Alternative: renumber everything into fresh blocks (390 conditions need four 100-blocks).
2. The quest end scripts.
   - Default: one per quest under its own entry (60).
   - Alternative: keep the shared script under the first quest of each pair (30).
3. The module defects before R1.
   - Default: fix 1, 2, 3, 7, 8 and 13 in the module first; R1 copies the fixed module; 4, 5, 6, 9, 10 recorded.
   - Alternative: record all; R1 copies today's module (the stall and the underflow included).
4. Where the cards run.
   - Default: i1 and i3 only, alone, `--trt-owns-world` (the stage and counter writes are world-wide).
   - Alternative: trt accepts `.wareffortset` / `.wareffort` on i2, w2 and w1; the collector cards then run on all five worlds,
     still alone.
5. The second and later waves (T4, T5).
   - Default: E by reading (T1's code path); T5 recorded.
   - Alternative: we-ch-attack waits 16 min for wave 2, or a tested-scaled lab overlay of the 15 min timer.
6. The wave spread (D7).
   - Default: the module takes the rows' 15 yd disc (a cosmetic spread, two lines), so both are equal.
   - Alternative: core request "TEMP_SUMMON_CREATURE: a square spread (x and y each random in +-r)".
7. b298w.
   - Default: keep it untouched until we-collector-if is green on both modes, then retire it (flat file removed on trt main).
   - Alternative: retire it now.
   - Taken 2026-11-22: retired, we-collector-if green on C++ (i1, i2) and rows (i3); the card and the flat copy removed.
8. Execute (D9).
   - Default: R1 adds the 2 s repeat check.
   - Alternative: accept the instant cast.
9. The polymorph recast (K7, D16).
   - Default: a recorded gap (a charmed, polymorphed player is rare).
   - Alternative: the core request named in section 6.

## Counts

80 mechanic rows: M 41, E 24, U 15. All 41 M are read by a card. The out-of-scope table 1.12 is not counted.

| Class | Rows |
|---|---|
| M (41) | W2, C3, C4, C5, C6, C8, C9, C11, C14, C15, C18, K1, K4, K5, K6, N1, N2, N3, P1, P4, T1, T2, T3, T6, S1, S2, S3, S4, S5, S6, S8, S9, S10, S11, S12, S13, S14, S15, S18, G1, G2 |
| E (24) | W1, W3, C1, C2, C7, C12, C16, C17, K2, K8, K9, N5, N6, N7, N8, N9, P3, P5, T4, G3, G5, G7, G8, G9 |
| U (15) | W4, C10, C13, C19, K3, K7, N4, P2, P6, T5, S7, S16, S17, G4, G6 |

D: 21:

| Class | Count | D |
|---|---|---|
| rows wrong | 8 | D1, D2, D3, D4, D5, D6, D9, D10 |
| module wrong | 7 | D8, D12, D13, D14, D15, D17, D18 |
| open | 2 | D7 (DECISIONS 6), D16 (DECISIONS 9) |
| equal | 3 | D11, D19, D20 |
| accepted | 1 | D21 |

Module defects: 13 items: medium 6 (items 1, 2, 3, 7, 8, 13), low 7 (items 4, 5, 6, 9, 10, 11, 12). No dangling-pointer risk.
Rows defects: 5 (1 high, 3 low, 1 process). Rows wip: **needed** (R1, one package `we-rows`: `d6r`'s ids kept, new rows
5503101-5503199, 60 quest end scripts under their own entries; no core request unless DECISIONS 6 or 9 take the alternative).

Old cards: b298w rewritten as we-collector-if and retired 2026-11-22; a30p6lg / a30p6lgc not this module; mg-nightmare and the Silithus
war-effort cards overlap only.

Open checks: 8 (7.1-7.8).

New cards: 5:

| Folder | Cards | Lead |
|---|---|---|
| `Ironforge` | we-collector-if | One |
| `Orgrimmar` | we-collector-org | Orko |
| `Crystals` | we-crystal | One (+ bot Pali) |
| `Cenarion-Hold` | we-ch-attack, we-final-battle | One |
