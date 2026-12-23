# The Barrens (map 1, zone 17): the audit sheet

Opus 5.5, 2026-11-15 (the coverage check of the zone module). Same structure as `test-cases/Westfall/SHEET.md`,
`test-cases/Loch-Modan/SHEET.md` and `test-cases/Thunder-Bluff/SHEET.md`; the escort model is Westfall's Daphne and Loch
Modan's Miran (an `npc_escortAI` started at a quest accept), with the escort lessons of Searing Gorge and Westfall. The
owner’s rule of 2026-11-02: a zone is done like a dungeon, by its module and not by the flat cards; measure the C++ first,
then make the rows identical (rows that differ from the C++ are a rows defect unless the C++ is proven wrong). Row ids (GI4,
CA7 ...) are cited in the quotes of the cards to be generated; D-numbers are the parity differences of section 1.15.

It covers the whole module `modules/mod-zone-the-barrens`: **16 registered names** (`tb:1566-1661`), all legacy named scripts,
and one dead event script:
- `npc_gilthares` (Gilthares Firebough 3465): an `npc_escortAI` started by the accept of 898 "Free From the Hold", 54 points
  from Northwatch Hold to Ratchet, six spoken points, 898 complete at the last (`tb:69-185`).
- `npc_wizzlecranks_shredder` (Wizzlecrank's Shredder 3439): an `npc_escortAI` started by the accept of 863 "The Escape",
  25 points, two Venture Co. Mercenaries at point 17, a talk-out and the Pilot at point 24, 863 complete (`tb:521-675`).
- `npc_twiggy_flathead` with the area trigger `at_twiggy_flathead` (Twiggy Flathead 6248, trigger 522): "The Affray" 1719,
  six Affray Challengers one by one every 25 s, then Big Will 6238 (`tb:278-519`).
- `npc_regthar_deathgate` (Regthar Deathgate 3389): "Counterattack!" 4021, a 20 min kolkar invasion of 12 slots plus 4, the
  Horde defenders, 20 kolkar deaths to bring Warlord Krom'zar 9456, his banner (`tb:676-1112`); with it three fight AIs:
  `npc_kolkar_invader` 9524 (`tb:1113-1201`), `npc_axe_thrower` 9458 (`tb:1202-1238`) and `npc_warlord_kromzar` 9456
  (`tb:1239-1276`). `event_the_conterattack` is commented out with its registration (`tb:1086-1100`, `tb:1603-1607`): **dead
  code, not registered**.
- `npc_taskmaster_fizzule` (Taskmaster Fizzule 7233): two flares and a salute make him friendly for 120 s (2458 "Deep
  Cover", the Rogue's quest) (`tb:187-276`).
- `npc_mission_possible_but_not_probable` (Grand Foreman Puzik 7288, Venture Co. Lookout 7307, Patroller 7308, Drone 7310):
  four rogue finishers / openers cast a credit spell (2478 "Mission: Possible But Not Probable") (`tb:1325-1391`).
- `npc_polly` (Polly 7168, "Polly Jr."): two says on the first aggro (`tb:38-66`).
- `npc_razormane_stalker` 3457: stealth at reset, Sinister Strike on a timer (`tb:1278-1323`).
- `npc_sarilus_foulborne` 3986: water elementals every 9 s, Frostbolt (`tb:1393-1455`).
- `event_the_principle_source` (event 5246, the Dreadmist Peak sampler): three Burning Blade Toxicologists (`tb:1457-1507`).
- `npc_jorn_skyseer` 3387: a gossip option that recasts Spirit of the Wind 16618 (`tb:1509-1539`).
- `go_bubbling_fissure` 3737: Air Bubbles 17775 on the nearest player within 5 yd (`tb:1541-1563`).

**Count:** 102 mechanic rows: M 66, E 15, U 21 (section 8.1). **Cards: 14** new (`br-` prefix, none exist): br-gilthares,
br-gilthares-lost, br-shredder, br-affray, br-counterattack, br-counterattack-talk, br-fizzule, br-mission, br-polly,
br-sarilus, br-principal, br-jorn, br-fissure and br-stalker. No old card covers the module (section 2). **Rows today**
(fork/1181dev **529f4e076**, the base world and every dated update): every module NPC has `ai_name` '' or its own unrelated
EventAI, no quest of the module has a `StartScript`, there is no `quest_start_scripts` / `quest_end_scripts` row, no
`creature_movement_template` for 3465 or 3439, no area trigger script for 522, no `event_scripts` 5246, no spawn of 9456,
9457, 9458, 9523 or 9524. Only Mission Possible has rows (update 20261020143700). On a rows world **898, 863, 1719 and 4021
can never be completed** (event quests or a kill of a never-summoned unit), **2458 can never be turned in** (Fizzule stays
hostile, faction 16) and so 2478 can never be taken from him. **A rows wip package is needed** (R1, section 8.2; free ids
**5500601-5500699**, the block for The Barrens; quest start scripts 898, 863 and 4021). **D: 26** (rows wrong 21, module
wrong 1, equal on both 4). **Module defects: 12 items** (medium 3, low 5, trivial 3, doc 1). **Rows defects: 4** (R1 high,
R2-R4 medium/low). **Lead faction (4.1):** Orko for the Horde and neutral content (the escorts, the Affray, Counterattack, the
Principal Source, Jorn, the fissure, the stalker), Rogo for the three Rogue quests (2458, 2478, 2381), One for Sarilus (his
quest 1017 is Alliance).

Research only: no run, no MySQL, no lab, no trt.exe. Live-only facts are open checks in section 6; lab questions in section 7.
Sources:

- **C++** = `modules/mod-zone-the-barrens/` on fork/1181dev **529f4e076** (the module's last commit **bfc12d0a1**,
  2026-11-10), read by `git show`. This worktree is tc/br-sheet off fork tc/cards-new-way 064575a37.
  - `tb:NN` = `src/the_barrens.cpp` (1663 lines); `ld:NN` = `src/mod_zone_the_barrens_loader.cpp` (22 lines); `conf` =
    `conf/mod-zone-the-barrens.conf.dist` (`mod-zone-the-barrens.Enable = 1`); `README.md` (taken from
    `src/scripts/world/the_barrens.cpp`; unloaded, "the core gives the creatures their `ai_name`").
  - `esc:NN` = `src/game/AI/ScriptedEscortAI.cpp` at 529f4e076 (changed 2026-11-15 by e80644c09 and 0dba43358; ResetEscort
    fixed by 04b0c6e94: it teleports to the respawn X, Y, Z, `esc:336-353`, so the X-as-Z note is stale on this line).
  - `obj:2206` = `src/game/Objects/Object.cpp` SummonCreature (x = y = z = 0 places the summon beside the summoner);
    `ts` = `src/game/Objects/TemporarySummon.cpp`; `misc:799-815` = `src/game/Handlers/MiscHandler.cpp` (area trigger order);
    `smgr:5310-5325` = `src/game/ScriptMgr.cpp` OnAreaTrigger; `cnd` = `src/game/Conditions.h` (AND -1, OR -2, QUESTTAKEN
    9, ITEM_WITH_BANK 23); `Commands.cpp:4276` (`.quest status`); `ScriptMgr.h:2517` (FACTION_ESCORT_H_NEUTRAL_ACTIVE 232).
- **Rows** = `sql/base/tw_world_*.sql` (dumped 2026-05-03) and `sql/database_updates/world/*.sql` (381 files) at 529f4e076:
  - `w0510` = 20260510092659 (creature_template re-insert); `w0507` = 20260507165648 (quest_template REPLACE); `rel` =
    20260507184157 (quest relations); `w0508` = 20260508192404 (GO script names); `w0505` = 20260505222630 (item_template);
    `mp` = 20261020143700 (Mission Possible spellhit rows); `w0516` = 20260516210743 (4021's previous quest 852).
  - `cre`, `go`, `swp`, `st`, `bt`, `es`, `aie`, `ais`, `cs`, `gm`, `gmo`, `gs`, `nt`, `cond`, `at`, `sst` = the base tables
    creature, gameobject, script_waypoint, script_texts, broadcast_text, event_scripts, creature_ai_events,
    creature_ai_scripts, creature_spells, gossip_menu, gossip_menu_option, gossip_scripts, npc_text, conditions,
    areatrigger_template / areatrigger_involvedrelation, spell_script_target.

## 1. Inventory

### 1.1 Units, objects, texts, quests (map 1)

| Unit / object | Entry | Spawn (guid, place) | Template (faction, flags, AI) | Source |
|---|---|---|---|---|
| Gilthares Firebough | 3465 | 15031 (-2101.0, -3656.2, 61.8), Northwatch Hold, respawn 413 s | level 17, faction 35, npc_flags 2, unit_flags 768, `ai_name` '' | `w0510`, `cre` |
| Captain Brightsun (898's ender) | 3339 | 13169 (-1024.6, -3688.9, 23.2), Ratchet | | `cre`, `rel` |
| Wizzlecrank's Shredder | 3439 | 14387 (1109.2, -3104.1, 82.4), respawn 413 s | faction 69, npc_flags 2, `ai_name` '' | `w0510`, `cre` |
| Pilot Wizzlecrank | 3451 | none (summoned at point 24) | faction 69, `EventAI` (345101 / 345102: says 1045 at 6 s and 1046 at 12 s, out of combat, once) | `aie`, `ais` |
| Venture Co. Mercenary | 3282 | 15 spawns; 2 summoned at point 17 | `EventAI` (328201 flee at 15 %) | `aie` |
| Sputtervalve (863's ender) | 3442 | 14388 (-902.0, -3759.4, 11.6), Ratchet | | `cre`, `rel` |
| Twiggy Flathead | 6248 | 14349 (-1686.1, -4323.0, 4.3), the Crossroads' south ring, respawn 275 s | faction 35, `ai_name` '' | `cre` |
| Klannoc Macleod (1719's giver/ender) | 6236 | 14137 (-1709.1, -4330.1, 4.3) | level 60, faction 35, npc_flags 3 | `cre`, `w0510` |
| Affray Challenger | 6240 | none (summoned) | level 26-27, faction 35 | `w0510` |
| Big Will | 6238 | none (summoned) | level 33, faction 35 | `w0510` |
| Affray Spectator | 6249 | 17 spawns around the ring | | `cre` |
| area trigger 522 | | (-1679.3, -4329.0, 2.6), radius 4; quest relation 1719 | | `at` |
| Regthar Deathgate | 3389 | 13979 (-307.1, -1972.0, 96.5), respawn 30 s | faction 125, npc_flags 3, gossip_menu 1882, `ai_name` '' | `w0510`, `cre` |
| Lanti'gah | 9990 | 13100 (-290.5, -1913.0, 91.8) | | `cre` |
| Kolkar Invader / Stormseer | 9524 / 9523 | none (summoned) | `EventAI` (952401, 952403 / 952301, 952302), spell list 95240 (9524) | `aie`, `cs` |
| Horde Defender / Axe Thrower | 9457 / 9458 | none (summoned) | 9458: faction 877, `ai_name` '' | `w0510` |
| Warlord Krom'zar | 9456 | none (summoned) | `EventAI` (945601 Strike, 945602 banner on death) | `aie`, `ais` |
| Krom'zar's Banner | GO 164690 | none (spell 13965, effect 76) | chest, lock 93, loot 11000 | `go` |
| Taskmaster Fizzule | 7233 | 13985 (1236.8, -2994.6, 91.8), respawn 600 s | level 30, 9090 hp, faction 16, npc_flags 2, `ai_name` '' | `w0510`, `cre` |
| Grand Foreman Puzik / Lookout / Patroller / Drone | 7288 / 7307 / 7308 / 7310 | 14412 (1235.2, -2925.3, 141.8); 3 / 2 / 2 at the Venture Co. tower | `EventAI` since `mp` | `mp`, `cre` |
| Polly | 7167 | none (event 2153, 5 s after the Jewel opens, 900 s, at -1456.6, -3959.5, 0.2) | faction 14 | `es` |
| Polly ("Polly Jr.") | 7168 | none (spell 9998) | level 18, faction 14, `ai_name` '' | `w0510` |
| The Jewel of the Southsea | GO 123462 | 13293 (-1457.7, -3958.5, 0.2), respawn 10 s | type 10, lock 23, quest 2381, event 2153 | `go` |
| Razormane Stalker | 3457 | 17 spawns around (-3900, -1700) | level 22-23, faction 109, auras 6408, spell 1758, spell list 34570, `ai_name` '' | `w0510`, `cs` |
| Sarilus Foulborne | 3986 | 15084 (319.0, -2263.8, 243.1), Dreadmist Peak | faction 118, `ai_name` '' | `w0510`, `cre` |
| Minor Water Guardian | 3950 | none (summoned through 6490) | faction 118 | `w0510` |
| Burning Blade Toxicologist | 12319 | none (summoned by event 5246) | faction 554, `EventAI` (1231901 Demon Skin on aggro, 1231904 Drain Life at 50 %) | `aie`, `ais` |
| Dreadmist Peak Pool | GO 19464 | 50385 (336.6, -2281.5, 239.4) | spell focus 1004, radius 13 | `go` |
| Jorn Skyseer | 3387 | 13949 (-2382.8, -1922.7, 95.9), Camp Taurajo, respawn 30 s | faction 83, npc_flags 3, gossip_menu 1242, `ai_name` '' | `w0510`, `cre` |
| Bubbling Fissure | GO 3737 | 14509 (-1275.5, -3012.4, 71.2), respawn 2 s | type 10, lock 73, quest 877, event 525, faction 35; script name from `w0508` | `go`, `w0508` |

Texts (`st`, every line spoken to the player when the C++ passes one):
- Gilthares, language 1 (Orcish): -1000370 "Stay close, $n. I'll need all the help I can get to break out of here. Let's go!"
  (emote 1); -1000371 "At last! Free from Northwatch Hold! I need a moment to catch my breath..." (5); -1000372 "Now I feel
  better. Let's get back to Ratchet. Come on, $n." (23); -1000373 "Looks like the Southsea Freebooters are heavily entrenched
  on the coast. This could get rough." (25); -1000374..377 the four aggro lines ("Help! $C attacking!" ...); -1000378 "Almost
  back to Ratchet! Let's keep up the pace..."; -1000379 "Ah, the sweet salt air of Ratchet."; -1000380 "Captain Brightsun,
  $N here has freed me! $N, I am certain the Captain will reward your bravery." (66).
- Shredder: -1000298 START "Alright, alright I think I can figure out how to operate this thing..."; -1000299 STARTUP1
  "Arrrgh! This isn't right!"; -1000300 STARTUP2 "Okay, I think I've got it, now. Follow me, $n!" (1); -1000301 MERCENARY
  (yell) "There's the stolen shredder! Stop it or Lugwizzle will have our hides!"; -1000302 PROGRESS_1 "Looks like we're out of
  woods, eh? Wonder what this does..."; -1000303 PROGRESS_2 "Come on, don't break down on me now!"; -1000304 PROGRESS_3 "That
  was a close one! Well, let's get going, it's still a ways to Ratchet!"; -1000305 END "Hmm... I don't think this blinking red
  light is a good thing..."
- Twiggy / Big Will: -1000123 "Ready when you are, $c." (Big Will, emote 15); -1000124 "The Affray has begun. $n, get ready to
  fight!"; -1000125 "You! Enter the fray!"; -1000126 "Challenger is down!"; -1000127 "The Affray is over."
- Counterattack: -1780211 "Beware, $N! Look to the west!"; -1780212 "A defender has fallen!"; -1780213 (text emote) "Kolkar
  Invader charges!"; -1780214 (yell, Orcish) "Half way there..."; -1780215 "Defend the bunkers!"; -1780216 "Our foes will
  fall!"; -1780217 "For the Horde!"; -1780218 (yell) "The Kolkar are the strongest!"; -1780219 (yell, Orcish) "The Kolkar
  invaders are retreating!"
- Polly Jr.: broadcast 66149 "Mmmmm-mmmmm... Enormous chemically altered cracker..." and 66150 "What the squawk? Squawk squawk,
  squawk? SQUAWK!" (`bt`).
- Gossip pages: Regthar 1882 -> npc_text 2533 (bt 4792 "We have our duties, $c. Duties to the Horde."); option 0 "Where is
  Warlord Krom'zar?" (bt 4793), condition 1097 (AND: 1095 = quest 4021 taken, 1096 = NOT item 11227 with bank), action menu
  1883 (npc_text 2534, bt 4794 "I think I hear him coming! Look to the west!"), action script `gs` 1882 (TALK bt 4926
  "Beware, $n! Look to the west!"). Jorn 1242 -> npc_text 1875 (bt 4350 "Although we call this land the Barrens ..."), no
  option row; the C++ page 90152 -> npc_text 90152 (bt 90152 "Oh, you're still wandering around? I'm sure Saern is awaiting
  for you!").

Quests (`w0507`, `rel`), each with its faction gate:

| Quest | Title | Gate | Giver -> ender | Objective | Note |
|---|---|---|---|---|---|
| 898 | Free From the Hold | Horde (434), min 13 | Gilthares 3465 -> Captain Brightsun 3339 | event (SpecialFlags 2) | escort |
| 863 | The Escape | any race, min 13, prev 858 | Shredder 3439 -> Sputtervalve 3442 | event (SpecialFlags 2) | escort |
| 1719 | The Affray | Warrior (class 1), any race, min 30, prev 1718, 600 s | Klannoc 6236 -> Klannoc | kill Big Will 6238 x1, trigger 522 (SpecialFlags 2) | event |
| 4021 | Counterattack! | Horde, min 11, group (3 suggested), prev 852 (`w0516`) | Regthar 3389 -> Regthar | item 11227 x1 | event |
| 2458 | Deep Cover | Rogue, Horde, min 20, prev 2460, source item 8051 Flare Gun | Shenthul 3401 (Orgrimmar) -> Fizzule 7233 | none (talk) | flares + salute |
| 2478 | Mission: Possible But Not Probable | Rogue, Horde | Fizzule 7233 -> Shenthul 3401 | 2x 7310, 2x 7307, 2x 7308 (credit), item 8074 | spellhit credit |
| 2381 | Plundering the Plunderers | Rogue, Horde, min 16, prev 2382 | Wrenix 7161 (Ratchet) -> Wrenix | item 7968 x1 | the Jewel, Polly |
| 6127 | The Principal Source | **Druid** (1024), Horde, min 14, prev 6126, source item 15842 | 11802 -> Tonga Runetotem 3448 | item 15843 x1 | the sampler event |
| 3580 | Plains To Run, Sky To See | **Tauren** (race 32), min 40, prev 3579 | 11748 -> Jorn 3387 | none | RewSpellCast 16618 |
| 877 | The Stagnant Oasis | Horde, min 10, prev 870, source item 5068 | | cast 5206 at GO 3737 x1 | fissure |
| 1017 | Mage Summoner | **Alliance** (589), zone Ashenvale | | Sarilus, item 5537 | |

### 1.2 The way in and the way

All places are open ground on map 1 and reachable on foot. Gilthares stands in a cell of Northwatch Hold (Alliance guards
around and on the way out: the escort's first fights). The shredder stands by the Venture Co. camp east of the Sludge Fen.
The Affray ring is at the Crossroads' south (Klannoc, Twiggy and the trigger within 30 yd of each other). Regthar is at the
Kolkar front of the northern Barrens; the kolkars come from the west (-300, -1850). Fizzule and the Venture Co. tower are
north of the Sludge Fen (Fizzule at the tower's foot, Puzik at its top, z 141.8). The Jewel is in the Southsea camp on the
coast south of Ratchet (pirates around). Sarilus and the pool share the top of Dreadmist Peak (about 25 yd apart). Jorn stands
in Camp Taurajo. The fissure lies in the Stagnant Oasis (the GO at z 71.2; open check 6.9 whether it is under water).

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the loader registers the scripts or not by `mod-zone-the-barrens.Enable` | `ld:8-20`: "[mod-zone-the-barrens] The Barrens's scripts registered from the module" / "... disabled by mod-zone-the-barrens.Enable -- no script registered" | n/a | none: a server log read, 230 (6.1) | U | n/a | none |
| W2 | which AI the subject runs | the module's class (`npc_giltharesAI` ..., the escort two print "EscortAI. Player %u [maxDist=%f]. State=0x%x", `esc:557`) | `AggressorAI` / `NullCreatureAI` / `CreatureEventAI` | `.npc aiinfo` with the subject selected, in every card's Setup, the reply waited for and recorded against the world | M | n/a (the proof) | all creature cards |
| W3 | the module unloaded at run time | a creature already spawned keeps its C++ AI until it is re-created | rows from the next spawn | none: no card toggles the module | E | = | none |

### 1.4 Gilthares' escort, "GI" (quest 898)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| GI1 | the accept: faction 232, IMMUNE_TO_NPC off, stand, says 370 to the player | `tb:171-185`, `ScriptMgr.h:2517` | none: the accept is silent (R1) | Accept: 370 (Orcish, benilla, unverified) in the monster-say record in acc..acc+3; `.npc info` at acc+1 "Faction: 232." | M | D1 | br-gilthares, br-gilthares-lost |
| GI2 | npc flags go to 0 at the start | `esc:517` | none: "npcFlags: 2." stays (R1) | Accept: the same `.npc info` "npcFlags: 0." | M | D1 | br-gilthares, br-gilthares-lost |
| GI3 | he walks the 54 points of `script_waypoint` 3465 (Start with run false) | `tb:181`, `swp` 3465 0-53 | none: no `creature_movement_template` 3465 (R1) | Run: `.gps` on him at acc+10 more than 5 yd from his spawn | M | D2 | br-gilthares |
| GI4 | point 16: says 371, waits 30 s out of combat | `tb:106-117`, `swp` 3465 16 (30000) | none (R1) | Run: 371 in the record, mark p16; no 372 before p16+29 | M | D2 | br-gilthares |
| GI5 | point 17: says 372 | `tb:118-120`, `swp` 17 (1500) | none (R1) | Run: 372 in p16+29..p16+60 | M | D2 | br-gilthares |
| GI6 | point 18: says 373 | `tb:121-123`, `swp` 18 (7500) | none (R1) | Run: 373 after 372, mark p18 | M | D2 | br-gilthares |
| GI7 | point 37: says 378 | `tb:124-126`, `swp` 37 (2000) | none (R1) | Coast: 378 in the record, mark p37 | M | D2 | br-gilthares |
| GI8 | point 47: says 379 | `tb:127-129` | none (R1) | Ratchet: 379, mark p47 | M | D2 | br-gilthares |
| GI9 | point 53: says 380 and 898 is complete for the group (`GroupEventHappens`) | `tb:130-134`, `swp` 53 (7500) at (-1028.2, -3688.7, 23.8) | **never** (R1) | End: 380, mark h; the quest log's 898 complete in h..h+5; `.quest status 898` "[COMPLETE] - Rewarded: No" at h+3 | M | D3 | br-gilthares |
| GI10 | the path's end: DisappearAndDie (no instant respawn) | `esc:270-283` | none (R1) | End: wire `gone 3465` in h+7..h+15 | M | D3 | br-gilthares |
| GI11 | back at his cell after his respawn time (413 s) | `esc:182-197`, `cre` 15031 | R1 the same (a respawn) | none: 7 min; the next card's Setup premise (alive at the cell) with a FALLBACK `.respawn` | U | = | none |
| GI12 | turn-in of 898 at Brightsun | core | the same | Turn-in: the reward dialog, 898 gone from the log; `.quest status 898` "Rewarded: Yes" | M | = | br-gilthares |
| GI13 | a respawn sets IMMUNE_TO_NPC (no NPC fights him before the accept) | `tb:100-104` | the template's unit_flags 768 already hold it | none: reading | E | = | none |
| GI14 | his fight: 1 in 4 a random line of 374-377, only against a non-player, only in area 391 (Merchant Coast) | `tb:137-168` | none (R1, `CreatureEventAI` aggro with a chance) | none judged: random; the lines heard on the coast are recorded | U | D4 | br-gilthares (recorded) |
| GI15 | the lost check: the player dead, beyond 100 yd or without 898 in the log, every 5 s out of combat: 898 failed, he vanishes (ResetEscort: teleport home, DisappearAndDie) | `esc:216-247`, `esc:312-331`, `esc:336-353`, `esc:168-180` | none (R1) | Lost: `.quest status 898` "[FAILED]" in away+6..away+20 (after a walk 110 yd off); back at the cell no `seen 3465` for 20 s | M | D5 | br-gilthares-lost |
| GI16 | the group test of the lost check (online members only, `IsCurrentQuest`) | `esc:225-240` | R1: the group condition | none: trt takes no second Horde character | U | D5 | none |
| GI17 | he joins the player's fight within 40 yd with line of sight | `esc:95-134` | none (R1) | none judged: recorded on the way out of the hold | U | D6 | br-gilthares (recorded) |
| GI18 | a fight pauses the path; after it he runs back to where it began (ReturnToCombatStartPosition) | `esc:199-214`, `esc:252`, `esc:564-598` | R1: START_MAP_EVENT datalong4 6 | none judged: the times of 371..380 widen by the fights; recorded | U | D2 | br-gilthares (recorded) |
| GI19 | his death fails 898 | `esc:168-180` | none (R1) | none: nothing is let kill him (god mode does not cover him; FALLBACK `.aoedamage`) | U | D5 | none |

### 1.5 The shredder's escort, "SH" (quest 863)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| SH1 | the accept: says 298, faction 637, runs (Start with run true), npc flags 0 | `tb:659-673`, `esc:517` | none (R1) | Accept: 298 in acc..acc+3; `.npc info` at acc+1 "Faction: 637." and "npcFlags: 0." | M | D7 | br-shredder |
| SH2 | point 0: says 299 | `tb:573-576` | none (R1) | Run: 299 in acc..acc+10 | M | D7 | br-shredder |
| SH3 | point 9: walks; start of point 9: says 300 | `tb:577-579`, `tb:597-600` | none (R1) | Run: 300 after 299, mark p9 | M | D7 | br-shredder |
| SH4 | point 17: two Venture Co. Mercenaries 3282 (120 s out of combat), the first yells 301, both attack the shredder | `tb:580-586`, `tb:609-616` | none (R1) | Ambush: at least 2 `seen 3282` and the yell 301 in p9..p9+120, mark amb | M | D7 | br-shredder |
| SH5 | the ambush is fought; the escort pauses | `esc:252` | none (R1) | Ambush: 2 "Venture Co. Mercenary dies." in amb..amb+60 (FALLBACK `.aoedamage 2000`, count recorded) | M | D7 | br-shredder |
| SH6 | start of point 18: says 302, runs again | `tb:601-605` | none (R1) | Ambush: 302 after the second death, mark p18 | M | D7 | br-shredder |
| SH7 | point 24: the talk-out every 5 s out of combat: 303, 304, 305 | `tb:618-636` | none (R1) | End: 303, 304, 305 in that order, about 5 s apart, mark e at 305 | M | D7 | br-shredder |
| SH8 | then 863 complete for the group, Pilot 3451 summoned beside it (180 s), the shredder lies down (stand state dead), its home moved | `tb:637-650`, `tb:609-613`, `obj:2206` | **never** (R1) | End: quest log 863 complete in e..e+25, mark h; `seen 3451` in e..e+25; `.quest status 863` "[COMPLETE] - Rewarded: No" | M | D8 | br-shredder |
| SH9 | the Pilot's own rows: says 1045 at 6 s and 1046 at 12 s | `aie` 345101 / 345102 | the same rows, but no Pilot is ever summoned today | End: the Pilot's two says in h+4..h+20 | M | D8 | br-shredder |
| SH10 | 40 s at point 24, then the escort ends: DisappearAndDie | `swp` 3439 24 (40000), `esc:270-283` | none (R1) | End: wire `gone 3439` in h..h+45 | M | D8 | br-shredder |
| SH11 | no pull of nearby hostiles by the passive escort (the override never calls the base) | `tb:618-655` vs `esc:355-373` | R1: none | none: reading | E | = | none |
| SH12 | the Pilot leaves after 180 s; the shredder back after 413 s | `tb:640`, `cre` 14387 | R1 the same | none: time | U | = | none |
| SH13 | the lost check (as GI15) | `esc:312-331` | none (R1) | none: measured once on Gilthares (the same base) | U | D5 | none |
| SH14 | the Mercenaries flee at 15 % | `aie` 328201 | the same rows | none: own rows on both modes | E | = | none |
| SH15 | turn-in of 863 at Sputtervalve | core | the same | Turn-in: 863 gone from the log, "Rewarded: Yes" | M | = | br-shredder |

### 1.6 The Affray, "AF" (quest 1719, trigger 522)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| AF1 | the trigger with 1719 incomplete, the player alive and Twiggy within 30 yd: Twiggy says 124, the event runs | `tb:504-519`, `tb:346-358` | none: no area trigger script, no rows (R1) | Start: 124 in t..t+3 after the walk into 522, mark t | M | D9 | br-affray |
| AF2 | six Affray Challengers summoned at the ring (600 s or dead), faction 35, the spawning flag, a roar | `tb:360-377` | none (R1) | Start: 6 `seen 6240` in t..t+5 | M | D9 | br-affray |
| AF3 | every 25 s Twiggy says 125 and the next challenger turns hostile (faction 16) | `tb:378-384`, `tb:425-434` | none (R1) | Fray: six 125 lines, each 24-27 s after the one before, the first in t+4..t+8 | M | D9 | br-affray |
| AF4 | a dead challenger: Twiggy says 126 within 2.5 s and the corpse is removed | `tb:391-408` | none (R1) | Fray: six "Affray Challenger dies." and six 126; `gone 6240` for each within 4 s | M | D9 | br-affray |
| AF5 | Big Will 6238 summoned (300 s or dead) and walks to the ring | `tb:435-444` | none (R1) | Will: `seen 6238` in last125+20..last125+45, mark w | M | D9 | br-affray |
| AF6 | 15 s later Will turns hostile (faction 7) and says 123 to the player | `tb:445-453` | none (R1) | Will: 123 in w+12..w+20 | M | D9 | br-affray |
| AF7 | Will dies: Twiggy says 127, the event resets; 1719 complete by the kill | `tb:454-464`, core kill credit | **never** (R1) | Will: "Big Will dies.", 127 in d..d+6; the quest log's 1719 complete; `.quest status 1719` "[COMPLETE]" | M | D9 | br-affray |
| AF8 | turn-in at Klannoc | core | the same | Turn-in: "Rewarded: Yes" | M | = | br-affray |
| AF9 | the trigger's quest credit: the C++ lets the core run only when the event starts; unscripted, every entry counts | `tb:513-518`, `misc:799-815` | the core always | none: the explored flag is not shown apart from the kill | E | = | none |
| AF10 | the challengers' roars and the spectators' cheers every 2 s | `tb:468-500` | none (R1) | none judged: emotes, recorded (wire or shots) | U | D10 | br-affray (recorded) |
| AF11 | the player gone or dead mid event: Reset, then a fresh wave summoned at once (item 1) | `tb:412-424` | R1 per DECISIONS 4 | none: a module defect, recorded only | U | D11 | none |
| AF12 | a challenger missing: Reset with the count carried (item 2) | `tb:427-431` | R1 per DECISIONS 4 | none | U | D11 | none |
| AF13 | 1719's 600 s limit | core | the same | none: reading | E | = | none |

### 1.7 Counterattack, "CA" (quest 4021)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| CA1 | the accept of 4021 starts the event; Regthar says 211 to the player | `tb:1101-1112`, `tb:859-873` | none (R1) | Accept: 211 ("Beware, $N! Look to the west!", benilla, unverified) in acc..acc+3 | M | D12 | br-counterattack |
| CA2 | 12 kolkar slots (Invaders 9524, Stormseers 9523, manual despawn) plus 4 off-position ones near (-208, -1926) | `tb:779-803` | none (R1) | Accept: at least 12 `seen 9524` / `seen 9523` in acc..acc+10 | M | D12 | br-counterattack |
| CA3 | five guards (4 Defenders 9457, 1 Axe Thrower 9458) walk to the line; 4 more off-position | `tb:804-832` | none (R1) | Accept: at least 5 `seen 9457` / `seen 9458` in acc..acc+10 | M | D12 | br-counterattack |
| CA4 | every 10 s a free Defender attacks a random Invader within 75 yd | `tb:1039-1047` | none (R1) | none judged: recorded (the "dies" lines include the defenders' kills) | U | D12 | br-counterattack (recorded) |
| CA5 | a Defender's death: Regthar says 212 | `tb:908-913` | none (R1) | none judged: depends on the fight; recorded | U | D12 | br-counterattack (recorded) |
| CA6 | the 10th kolkar death: Lanti'gah yells 214 | `tb:927-932` | none (R1) | Fight, the fixed module (item 4, open): the lead kills off-position kolkars first; at 214 + 2 s at least ten "Kolkar ... dies." lines since acc, his own off-position kills left out; red on C++ until item 4's fix | M | D12 | br-counterattack |
| CA7 | the 20th: phase-1 guards held, 8 phase-2 guards (one says 215), Krom'zar 9456 with 2 Invaders at (-288.3, -1852.8, 92.5) yells 218 | `tb:933-970`, `tb:833-858` | none (R1) | Fight: `seen 9456` and the yell 218 (mark kz); the fixed module (item 4, open): at 218 + 2 s at least twenty deaths, the lead's off-position kills left out; 215 in kz-3..kz+5 | M | D12 | br-counterattack |
| CA8 | Krom'zar's death: the banner 164690 (spell 13965 by his own rows on both modes), Lanti'gah yells 219, phase 4 (30 s) | `tb:971-980`, `tb:1239-1276`, `aie` 945602 | the banner by his rows only if he exists (he never does today) | Banner: "Warlord Krom'zar dies.", `seen` GO 164690 within 5 s, 219 in d..d+5 | M | D12 | br-counterattack |
| CA9 | the banner's loot: 11227; 4021 complete | core, `go` 164690 | **never** (R1) | Banner: loot by the dialog; the quest log 4021 complete; `.quest status 4021` "[COMPLETE]" | M | D12 | br-counterattack |
| CA10 | 30 s after Krom'zar: the end, every guard and kolkar unsummoned, the unspawned banners within 15 yd removed | `tb:874-906`, `tb:982-998` | none (R1) | End: no `seen 9524` / `9457` after d+40; `gone` lines recorded | M | D12 | br-counterattack |
| CA11 | the 20 min limit ends the event | `tb:868`, `tb:1051-1052` | none (R1) | none: 20 min | U | D12 | none |
| CA12 | a freed slot is re-summoned after 60 s (phases 1-2) | `tb:1005-1017` | none (R1) | none judged: recorded | U | D12 | br-counterattack (recorded) |
| CA13 | a gossip select while 4021 is incomplete starts the event (any option), says 211 and closes the menu | `tb:1067-1083` | the option's rows: TALK bt 4926 and menu 1883, **no event** | Talk: 211 / 4926 in sel..sel+3 (both), kolkars `seen` in sel..sel+10 (C++ only), the gossip frame closed at sel+2 (C++) | M | D13 | br-counterattack-talk |
| CA14 | the option shows only with 4021 taken and no banner piece | `cond` 1097 | the same | Talk: the option is listed (both) | M | = | br-counterattack-talk |
| CA15 | Kolkar Invader: Charge 6268 when the foe is beyond 12 yd (with the text emote 213), Strike 11976 every 4-9 s, Tetanus 8014 every 30 s | `tb:1113-1201` | own rows on rows worlds: Rushing Charge on aggro, Strike by list 95240 (5-8 s, then 6-10 s), Tetanus every 8-15 s | Fight: the emote 213 at least once (C++); counts of Strike / Tetanus recorded | M | D14 | br-counterattack |
| CA16 | Kolkar Stormseer: Lightning Cloud on aggro, flight at 15 % | `aie` 952301 / 952302 | the same rows (no C++) | none: own rows on both | E | = | none |
| CA17 | Axe Thrower: 1 in 2 says 216 or 217 on aggro, Throw 10277 every 1 s | `tb:1202-1238` | `AggressorAI`: melee only | Fight: at least one "Horde Axe Thrower's Throw" in the combat log (C++) | M | D15 | br-counterattack |
| CA18 | Krom'zar: Strike every 5-8 s, the banner on death | `tb:1239-1276` | `aie` 945601 / 945602: the same | none judged: equal by reading; recorded | E | = | none |
| CA19 | Krom'zar's formation and his two Invaders (10 min), not undone by the end | `tb:950-968` | none (R1) | End, the fixed module (item 6, open): at d+56 no Kolkar Invader alive or dead (a TargetByName read); red on C++ until item 6's fix | M | D12 | br-counterattack |
| CA20 | `event_the_conterattack` | `tb:1086-1100`, `tb:1603-1607` (commented) | n/a | none: dead code, not registered | E | = | none |

### 1.8 Fizzule, "FZ" (quest 2458)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| FZ1 | a salute with fewer than 2 flares changes nothing | `tb:258-275` | none: nothing reacts | Flares: a salute first, `.npc info` "Faction: 16." stays | M | = | br-fizzule |
| FZ2 | Flare 10113 or Fizzule's Folly 10137 counts; 2 make him ready | `tb:232-241`, `sst` (10113 / 10137 -> 7233) | none (R1) | Flares: two Flare Gun uses on him, "Flare" in the combat log twice | M | D16 | br-fizzule |
| FZ3 | the salute with 2 flares: auras removed, threat cleared, combat stop, faction 35, he salutes | `tb:258-275`, `tb:219-229` | none: "Faction: 16." stays (R1) | Salute: `.npc info` "Faction: 35." at s+1; a salute emote from him in the record | M | D16 | br-fizzule |
| FZ4 | 2458 turned in at him; 2478 accepted from him | core | **never** (he is hostile) | Turn-in: "Rewarded: Yes" for 2458; 2478 in the log | M | D16 | br-fizzule |
| FZ5 | 120 s after the second flare: evade, Reset, faction 16 back | `tb:243-252`, `tb:211-217` | none (R1) | Back: `.npc info` "Faction: 16." in f2+118..f2+130 | M | D16 | br-fizzule |
| FZ6 | the friend state is the creature's, not the player's (another player's salute also works) | `tb:198-217` | R1 the same | none: one Rogue only | U | = | none |

### 1.9 Mission: Possible, "MP" (quest 2478)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| MP1 | Garrote or Ambush on a Drone 7310: it casts 10265 on itself | `tb:1325-1391` | `mp`: 9026020-9026032 (each rank) -> script 9026020 | Drones: the objective "Venture Co. Drone" counter up by 1 per hit | M | = | br-mission |
| MP2 | Rupture on a Patroller 7308: 10266 | `tb:1325-1391` | `mp`: 9026040-9026048 | Patrollers: the counter up | M | = | br-mission |
| MP3 | Eviscerate on a Lookout 7307: 10267 | `tb:1325-1391` | `mp`: 9026060-9026071 | Lookouts: the counter up | M | = | br-mission |
| MP4 | Ambush on Puzik 7288: 10268 | `tb:1325-1391` | `mp`: 9026080-9026086 | Puzik: the credit read (objective or item 8074, open check 6.7) | M | = | br-mission |
| MP5 | any other spell gives nothing | `tb:1325-1391` | the same (one event per listed rank) | none: reading | E | = | none |

### 1.10 Polly, "PO" (quest 2381)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| PO1 | the Jewel opened with 2381: event 2153 summons Polly 7167 after 5 s, 900 s | core, `es` 2153, `go` 123462 | the same | Jewel: `seen 7167` in o+4..o+10 | M | = | br-polly |
| PO2 | E.C.A.C. 7970 on Polly: 9976 makes her cast 9998 (Polly Jr. 7168) and vanish | core `SpellEffects.cpp:739-748`, `sst` 9976 -> 7167 | the same | Cracker: `seen 7168` and `gone 7167` in c..c+4 | M | = | br-polly |
| PO3 | Polly Jr.'s first aggro: says 66149 and 66150 | `tb:38-66` | none (R1) | Aggro: both says in a..a+3 | M | D17 | br-polly |
| PO4 | the says only once per reset | `tb:47-50` | R1 the same | none: one aggro | E | = | none |

### 1.11 Dreadmist Peak, "DR" (Sarilus, The Principal Source)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| DR1 | Sarilus summons through 6490 every 9 s (the first in 1.5-9 s), and buffs each summon with 6488 and 6498 | `tb:1415-1438` | `AggressorAI`: none (R1) | Fight: at least 2 `seen 3950` in a..a+20 | M | D18 | br-sarilus |
| DR2 | Frostbolt 20806 every 3.5-4.5 s | `tb:1440-1446` | none (R1) | Fight: at least 3 "Sarilus Foulborne's Frostbolt" in a..a+20 | M | D18 | br-sarilus |
| DR3 | the sampler 15842 at the pool (spell 19565, focus 1004) sends event 5246: three Toxicologists 12319 at the pool, 120 s or dead, attacking the player | `tb:1481-1507`, `go` 19464 | none: no `event_scripts` 5246 (R1) | Sample: 3 `seen 12319` in u..u+4; three "Burning Blade Toxicologist dies." (FALLBACK `.aoedamage 2000`, count recorded) | M | D19 | br-principal |
| DR4 | 15843 created by the same spell | core | the same | Sample: 15843 in the bags | M | = | br-principal |
| DR5 | the Toxicologists' own rows (Demon Skin, Drain Life) | `aie` 1231901 / 1231904 | the same | none: own rows | E | = | none |
| DR6 | the summons leave after 120 s alive | `tb:1499-1500` | R1 the same | none: they die in the card | U | = | none |

### 1.12 Jorn Skyseer, "JO"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| JO1 | 3580 rewarded and no 16618 on the player: the option "Jorn, I need another Blessing of the Wind!" | `tb:1512-1527` | none: menu 1242 has no option (R1) | Talk: the option listed (GetGossipOptions) | M | D20 | br-jorn |
| JO2 | the page shown: the C++ sends 90152, then at once the default page (1875) with the same option (item 7) | `tb:1521`, `tb:1525` | 1875 | Talk, the fixed module (item 7, open): the 90152 text shown; red on C++ until item 7's fix (benilla's text unverified) | M | D20 | br-jorn |
| JO3 | the option: the player casts 16618 on himself, the menu is sent again | `tb:1529-1539` | none (R1) | Bless: UnitBuff 'Spirit of the Wind' on the player in b..b+3 | M | D20 | br-jorn |
| JO4 | with 16618 on the player no option | `tb:1517` | the same (no option) | Again: no option on a second talk | M | = | br-jorn |
| JO5 | the quest menu (PrepareQuestMenu) as the core's | `tb:1514` | the same | none: reading | E | = | none |

### 1.13 The Bubbling Fissure, "FI"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| FI1 | the nearest player within 5 yd without 17775 gets Air Bubbles 17775 | `tb:1541-1563` | none (R1, DECISIONS 6) | Near: UnitBuff 'Air Bubbles' on the player in n..n+3 after a walk to 3 yd | M | D21 | br-fissure |
| FI2 | only the nearest player per tick | `tb:1541-1563` | R1 per DECISIONS 6 | none: one player | U | D21 | none |
| FI3 | the quest use of 877 (plant seeds 5206, event 525 respawns the five plants) | core, `es` 525 | the same | none: no module part | E | = | none |

### 1.14 Razormane Stalker, "RS"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| RS1 | Stealth 1784 at every reset | `tb:1293-1298` | the template aura 6408 only | none judged: a stealthed unit is not readable by the client; recorded by a shot | U | D22 | br-stalker (shot) |
| RS2 | Sinister Strike 15667: first at 8 s, then 15 / 12 / 15 s | `tb:1295`, `tb:1306-1314` | `AggressorAI` and spell list 34570 (spell 1758, first at 6 s, then every 1 s by the list's tick, 1.25-1.35 s) | Hold: the count of "Razormane Stalker's Sinister Strike" in a 40 s hold: 3 or 4 on C++ | M | D22 | br-stalker |
| RS3 | the template aura 6408 | `w0510` | the same | none: both modes | E | = | none |

### 1.15 Parity differences (D)

| D | What differs | C++ | Rows | Kind | Seen by |
|---|---|---|---|---|---|
| D1 | the accept of 898 | 370, faction 232, npc flags 0, the escort | nothing | **rows wrong** (R1) | GI1, GI2 |
| D2 | Gilthares' path and points | the walk, six says, the waits | he stands | **rows wrong** (R1) | GI3-GI8 |
| D3 | the end of 898 | 380, 898 complete, he vanishes | nothing: **898 never completes** | **rows wrong** (R1) | GI9, GI10 |
| D4 | his aggro lines | 1 in 4, area 391, non-players | nothing | **rows wrong** (R1) | GI14 (recorded) |
| D5 | the escort's fail | the lost check, his death | nothing | **rows wrong** (R1) | GI15 |
| D6 | the escort's assist | 40 yd, line of sight | nothing | **rows wrong** (R1) | none (GI17 U) |
| D7 | the accept and path of 863 | 298, faction 637, the run, 299, 300, the ambush, 302 | nothing | **rows wrong** (R1) | SH1-SH6 |
| D8 | the end of 863 | 303-305, 863 complete, the Pilot | nothing: **863 never completes** | **rows wrong** (R1) | SH7-SH10 |
| D9 | the Affray | the wave, Big Will, 1719 complete | nothing: **1719 never completes** | **rows wrong** (R1) | AF1-AF7 |
| D10 | the ambient roars and cheers | every 2 s | nothing | **rows wrong** (R1, DECISIONS 5) | AF10 (recorded) |
| D11 | the Affray's reset faults | items 1-3 | R1 per DECISIONS 4 | **module wrong** | none (recorded) |
| D12 | Counterattack | the whole event | nothing: **4021 never completes** | **rows wrong** (R1) | CA1-CA10 |
| D13 | Regthar's option | starts the event, 211, closes | 4926, page 1883, no event | **rows wrong** (R1) | CA13 |
| D14 | the Kolkar Invader's fight | charge beyond 12 yd + emote, Strike 4-9 s, Tetanus 30 s | Rushing Charge on aggro, list Strike, Tetanus 8-15 s | **rows wrong** (R2) | CA15 |
| D15 | the Axe Thrower | aggro lines, Throw every 1 s | melee | **rows wrong** (R1) | CA17 |
| D16 | Fizzule | flares, salute, faction 35 for 120 s | hostile: **2458 never turned in, 2478 never given** | **rows wrong** (R1) | FZ2-FZ5 |
| D17 | Polly Jr.'s says | 66149, 66150 | nothing | **rows wrong** (R1) | PO3 |
| D18 | Sarilus | the elementals, Frostbolt | melee | **rows wrong** (R1) | DR1, DR2 |
| D19 | the sampler's ambush | three Toxicologists | nothing | **rows wrong** (R1) | DR3 |
| D20 | Jorn's blessing | the option, 16618 | nothing | **rows wrong** (R1) | JO1-JO3 |
| D21 | the fissure | Air Bubbles within 5 yd | nothing | **rows wrong** (R1, DECISIONS 6) | FI1 |
| D22 | the stalker | stealth at reset, Sinister Strike 15667 every 12-15 s | aura 6408, spell 1758 every list tick | **rows wrong** (R3) | RS2 |
| D23 | Mission Possible | the four spellhit credits | `mp`: one event per rank | **equal on both** (to be measured) | MP1-MP4 |
| D24 | the rows on a C++ world | the module's AI and hooks | R1's rows inert or ended at once (1.16) | **equal on both** by design | 1.16 |
| D25 | the module unloaded at run time | W3 | W3 | **equal on both** by design | W3 |
| D26 | the units' own rows (Stormseer, Toxicologist, Mercenary, Pilot, Krom'zar) | the same rows | the same rows | **equal on both** | CA16, DR5, SH14, SH9 |

### 1.16 Under the loaded module (what the rows do on a C++ world)

| Rows (today and R1) | Acts on a C++ world? | Why |
|---|---|---|
| `creature_template.ai_name` of 3465, 3439, 6248, 3389, 9458, 3457, 3986, 3387, 7168, 7233 ('' today, 'EventAI' after R1) | no | the script's `GetAI` comes first (CreatureAISelector); `.npc aiinfo` prints the class |
| the own EventAI of 9524, 9456, 7288 / 7307 / 7308 / 7310 (today) | no | the same: the C++ AI replaces them; on a rows world they act |
| R1's `quest_start_scripts` 898, 863, 4021 and the `StartScript`s | **yes, unless gated** | the accept runs the C++ hook and then the `StartScript` (as Westfall); each script's first step ends it on the shared "the C++ runs" condition 230121 (SCRIPT_LOADED on the giver), as the Loch Modan and Westfall packages |
| R1's `areatrigger_generic_script` 522 | **yes, when the C++ starts the event** | the C++ returns false at the start, and the core then runs the trigger's rows (`misc:799-805`); R1 gates on Twiggy's script (the same SCRIPT_LOADED test on Twiggy) |
| R1's `gossip_scripts` 1882 (changed) and the option of 1242 | no | Regthar's `GossipSelect` and Jorn's `GossipHello` / `GossipSelect` return true; the menu rows are never used on C++ |
| R1's `event_scripts` 5246 | no (open check 6.5) | the C++ `ProcessEventId` returns true and the core skips the event's rows |
| R1's `creature_movement_template` 3465 / 3439 | no | read only by R1's gated start scripts |
| the core's `event_scripts` 2153 and 525, the spell 9976 | yes, the same on both | not module parts |

Verdict: nothing doubles once R1 carries the gates.

## 2. Existing cards (read)

Grep of the flat cards (`Claude outputs/karty/test/*.toml`) and `test-cases/**` for the module's entries, names and quests:
- **b50** (`test-cases/_general/_world/b50`, flat `b50.toml`): Baxxil 91297 in the Barrens surrenders at 30 %. Baxxil is not
  in this module (custom rows 9129701 / 9129702). **Keep**, no overlap.
- **tb-saern** (`test-cases/Thunder-Bluff/Saern-Priderunner`): Saern's 3581 hook in `mod-zone-thunder-bluff`; it names Jorn
  as 3581's giver and adds 3581 by GM. Jorn's own blessing (16618) belongs here (JO rows). **Keep**, overlap noted: the TB
  SHEET's SA8 (`SPIRIT_OF_THE_WIND` named and unused in the TB module) is a different file; nothing to touch.
- Razorfen Kraul and Wailing Caverns cards name the Barrens or Kolkar only as places or other entries. **Keep**, no overlap.
- No card names 3465, 3439, 6248, 3389, 7233, 7168, 3457, 3986, 3387, 3737, 898, 863, 1719, 4021, 2458, 2478, 2381, 6127 or
  3580. **Nothing to rewrite or delete.**

## 3. Gap classes (every E and U line)

- **Time (U):** GI11, SH12 (respawns of 7 min), CA11 (20 min), DR6 (120 s alive): only the first is a later card's premise.
- **A second Horde player (U):** GI16, FZ6, FI2: trt takes no second Horde character.
- **Random or crowd effects (U, recorded):** GI14, GI17, GI18, CA4, CA5, CA12, CA19, AF10: recorded in the cards, not judged.
- **Module defects (U):** AF11, AF12: items 1-2; a player meets them only by dying or leaving mid event, which br-affray does not play; open fixes, not expect-failed.
- **Not client-readable (U):** RS1 (stealth), W1 (server log, 230).
- **Nothing to judge (U):** GI19 (the escort is never let die), SH13 (the same base as GI15).
- **Equal by reading (E):** W3, GI13, SH11, SH14, AF9, AF13, CA16, CA18, CA20, MP5, PO4, DR5, JO5, FI3, RS3.

## 4. Party

### 4.1 Character and faction

| Card | Lead | Why |
|---|---|---|
| br-gilthares, br-gilthares-lost | **Orko**, the level 60 Orc Warrior (Horde, alone) | 898 is Horde only (434); Gilthares speaks Orcish |
| br-shredder | **Orko** | 863 has no race gate; the Barrens are Horde, Ratchet neutral |
| br-affray | **Orko** | 1719 is Warrior only, any race: Orko is a Warrior |
| br-counterattack, br-counterattack-talk | **Orko** | 4021 is Horde; a group quest for 3, played alone (a level 60 and the defenders suffice); a second Horde character is refused by trt |
| br-fizzule, br-mission, br-polly | **Rogo**, the level 60 Orc Rogue (Horde, alone) | 2458, 2478 and 2381 are Rogue and Horde only; 2478's credits need rogue abilities |
| br-sarilus | **One**, the level 60 Human Paladin (Alliance, alone) | Sarilus's only quest is 1017 "Mage Summoner", Alliance (589); he is hostile to both |
| br-principal | **Orko** | 6127 is a Horde Druid quest; no Druid lead exists, so the sampler is added by GM (FALLBACK `.additem 15842`, item class -1, race -1, `w0505`); the event needs no quest |
| br-jorn | **Orko** | Jorn is a Horde NPC; 3580 is Tauren only: set by `[setup] quests_rewarded = [3580]` |
| br-fissure, br-stalker | **Orko** | 877 is Horde; the stalkers are Razormane of the Horde's Barrens |

No card needs two players.

## 5. Card plan (14 cards)

| Card | Folder | Lead | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|---|
| br-gilthares | `Free-From-the-Hold` | Orko | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Run; Coast; Ratchet; End; Turn-in | W2, GI1-GI10, GI12 | about 12 min |
| br-gilthares-lost | `Free-From-the-Hold` | Orko | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Away; Back; Clean | W2, GI1, GI2, GI15 | about 3 min |
| br-shredder | `The-Escape` | Orko | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Run; Ambush; End; Turn-in | W2, SH1-SH10, SH15 | about 6 min |
| br-affray | `The-Affray` | Orko | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Start; Fray; Will; Turn-in | W2, AF1-AF8 | about 5 min |
| br-counterattack | `Counterattack` | Orko | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Fight; Banner; End; Turn-in | W2, CA1-CA3, CA6-CA10, CA15, CA17, CA19 | about 18 min |
| br-counterattack-talk | `Counterattack` | Orko | i1 / i2 / w2 | i3 / w1 | Setup; Talk | W2, CA13, CA14 | about 1 min (the event then runs 20 min) |
| br-fizzule | `Deep-Cover` | Rogo | i1 / i2 / w2 | i3 / w1 | Setup; Flares; Salute; Turn-in; Back | W2, FZ1-FZ5 | about 3 min |
| br-mission | `Mission-Possible` | Rogo | i1 / i2 / w2 | i3 / w1 | Setup; Drones; Patrollers; Lookouts; Puzik | W2, MP1-MP4 | about 4 min |
| br-polly | `Plundering-the-Plunderers` | Rogo | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Jewel; Cracker; Aggro | W2, PO1-PO3 | about 3 min |
| br-sarilus | `Sarilus-Foulborne` | One | i1 / i2 / w2 | i3 / w1 | Setup; Fight | W2, DR1, DR2 | about 2 min |
| br-principal | `The-Principal-Source` | Orko | i1 / i2 / w2 | i3 / w1 | Setup; Sample | DR3, DR4 | about 2 min |
| br-jorn | `Jorn-Skyseer` | Orko | i1 / i2 / w2 | i3 / w1 | Setup; Talk; Bless; Again | W2, JO1-JO4 | about 1 min |
| br-fissure | `Bubbling-Fissure` | Orko | i1 / i2 / w2 | i3 / w1 | Setup; Near | FI1 | about 1 min |
| br-stalker | `Razormane-Stalker` | Orko | i1 / i2 / w2 | i3 / w1 | Setup; Hold | W2, RS2 | about 2 min |

One card per subject for both modes: no `-cpp` twin. Each card tells the modes apart by W2 in Setup (`.npc aiinfo` on the
subject, the class asserted as a premise and recorded against the run's world); br-principal and br-fissure have no creature
subject before the act and record the world by the run's world name only. The checks the rows do not meet today carry a
per-world `expect_fail` on i3 / w1 naming R1 (R2 for CA15, R3 for RS2), lifted when the package is applied and its run is
green. Module defects of 8.2 are judged in their fixed behaviour where a card meets them (items 4, 6 in br-counterattack, item 7 in
br-jorn): red on the C++ worlds until the module fix lands, never expect-failed; items 1-3, 5 and 8 have no player way in these
cards (named in their prose). This rule overrides DECISIONS 2 and 4 for the cards (the review of 2026-11-15).

Expected today:
- **Green on both:** br-mission (the rows exist since `mp`); br-polly's Jewel and Cracker (PO1, PO2: core on both).
- **Green on C++, red on rows (expect_fail i3 / w1):** br-gilthares (Accept on), br-gilthares-lost (Accept, Away), br-shredder
  (Accept on), br-affray (Start on), br-counterattack (Accept, Banner: its banner click stops a rows run), br-counterattack-talk (Talk: no kolkars, the menu stays),
  br-fizzule (Salute on), br-polly (Aggro), br-sarilus (Fight), br-principal (Sample), br-jorn (Talk on), br-fissure (Near),
  br-stalker (Hold). Later steps of a red step fall to "nelze posoudit" by their premise.
- **Red on C++ until a module fix (never expect-failed):** br-counterattack Fight (item 4) and End (item 6), br-jorn Talk
  (item 7).

**Split across worlds:** yes. Each card is one file run on a C++ world and on a rows world; map 1 is per world, so the runs
share nothing. **Within one world:** br-gilthares-lost and br-gilthares share Gilthares (each ends with him gone for 413 s:
the second card's Setup waits up to 500 s for his respawn: a `.respawn` with Orko selected answers "select a creature" and respawns nothing); br-counterattack and
br-counterattack-talk share Regthar (the talk card leaves a 20 min event: run br-counterattack first, the talk card last of
the world's day); br-fizzule and br-mission share the tower area but not their subjects. Everything else runs in parallel.
**No cut into sub-cards** beyond the lost card and the talk card: an escort cannot start at a later point, the Affray and
Counterattack come only whole.

### 5.1 Card spec

Build them with a generator `test-cases/The-Barrens/br_cards.py` that copies the helpers of
`test-cases/Westfall/wf_cards.py` / `test-cases/Loch-Modan/lm_cards.py` as they stand (the `.npc aiinfo` read waited for,
`trtwatch` for the monster-say record, the quest accept `trtaccept`, the quest log read, the follow, the assist, the marks,
the clock `until`s, the combat-log death reads) and the `gps_probe` of `test-cases/Blackrock-Spire/bs_cards.py`
(`TargetUnit('player')` first, then `.gps`, then a plain wait).

Each card's `[card]`:
- `dungeon = "The Barrens"`, `family = "br"`, `suites = ["The-Barrens"]`, `covers = ["modules/mod-zone-the-barrens/"]`;
- `depends` = `core:modules/mod-zone-the-barrens/`, the rows update `rows:<stamp of br-rows>` (once R1 has its dated update),
  and `trt:crates/trt/`;
- `[setup]` the previous quests by `quests_rewarded` (858, 1718, 852, 2460, 2382, 3580 per card) and the subject's quest by
  `quests_absent`;
- a header comment naming the C++ run (i1 / i2 / w2), the rows run (i3 / w1), the world proof (W2), the `expect_fail`s and
  the lead faction line (`Lead faction: Orko (Horde): ...` per 4.1);
- `trash` with the reason per card (Northwatch's guards and the coast's pirates are the escort's fights, not trash; the tower's
  Venture Co. are br-mission's subjects).

Quotes cite the row ids. English text. No task ids in code comments.

Rules every card keeps:
- **Setup = the shortest legal way to the subject**: `.gm on`, `.god on`, one `.go creature <guid>` (or `.go xyz` on open
  ground beside the subject), wait 8 s; `TargetByName(...)` (a frame late, then re-read); premises: alive, within 15 yd and
  |dz| < 3, not in combat; the `.npc info` reads; `.npc aiinfo` (W2); `ClearTarget()`; `.gm off`, then **2 s before any
  `seen` / `gone` check** (a GM is sent units and objects a player is not, `GameObject.cpp:1278-1284`, and they leave the
  client only at the next visibility pass).
- **Server-side quest premises by `.quest status <id>`** with the lead selected (`TargetUnit('player')`): "Quest ID: N -
  [COMPLETE]", "[INCOMPLETE]" or "[FAILED]" (`Commands.cpp:4276`); never `.quest complete` as a premise. An event quest reads
  "[COMPLETE] - Rewarded: No" only after its event (898 and 863 have no objective count, so their accept alone reads
  INCOMPLETE until the event, open check 6.8).
- **benilla is the client**: gossip, objective and speaker texts are assumptions until a first run records them; every quote
  says "benilla, unverified" until then.
- **A chat forbid needs a chat line in its window**: every step with a chat forbid ends with `gps_probe` before its last mark.
  Windows close on the end mark.
- **No `wait_for` on a line one mode may never produce**: every module line (370-380, 298-305, 123-127, 211-219, 66149 / 66150)
  never comes on a rows world today, so their steps use clock windows from the act's mark and later steps fall to "nelze
  posoudit" by their premise.
- **Aggro (f)**: a level 60 pulls a hostile from about 23 yd and within 5 yd of a walk leg's end; every `.go` / walk spot is on
  open ground away from spawns (open check 6.6 lists the spots).
- **Rows ticks (g)**: a rows spell-list tick is 1.25-1.35 s; RS2's and CA15's windows allow it.
- **Escorts (h and the Searing Gorge / Westfall lessons)**: keep the escort's path clear (the waypoint clock runs only out of
  combat); `FollowUnit` only on a friendly escort (the client refuses it on a hostile); a swing from CheckInteractDistance 3
  (9.9 yd) is out of reach, so close to melee first; re-issue `AttackTarget()` until a combat-log blow names the target; defend
  without a swing until the foe is in melee reach; a named FALLBACK `.aoedamage 2000` (the lead's valid targets only, the
  friendly escort is untouched) with its count recorded.
- **Counts**: deaths by "X dies." lines only (a kill by the lead prints "You have slain X!" too).
- **A respawn of a living creature** sends no wire `gone` / `seen`: such a return is a place read (`.gps`); a DisappearAndDie,
  a ForcedDespawn and a corpse removal do send them.
- **A fight step holds melee**: `{ melee = true }` before every long wait.
- **Played where a player can**: accepts and turn-ins by the dialogs, the follow by `FollowUnit`, the fights by
  `TargetByName` + `AttackTarget()`, items by `UseContainerItem`, the gossip by `SelectGossipOption`, walks by trt walk.
- **Every window hangs on a mark set by the act and ends inside its step.**

Per card:
- **br-gilthares** (Gilthares 15031). Lead faction: Orko (Horde): 898 is Horde only and Gilthares speaks Orcish.
  - Setup: as the rules at his cell; premise alive at the cell (else FALLBACK `.respawn`); "npcFlags: 2.", "Faction: 35.";
    W2 (the escort class); `forbid_err` from Setup.
  - Accept: the dialog, mark acc; GI1 370 and "Faction: 232." / GI2 "npcFlags: 0." at acc+1; FollowUnit on him.
  - Run: GI3 `.gps` at acc+10; the hold's guards: defend (rules), FALLBACK `.aoedamage 2000` if he drops below half health
    (UnitHealth read every 2 s), count recorded; GI4 371 (mark p16) and no 372 before p16+29; GI5 372; GI6 373 (mark p18).
  - Coast: the Southsea fights as above; GI7 378 (mark p37); GI14 lines recorded.
  - Ratchet: GI8 379 (mark p47).
  - End: GI9 380 (mark h), the log's 898 complete in h..h+5, `.quest status 898` at h+3; GI10 `gone 3465` in h+7..h+15.
  - Turn-in: Brightsun's dialog, GI12 "Rewarded: Yes".
- **br-gilthares-lost** (the same). Lead faction: Orko.
  - Setup and Accept as above (GI1, GI2), mark acc.
  - Away: trt walk 110 yd north-east into open ground (away from the hold's guards, spot in 6.6), mark away; GI15
    `.quest status 898` "[FAILED]" in away+6..away+20 (the check runs every 5 s out of combat, the first 1 s after the start).
  - Back: walk back to the cell; a forbid `seen 3465` for 20 s with a `gps_probe` at its end (he is gone until his respawn).
  - Clean: abandon 898; FALLBACK `.respawn` beside the cell (for the next card), recorded.
- **br-shredder** (the shredder 14387). Lead faction: Orko (Horde, the Barrens; 863 has no race gate).
  - Setup: `quests_rewarded = [858]`; as the rules; "Faction: 69."; W2.
  - Accept: the dialog, mark acc; SH1 298, "Faction: 637.", "npcFlags: 0." at acc+1; FollowUnit (it runs).
  - Run: SH2 299; SH3 300 (mark p9).
  - Ambush: SH4 2 `seen 3282` and yell 301 (mark amb); defend; SH5 two "Venture Co. Mercenary dies." (FALLBACK `.aoedamage 2000`,
    count); SH6 302 (mark p18).
  - End: SH7 303, 304, 305 (mark e); SH8 the log's 863 complete and `seen 3451` (mark h); SH9 the Pilot's two says in
    h+4..h+20; SH10 `gone 3439` in h..h+45.
  - Turn-in: Sputtervalve in Ratchet (FALLBACK `.go creature 14388`: the walk is not the subject), SH15.
- **br-affray** (Twiggy 14349, Klannoc 14137). Lead faction: Orko (1719 is Warrior only).
  - Setup: `quests_rewarded = [1718]`; at Klannoc; Twiggy W2; a forbid `seen 6240` over Setup and Accept.
  - Accept: Klannoc's dialog.
  - Start: trt walk into trigger 522 (-1679.3, -4329.0), mark t; AF1 124; AF2 6 `seen 6240`.
  - Fray: AF3 each 125 line; Orko fights only the challenger that turned hostile (TargetByName after each 125); AF4 six
    "Affray Challenger dies." and six 126; FALLBACK `.aoedamage 2000` only if a challenger lives 20 s after its 125.
  - Will: AF5 `seen 6238` (mark w); AF6 123; AF7 "Big Will dies.", 127, the log's 1719 complete, `.quest status 1719`.
  - Turn-in: Klannoc, AF8.
- **br-counterattack** (Regthar 13979). Lead faction: Orko (4021 is Horde; a group quest played alone).
  - Setup: `quests_rewarded = [852]`; at Regthar; W2; no kolkar seen (forbid with a `gps_probe`).
  - Accept: the dialog, mark acc; CA1 211; CA2 at least 12 kolkars seen; CA3 at least 5 guards seen.
  - Fight: walk west to the line (spot in 6.6), fight the kolkars; count "Kolkar Invader dies." + "Kolkar Stormseer dies." from
    acc; CA6 214 after the 10th (mark k10); CA15 the emote 213 at least once (C++); CA17 one Throw line; CA7 `seen 9456` and 218
    after the 20th (mark kz), 215 in kz-3..kz+5. FALLBACK `.aoedamage 2000` at most every 30 s, the count recorded.
  - Banner: kill Krom'zar; CA8 "Warlord Krom'zar dies.", GO 164690 seen within 5 s, 219; CA9 loot the banner, the log's 4021
    complete.
  - End: CA10 no kolkar or guard seen after d+40 (forbid with a `gps_probe`).
  - Turn-in: Regthar's dialog, "Rewarded: Yes".
- **br-counterattack-talk** (Regthar). Lead faction: Orko.
  - Setup: `.quest add 4021` (FALLBACK: the accept itself would start the event); `.quest status 4021` "[INCOMPLETE]"; W2.
  - Talk: the gossip; CA14 the option "Where is Warlord Krom'zar?" listed (benilla, unverified); select it (mark sel); CA13 211 /
    4926 in sel..sel+3 (both); `seen 9524` or `9523` in sel..sel+10 (C++, expect_fail i3 / w1); the frame closed at sel+2
    (C++; rows open page 1883: expect_fail i3 / w1). Abandon 4021.
- **br-fizzule** (Fizzule 13985). Lead faction: Rogo (2458 is Rogue and Horde only).
  - Setup: `quests_rewarded = [2460]`; `.quest add 2458` (FALLBACK: the giver is in Orgrimmar); `.additem 8051` (the Flare Gun,
    open check 6.4); `.go xyz` 15 yd from him on open ground; W2; "Faction: 16.".
  - Flares: FZ1 salute first ("Faction: 16." stays); FZ2 the Flare Gun on him twice (mark f2); defend without a swing.
  - Salute: `/salute` with him selected (mark s); FZ3 "Faction: 35." at s+1, his salute.
  - Turn-in: FZ4 turn in 2458, accept 2478 from him, both inside f2+100.
  - Back: FZ5 "Faction: 16." in f2+118..f2+130; walk 30 yd off (he turns hostile).
- **br-mission** (the tower). Lead faction: Rogo (2478 is Rogue and Horde only; the credits need rogue abilities).
  - Setup: `.quest add 2478` (FALLBACK: shortest way; the giver is Fizzule behind br-fizzule's dance); W2 on a Drone.
  - Drones / Patrollers / Lookouts / Puzik: stealth, open with Garrote or Ambush on a Drone, Rupture on a Patroller,
    Eviscerate on a Lookout, Ambush on Puzik; after each, the objective counter read (MP1-MP4). Lab point 7.4: a target
    that dies from the opener may still count (open check 6.7).
- **br-polly** (the Jewel 13293). Lead faction: Rogo (2381 is Rogue and Horde only).
  - Setup: `quests_rewarded = [2382]`; accept 2381 from Wrenix in Ratchet (FALLBACK `.quest add 2381` if Wrenix is not at
    20954); `.additem 7970` (E.C.A.C.); `.go xyz` beside the Jewel, stealth.
  - Jewel: open it (mark o); PO1 `seen 7167` in o+4..o+10.
  - Cracker: E.C.A.C. on Polly (mark c); PO2 `seen 7168`, `gone 7167`; W2 on Polly Jr.
  - Aggro: attack her (mark a); PO3 66149 and 66150 in a..a+3.
- **br-sarilus** (Sarilus 15084). Lead faction: One (Alliance): his only quest 1017 is Alliance.
  - Setup: `.go xyz` 25 yd from him; W2; attack (mark a).
  - Fight: DR1 at least 2 `seen 3950` in a..a+20; DR2 at least 3 Frostbolt lines in a..a+20; then kill him.
- **br-principal** (the pool 50385). Lead faction: Orko (6127 is a Horde Druid quest; no Druid lead).
  - Setup: `.additem 15842`; `.go xyz` at the pool's far side (about 35 yd from Sarilus, 6.6).
  - Sample: use the sampler (mark u); DR3 3 `seen 12319`, three "Burning Blade Toxicologist dies." (FALLBACK `.aoedamage
    2000`, count); DR4 15843 in the bags.
- **br-jorn** (Jorn 13949). Lead faction: Orko (Horde NPC; 3580 Tauren only, set by `quests_rewarded = [3580]`).
  - Setup: `quests_rewarded = [3580]`; `.unaura 16618` on Orko; W2.
  - Talk: the gossip; JO1 the option listed; JO2 GetGossipText recorded.
  - Bless: select it (mark b); JO3 'Spirit of the Wind' on the player in b..b+3.
  - Again: JO4 a second gossip shows no option.
- **br-fissure** (GO 14509). Lead faction: Orko (877 is Horde).
  - Setup: `.unaura 17775`; `.go xyz` 15 yd from the fissure.
  - Near: walk to 3 yd (mark n); FI1 'Air Bubbles' on the player in n..n+3.
- **br-stalker** (one Razormane Stalker, guid in 6.6). Lead faction: Orko (the Barrens' Razormane).
  - Setup: `.go creature <guid>`; W2.
  - Hold: let it attack (mark a), defend without a swing for 40 s (god mode); RS2 count of Sinister Strike lines in a..a+40:
    3 or 4 on C++ (8, 23, 35 s, then 12-15 s); rows (spell 1758, list tick) recorded, expect_fail i3 / w1 (R3).

## 6. Open checks (the lab, read-only)

1. W1: after a boot of i1 and i3, the loader's line in the world log ("scripts registered" / "disabled").
2. `SELECT entry, ai_name, script_name FROM creature_template WHERE entry IN (3465, 3439, 6248, 3389, 9524, 9458, 9456, 3457,
   3986, 3387, 7168, 7233, 7288, 7307, 7308, 7310);` on i1 and i3 (the script names present on both).
3. `SELECT id FROM quest_start_scripts WHERE id IN (898, 863, 4021, 1719, 2458); SELECT id FROM quest_end_scripts WHERE id IN
   (898, 863, 4021);` empty on every world (R1's ids; read here from the files: free).
4. `.quest add 2458` gives the source item 8051 or not (if it does, the Setup's `.additem 8051` is dropped).
5. The core path of spell effect SEND_EVENT 61: `event_scripts` skipped when the C++ `ProcessEventId` returns true (read
   `SpellEffects.cpp`); else R1's 5246 rows double on C++.
6. Spots (from `creature` rows within 30 yd): the hold's way out; 110 yd off the cell for br-gilthares-lost; the kolkar line
   west of Regthar; 15 yd from Fizzule; the pool's far side; one Razormane Stalker guid in open ground.
7. Spells 10265-10268: their effect (kill credit to the caster's quest, or an item 8074 for Puzik).
8. `.quest status` of an event quest (898, 863) right after the accept: "[INCOMPLETE]" expected.
9. Whether the fissure GO (z 71.2) is under the oasis water (FI1's walk or a swim).
10. broadcast_text rows equal to script_texts -1000123..127, -1000298..305, -1000370..380, -1780211..219 (R1 reuses them,
    else adds new ones in the block).
11. The Pilot's texts 1045 / 1046; aura 6408's name; spell 1758 vs 15667 (both "Sinister Strike", ranks).

## 7. Notes for the first runs, lab questions

1. br-gilthares: the hold's guards and the coast's pirates are the unknown; the first C++ run records every fight, its foes and
   the FALLBACK count; windows widen from it.
2. Respawns: Gilthares and the shredder 413 s, Twiggy 275 s, Fizzule 600 s; Regthar's event 20 min.
3. br-counterattack: the kill count includes the defenders' kills; the first run records the time to 10 and 20.
4. br-mission: whether a level 60 opener kills a level ~20 target before the spellhit credit (both modes), and which
   abilities Rogo has bound.
5. br-affray: the challengers turn hostile every 25 s whether the last died: Orko kills each before the next (a level 60 does).
6. br-jorn: the page text shown (1875 on C++ while item 7 is open; the card judges 90152, the fixed page).
7. Do not run br-counterattack-talk before br-counterattack on the same world the same 20 min.

## 8. Coverage check (Opus, 2026-11-15)

### 8.1 Every row to its card

| Section | M | E | U | Cards |
|---|---|---|---|---|
| W | 1 | 1 | 1 | all |
| GI | 12 | 1 | 6 | br-gilthares, br-gilthares-lost |
| SH | 11 | 2 | 2 | br-shredder |
| AF | 8 | 2 | 3 | br-affray |
| CA | 12 | 3 | 5 | br-counterattack, br-counterattack-talk |
| FZ | 5 | 0 | 1 | br-fizzule |
| MP | 4 | 1 | 0 | br-mission |
| PO | 3 | 1 | 0 | br-polly |
| DR | 4 | 1 | 1 | br-sarilus, br-principal |
| JO | 4 | 1 | 0 | br-jorn |
| FI | 1 | 1 | 1 | br-fissure |
| RS | 1 | 1 | 1 | br-stalker |
| **Total (102)** | **66** | **15** | **21** | 14 cards |

### 8.2 Module defects and rows defects

Module (`tb`), each with severity and fix. No timer captures a creature or player pointer: the module keeps GUIDs and
re-resolves them each tick (Twiggy, Regthar, the shredder), so no dangling-pointer risk.

1. **Medium.** `tb:412-424` (Twiggy): when the player is gone or dead, `Reset()` runs and the switch goes on into step 0, which
   summons six fresh challengers and sets the step to 1 with no event running; the next start resumes at step 1 with those
   challengers (a wave not summoned at the start, or, if they left after 600 s, item 2). Fix: return after Reset.
2. **Medium.** `tb:427-430` (Twiggy, step 1): a missing challenger calls Reset, then `++Challenger_Count` and a 25 s timer run;
   the next event starts with the count at 1, so one challenger of the next wave never turns hostile. Fix: return after Reset.
3. **Low.** Twiggy's Reset (`tb:329-344`) never despawns the challengers or Big Will, and his own evade resets a running event.
   Fix: despawn the stored GUIDs in Reset.
4. **Medium.** Regthar (`tb:793-801`, `tb:908-935`): the off-position kolkars respawn every 30 s and count toward 10 and 20;
   respawn times mix seconds and milliseconds (600 at `tb:787` vs 600000 at `tb:1015`); `deadKolkarCount` is a uint8 tested by
   `==` (a long event can pass 255 and hit 10 / 20 again). Fix: one unit (seconds), count only slot kolkars, test `>=` once.
5. **Low.** `tb:1067-1083`: any gossip option starts the event (the action is ignored; the menu has one option today). Fix:
   test the action.
6. **Low.** `tb:950-968`, `tb:874-906`: Krom'zar's two Invaders are not stored, so the end does not remove them (they leave by
   their 10 min timer). Fix: store and unsummon them.
7. **Low.** `tb:1521` + `tb:1525` (Jorn): the menu is sent twice; the custom page 90152 is overwritten by the default page at
   once. Fix: return after the first send.
8. **Low.** `tb:857`: `DoScriptText(SAY_DEFEND, a)` with `a` the last summon, null if that summon failed (DoScriptText then
   logs an error and says nothing). Fix: say it from a stored guard.
9. **Trivial.** `tb:513`: a C-style cast of Twiggy's AI to `npc_twiggy_flatheadAI*` (no type check). Fix: `dynamic_cast`.
10. **Trivial.** The shredder's `m_bIsPostEvent` is cleared only by the despawn (`tb:556-565`). No effect today.
11. **Trivial.** `tb:1086-1100`, `tb:1603-1607`: the commented `event_the_conterattack` and its registration: dead code.
12. **Doc.** `tb:17-30`: the header names quest 6981 (no hook here) and lists fewer scripts than registered.

Rows (to be written by a rows package; the SHEET names no stamp; stamps come after 20261118130000):

- **R1 (high): the module has no rows.** A rows wip `br-rows` on the free id block **5500601-5500699** (checked: `git grep`
  of `55006[0-9][0-9]` in sql/, modules and src on fork/1181dev 529f4e076 finds nothing; every id is below 16777215; no
  `test-cases/*/SHEET.md` on fork/tc/cards-new-way 064575a37 claims it, the claimed blocks end at 5500499 and Darkshore /
  Eastern Plaguelands take 5500501-599 / 5500701-799). Quest scripts under the quests' own ids, each free in
  `quest_start_scripts` (read from the files: no row for 898, 863 or 4021). Gossip pages: R1 writes no new `gossip_menu`; it
  adds one option to 1242 (page 1875 exists) and changes the script of 1882's option (pages 2533 / 2534 exist). It writes:
  1. **Gilthares (898):** `quest_template.StartScript` 898 and `quest_start_scripts` 898 (first step ends on condition 230121,
     "the C++ runs"): faction 232, IMMUNE_TO_NPC off, stand, TALK 370 (a broadcast_text equal to -1000370), npc flags 0,
     START_WAYPOINTS on `creature_movement_template` 3465 (the 54 points of `swp` with the waits 16 / 17 / 18 / 37 / 53), a map
     event for the lost check (START_MAP_EVENT, datalong4 6 for the run back to the fight's start), point scripts for 371, 372,
     373, 378, 379, 380 + the group's 898 complete, then despawn (respawn 413 s); `ai_name` 'EventAI' with the aggro lines (25 %,
     a non-player, area 391) and the respawn's IMMUNE_TO_NPC.
  2. **The shredder (863):** StartScript 863 and `quest_start_scripts` 863 (gated): TALK 298, faction 637, run, npc flags 0,
     START_WAYPOINTS on 3439 (25 points), point 0 TALK 299, point 9 TALK 300 + walk, point 17 two 3282 (120 s out of combat) +
     the yell 301 + attack, point 18 TALK 302 + run, point 24 TALK 303 / 304 / 305 at 5 s, 863 complete for the group, Pilot
     3451 beside it (180 s), stand state dead, despawn after 40 s.
  3. **The Affray (1719):** `areatrigger_generic_script` 522 (gated on Twiggy's script, 1719 incomplete, Twiggy within 30 yd,
     no map event running): TALK 124, six 6240 at the ring (faction 35, the spawning flag), every 25 s TALK 125 and one turns
     hostile; on each death TALK 126 and the corpse removed; Big Will 6238 to the ring, 15 s, faction 7, TALK 123; his death
     TALK 127 and the end. The faults of items 1-3 not copied (DECISIONS 4).
  4. **Counterattack (4021):** StartScript 4021 and `quest_start_scripts` 4021 (gated), and `gossip_scripts` 1882 changed
     to start the same map event (the C++ closes the menu: DECISIONS 3): TALK 211, the 12 + 4 kolkars, the 5 + 4 guards, the
     death count in map event variables (10: Lanti'gah's yell 214; 20: Krom'zar with two Invaders, the yell 218, 8 phase-2
     guards and 215), Krom'zar's death (his own banner row stays), yell 219, the end 30 s later and at 20 min; the Axe
     Thrower 9458 as EventAI (aggro 50 % 216 / 217, Throw 10277 every 1 s at range). The faults of items 4-6 not copied.
  5. **Fizzule (2458):** 7233 as EventAI: spellhit 10113 / 10137 count (a creature variable), receive-emote SALUTE with the
     count at 2 or more and faction not 35: remove auras, combat stop, faction 35, emote salute; 120 s later evade and the
     faction back.
  6. **Polly Jr. (7168):** EventAI aggro TALK 66149 and 66150, once per reset.
  7. **Sarilus (3986):** EventAI: cast 6490 every 9 s (first 1.5-9 s), on a summon cast 6488 and 6498 on it, Frostbolt 20806
     every 3.5-4.5 s.
  8. **The Principal Source:** `event_scripts` 5246 (source a player): three 12319 at the three places, 120 s or dead,
     attacking the source.
  9. **Jorn (1242):** a `gossip_menu_option` on 1242 "Jorn, I need another Blessing of the Wind!" (condition: 3580 rewarded
     AND NOT aura 16618), action: cast 16618 on the player, re-open 1242 (page 1875, DECISIONS 2).
  10. **The fissure (3737):** per DECISIONS 6 (default: an invisible trigger creature at the GO with EventAI, a 5 yd
      out-of-combat line-of-sight event casting 17775 on the player when he lacks it).
  11. **The stalker (3457):** EventAI: Stealth 1784 at spawn and evade, Sinister Strike 15667 first 8 s, then 12-15 s; spell
      list 34570 dropped from the template (R3).
  The block's plan: 5500601-5500609 conditions; 5500610-5500629 Gilthares; 5500630-5500644 the shredder; 5500645-5500664 the
  Affray (map event 5500645); 5500665-5500689 Counterattack (map event 5500665); 5500690-5500699 Fizzule, Polly, Sarilus,
  the Principal Source, Jorn, the fissure's helper, the stalker. EventAI event and script ids per creature (entry x 100 + n)
  where free, else in the block.
- **R2 (medium): the Kolkar Invader's own rows differ** (D14): Rushing Charge on aggro instead of beyond 12 yd with the emote
  213, Strike by list 95240 instead of 4-9 s, Tetanus every 8-15 s instead of 30 s. Fix in the same package.
- **R3 (low): the Razormane Stalker's spell list 34570** casts 1758 every list tick (D22). Fix with R1 item 11.
- **R4 (low): Regthar's option on a rows world** says 4926 and opens 1883 without the event (D13). Fix with R1 item 4.

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | every module line on its absence (rows today); the factions on no change; the seen counts on fewer units; the quest status on no completion; the stalker count on the rows' tick; MP on no counter |
| 2. GM-set vs played | played: accepts, follows, fights, the trigger walk, the flares and salute, the openers, the Jewel, the cracker, the sampler, the gossip, the fissure walk; GM-set: hops, god mode, reads, `.quest add` (2458, 2478, 4021-talk), `.additem` (8051, 7970, 15842), `quests_rewarded`, `.respawn` and `.aoedamage` FALLBACKs |
| 3. places a player cannot reach | none known; the fissure's depth is open check 6.9 |
| 4. which world | W2 in each Setup (br-principal, br-fissure: the run's world name) |
| 5. shortcut kills | FALLBACK `.aoedamage` only, counted and recorded; no `.die` |
| 6. anchored windows | every window hangs on a mark set by its act (acc, p16, h, t, w, k10, kz, f2, s, o, c, a, u, b, n) |
| 7. scaled | none |
| 8. what the card does not see | the U rows (section 3), emotes, the stealth, the gait; shots for eyes at GI9, AF7, CA8 |
| 9. console errors | `forbid_err` from Setup on every card |
| 10. staleness | `depends` = `core:modules/mod-zone-the-barrens/`, `rows:<stamp of br-rows>`, `trt:crates/trt/` |
| 11. Setup does only its subject | one hop, the premises, W2; quests by `quests_rewarded` or the subject's own dialog |
| 12. the lead's faction | 4.1: Orko (Horde), Rogo (Rogue quests), One (Sarilus, Alliance quest) |

## DECISIONS (for the reviewer; the default first)

1. **The two escorts' ends:** copy the C++ (vanish, respawn after 413 s). Default: yes.
2. **Jorn's page:** R1 shows page 1875 (what the C++ shows in fact, item 7), not 90152. Default: 1875; fix item 7 in the module
   later and switch both.
3. **Regthar's option on rows:** start the event and close the menu as the C++ (not open page 1883). Default: as the C++.
4. **The Affray's and Counterattack's faults (items 1-6):** R1 does not copy them; the module is fixed by its own task.
   Default: not copied, the C++ fixed after (rows equal the fixed C++).
5. **The Affray's ambient roars and cheers (AF10):** R1 copies them as a 2 s timer. Default: copy, unjudged.
6. **The fissure on rows:** an invisible trigger creature with EventAI (default) or leave it U.
7. **br-sarilus played by One** (the Alliance quest) though he stands in the Horde's Barrens. Default: One.
8. **The Druid quest 6127:** played by Orko with the sampler added by GM (no Druid lead). Default: yes.

## Counts

- Mechanic rows: **102** (W 3, GI 19, SH 15, AF 13, CA 20, FZ 6, MP 5, PO 4, DR 6, JO 5, FI 3, RS 3): **M 66, E 15, U 21**.
- Cards: **14** new (br-gilthares, br-gilthares-lost, br-shredder, br-affray, br-counterattack, br-counterattack-talk,
  br-fizzule, br-mission, br-polly, br-sarilus, br-principal, br-jorn, br-fissure, br-stalker); old cards: 0 to rewrite or
  delete (b50 and tb-saern kept, no overlap to touch).
- D: 26 lines (rows wrong 21, module wrong 1, equal on both 4).
- Module defects: **12** (medium 3, low 5, trivial 3, doc 1). Rows defects: **4** (R1 high, R2 medium, R3 low, R4 low).
- Lead factions: Orko 10 cards, Rogo 3, One 1.
