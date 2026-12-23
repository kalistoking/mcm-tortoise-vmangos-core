# Silithus (map 1, zone 1377): the audit sheet

Opus 5.5, 2026-11-16 (the coverage check of the zone module). Same structure as `test-cases/Westfall/SHEET.md`,
`test-cases/Wetlands/SHEET.md` and `test-cases/Loch-Modan/SHEET.md`; the Solenor model is Burning Steppes' Klinfran
(`test-cases/Burning-Steppes/SHEET.md`, card bp-klinfran: the non-hunter's path). the owner’s rule of 2026-11-02: a zone is
done like a dungeon, by its module and not by the flat cards; measure the C++ first, then make the rows identical (rows that
differ from the C++ are a rows defect unless the C++ is proven wrong). Row ids (DM4, WS2 ...) are cited in the quotes of the
cards to be generated; D-numbers are the parity differences of section 1.16.

It covers the whole module `modules/mod-zone-silithus`, read in three parts: `silithus.cpp` (part 1), the Field Duty Alliance
folder (part 2) and the Field Duty Horde folder (part 3). All three are read.

**silithus.cpp registers twelve names** (`si:2529-2606`):
- `npc_highlord_demitrian` (14347): the gossip that hands out the Vessel of Rebirth and calls Prince Thunderaan.
- `npc_prince_thunderaan` (14435): emerge, a yell, two spells, a threat wipe.
- `go_wind_stone` (the twelve Twilight wind stones): a spell-activate hook that summons the templar, duke or royal of the
  option the player picked.
- `npc_solenor` (Nelson the Nice 14536 who becomes Solenor the Slayer 14530) and `npc_creeping_doom` (14761): the hunter's Stave
  quest 7636 encounter.
- `npc_colossus` (Zora 15740, Regal 15741, Ashi 15742): a zone line at spawn, Colossal Smash, and a war-effort bit at death.
- `npc_Geologist_Larksbane` (15183): a four-minute show after the turn-in of 8315 "The Calling".
- `npc_Emissary_Romankhan` (14862): the Calling's boss (mana drain AI).
- `npc_boss_vam` (15547): three spells; **no spawn and no summoner anywhere** (dead content).
- `npc_anachronos_the_ancient` (15381) and `go_crystalline_tear` (180633): the 55-stage "War of the Shifting Sands" scene after
  the accept of 8519.
- `go_scarab_gong` (180717): the AQ gate opening after the turn-in of 8743 "Bang a Gong!", tied to the core's war effort.

**Count (all three parts):** see "Counts" at the end. Research only: no run, no MySQL, no lab, no trt.exe. Live-only facts are
open checks in section 6; lab questions in section 7.

Sources:

- **C++** = `modules/mod-zone-silithus/` on fork/1181dev **2f235bcb9** (2026-11-16; the module's last commit **9380d7505**,
  2026-11-15), read by `git show`. This worktree is tc/si-sheet off fork tc/cards-new-way. 22 files: the loader (24), README (35),
  conf.dist (12), `silithus.cpp` (2608), `silithus/silithus.h` (35), `field_duty_alliance/` (defines.h 82, nozzlespring 58+29,
  blackanvil 111+32, hivezora 163+44, janela 244+51, trigger_field_duty_alliance 733+97) and `field_duty_horde/` (defines.h 30,
  hiveregal_hunterkiller.h 178, krug_skullsplit.h 360, merok_longstride.h 203, orgrimmar_legion_grunt.h 104,
  shadow_priestess_shai.h 105).
  - `ld` = `src/mod_zone_silithus_loader.cpp`: `Addmod_zone_silithusScripts` reads `mod-zone-silithus.Enable` (default true);
    off -> "[mod-zone-silithus] disabled by mod-zone-silithus.Enable -- no script registered"; on -> `AddSC_silithus()` and
    `RegisterScripts_Silithus()` (`silithus.h`), then "[mod-zone-silithus] Silithus's scripts registered from the module".
    The Field Duty classes register through `RegisterScripts_Silithus` (alliance `RegisterScript()`, horde `register_script()`),
    so no Field Duty file is dead by registration (checked per file in parts 2 and 3).
  - `si` = `src/silithus.cpp` (2608), cited by line.
- **Core** at fork/1181dev: `se` = `src/game/Spells/SpellEffects.cpp` (`EffectActivateObject` 4450-4458: the GO's AI
  `OnActivateBySpell` first, else the `GameObjectActions` switch; 15 Despawn, 16 MakeInert, `SharedDefines.h:345+`);
  `he` = `src/game/HardcodedEvents.cpp` (`WarEffortEvent` 1166-1300, `UpdateHiveColossusEvents` 1522-1539); `heh` =
  `HardcodedEvents.h` (stages 266-280: 7 GONG_WAIT, 8 GONG_RUNG, 9 BATTLE, 10 CH_ATTACK, 11 FINALBATTLE, 12 COMPLETE; hive bits
  326-328: ASHI 0x01, ZORA 0x02, REGAL 0x04); `om` = `ObjectMgr.h:624-627` (saved variables `VAR_WE_GONG_TIME` 30052,
  `VAR_WE_GONG_BANG_TIMES` 30053; `VAR_WE_HIVE_REWARD` 30055); `wes` = `war_effort_state.h:38-66` (game events AQ_GATE 83,
  WAR_EFFORT 84, GONG 85, POST_WAR 86, WORLD_CRYSTALS 65); `cmd` = `Commands.cpp` (`.wareffort info` 19053, `setgongtime` 19168,
  `setstage` 19181, all SEC_DEVELOPER, `Chat.cpp:180-184, 903`; `.quest status` 4276); `smh` = `ScriptMgr.h` (script commands:
  10 TEMP_SUMMON_CREATURE, 11/12 OPEN/CLOSE_DOOR, 17 CREATE_ITEM, 22 SET_FACTION, 27 UPDATE_ENTRY, 53 GAME_EVENT,
  54 SET_SERVER_VARIABLE, 76 SUMMON_OBJECT, 81 DESPAWN_GAMEOBJECT, 83 QUEST_CREDIT, 134 PICK_FREE_BIT, 186 SEND_GOSSIP_MENU).
- **Rows** = `sql/base/tw_world_*.sql` plus every `sql/database_updates/world/*.sql` on fork/1181dev 2f235bcb9, read as files
  (394 dated updates):
  - `ct` creature_template base, `w0510` = `20260510092659_world.sql` (REPLACE of the templates), `w0507` =
    `20260507165648_world.sql` (REPLACE of quest_template), `w0507r` = `20260507184157_world.sql` (quest relations), `w0508` =
    `20260508192404_world.sql` (REPLACE of gameobject_template), `ces` = `20261020143700_world.sql` (the spellhit census: EventAI
    on 14435 and 14536 only).
  - Base tables cited by name: `creature`, `gameobject`, `gossip_menu`, `gossip_menu_option`, `gossip_scripts`, `conditions`,
    `npc_text`, `broadcast_text`, `script_texts`, `quest_end_scripts`, `event_scripts`, `generic_scripts`, `game_event`,
    `game_event_creature`, `game_event_gameobject`, `spell_template`.
  - Nothing names Silithus in `sql/d6` or `sql/wip_updates` (no rows package exists).

## 1. Inventory

### 1.1 Units, objects, quests (map 1)

Every module NPC has `ai_name` '' in the rows (`ct:118-120`, `w0510`), except 14435 and 14536 which got census EventAI rows
(`ces`) for one hook each.

| Entry | Name | Faction | npc_flags | Spawn (guid, spot, respawn) | Rows AI |
|---|---|---|---|---|---|
| 14347 | Highlord Demitrian | 35 | 3 (gossip, quest) | 42744 (-6157.52 1781.23 29.10) 600 s | none, gossip_menu_id 0 |
| 14435 | Prince Thunderaan | 91 base, **35 in w0510** | 0 | summoned (`si:120-130`, `quest_end_scripts` 7786) | EventAI: 9026003 Tendrils hit -> threat -100% |
| 14536 / 14530 | Nelson the Nice / Solenor the Slayer | 1194 / 90 | 1 / 0 | 43224 (-7724.21 1676.43 7.06) 900 s, movement 2 | 14536 EventAI: 9026012-9026014 Wing Clip -> 23279 + text 9785 |
| 14761 | Creeping Doom | 90 | 0 | summoned by spell 23589 | none |
| 14503 | The Cleaner | | | summoned (`si:...DemonDespawn`) | not read (shared with the Stave packages) |
| 15740 / 15741 / 15742 | Colossus of Zora / Regal / Ashi | 370 | 0 | 112004 (-7340.2 1643.75 -34.08), 112005 (-7824.52 663.9 -34.14), 112006 (-6545.32 967.88 0.37), 25 s, wander 5, all in **game event 65 (disabled)** | none |
| 15183 | Geologist Larksbane | 994 | 3 | 42765 (-6825.78 807.26 51.95) 300 s | none |
| 15180 | Baristolth of the Shifting Sands | | | 42761 (-6805.01 814.86 51.26) 300 s | (a speaker of the show) |
| 14862 | Emissary Roman'khan | 16 | 0 | summoned by `generic_scripts` 920802 (-7307.85 838.67 1.64, 2 h) from event 9208 "Glyphs of Calling" | none |
| 15547 | Vam | 14 | 0 | **none, no summoner** | none |
| 15381 | Anachronos the Ancient | 35 | 0 | summoned by the Tear (`si:2228-2251`) | none |
| 15378-15382, 15423, 15414, 15421, 15422, 15424 | the dragons, Fandral, infantry, silithid, conquerors | | | summoned by the scene | not read |
| 15454 | Anachronos Quest Trigger | | | 42922 (-8075.68 1523.58 2.61) | marker |
| 180456 180518 180529 180544 180549 180564 | Lesser Wind Stone (menu 6540) | | | 49433 49311 49314 49321 49332 49335, 300 s | type 2, script go_wind_stone |
| 180461 180534 180554 | Wind Stone (menu 6542) | | | 49450 (-7928.46 1938.13 5.76), 49316 (-6998.96 1226.66 9.16), 49333 (-6716.85 1677.28 8.43), 900 s | type 2, go_wind_stone |
| 180466 180539 180559 | Greater Wind Stone (menu 6543) | | | 49452 (-7898.39 1891.27 9.23), 49317 (-7005.53 1158.18 10.93), 49334 (-6749.07 1647.14 8.07), 10800 s | type 2, go_wind_stone |
| 180633 | Crystalline Tear | 776 | | 49389 (-8028.91 1538.62 2.61) 2 s | type 2 (quest giver), go_crystalline_tear |
| 180717 | The Scarab Gong | 0 | | 49451 (-8069.05 1641.72 27.03) 900 s, **game event 85 (disabled)** | type 2 (quest giver), go_scarab_gong |
| 176146 / 176147 / 176148 | Gate of Ahn'Qiraj / Roots / Runes | | | 66334-66336 (-8133.34 1525.13 17.19) 600 s, **game event 83** | type 0 / 1 / 1, no script |
| 180322 | Ghost Gate | | | 3997168 (-8132.76 1525.19 6.19), game event 83 | type 5 |
| 180514 / 210342 | Glyphed Crystal Prism / Glyphed Crystal | | | summoned by Larksbane's show | type 1 |

Quests (all `w0507`, every one with `RequiredRaces` 0, so neutral; One by default):

| Quest | Title | Giver -> ender | Gate | Objective |
|---|---|---|---|---|
| 7785 | Examine the Vessel | item 19016 -> Demitrian | MinLevel 60 | bring 19016 |
| 7786 | Thunderaan the Windseeker | Demitrian -> Demitrian | prev 7785; flags 64 | 10 x 17771, 19017, 18563, 18564; `quest_end_scripts` 7786: summon 14435 at (-6255 1706.59 6.137) for 30 min |
| 7787 | Rise, Thunderfury! | item 19018 -> Demitrian | MinLevel 60 | bring 19018 |
| 7636 | Stave of the Ancients | Vartrus 14524 -> Vartrus | **Hunter only** (`RequiredClasses` 4) | heads 18952-18955 (Solenor's 18953) |
| 8315 | The Calling | Larksbane -> Larksbane | prev 8314; flags 64; raid | 20465 Crystal Unlocking Mechanism |
| 8519 | A Pawn on the Eternal Board | the Tear -> Anachronos 15192 (Tanaris) | prev 8305 (ended at the Tear); Brood of Nozdormu 910 at least 0; SpecialFlags 2 (event) | the scene's `GroupEventHappens` |
| 8743 | Bang a Gong! | the Gong -> the Gong | Brood 910 at least 0; type 82 (world event) | 21175 Scepter of the Shifting Sands |

### 1.2 The way in

Silithus is a level 55-60 zone. Cenarion Hold (Demitrian, Larksbane, Baristolth) is guarded by friendly Cenarion units; the
wind stones stand in the Twilight's Hammer camps (Southwind Village area -7000 1200, the Crystal Vale side -6700 1650, the
south-west -7900 1900), each among hostile level 57-60 cultists; the colossi wander in the silithid hives; the Tear and the gong
stand by the Scarab Wall at the Ahn'Qiraj gate (-8030 1530 / -8069 1641). There are no `game_tele` names for the stones, so the
Setup hops by `.go xyz` to a clear spot 6-8 yd from the subject, after a FALLBACK `.aoedamage` clears the camp (lesson f: pick
open ground, a level 60 pulls from about 23 yd).

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | The loader's log line | `ld` | none | the world log at boot: "Silithus's scripts registered from the module" or "disabled by mod-zone-silithus.Enable" | U (a boot log read for the lab, open check 6.1) | | 230 |
| W2 | The mode of the world, per card | `ld`; `script_name` beats `ai_name` when the name is registered | `ai_name` '' | `.npc aiinfo` on the card's subject: a module class (`npc_highlord_demitrianAI` ...) on i1/i2/w2, `NullCreatureAI`/`AggressorAI`/`EventAI` on i3/w1, recorded as the run's mode | M | equal (a premise) | every card |

### 1.4 Highlord Demitrian, "DM" (`si:39-140`)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| DM1 | The hello: the quest menu plus the options, on the core's fallback page | `si:72-86`: `PrepareQuestMenu`, `SEND_GOSSIP_MENU(GetGossipTextId)` | gossip_menu_id 0: the quest menu only | the gossip frame opens; option titles listed | M | D1 | si-demitrian |
| DM2 | Option "What do you know of it?": shown if 7785 is not taken and the player holds 18563 or 18564 | `si:77-80` | none | the option is listed with 18563 in the bags | M | D1 | si-demitrian |
| DM3 | The seven pages 6842, 6843, 6844, 6867, 6868, 6869, 6870 with the options "I am listening , Demitrian.", "Continue, please.", "A battle?", "<Nod>", "Caught unaware? How?", "So what did Ragnaros do next?" | `si:92-121` | none | each page's first words (unverified, lesson c) and the next option title | M | D1 | si-demitrian |
| DM4 | The last page gives the Vessel of Rebirth 19016 (it starts 7785) | `si:118-126` | none | `GetItemCount(19016)` 1 | M | D1 | si-demitrian |
| DM5 | A full bag: no vessel and no message | `si:122-125` (on a store error nothing is sent) | none | | U (module defect 3, low; a full-bag set-up costs more than it shows) | | |
| DM6 | Option 2 (broadcast 9574 "Summon forth your cowardly master, fool! Let him face me!"): shown if 7786 is COMPLETE, 7787 not taken and no 19018 | `si:81-84` | none | the option is listed when 7786 reads complete | M | D2 | si-demitrian |
| DM7 | Option 2 select: page 6984 and Thunderaan 14435 at (-6255.0 1706.59 6.137), 30 min, unless one stands within 200 yd | `si:128-140` | none | page 6984 opens; `seen 14435` within 3 s | M | D2 | si-demitrian |
| DM8 | The 200 yd guard: a second select summons no second prince | `si:132` | none | after a second select no second `seen 14435` | M | D2 | si-demitrian |
| DM9 | The quest menu: 7786 offered, 7785 / 7786 / 7787 ended | the core | relations `w0507r:3312-3314, 9412` | 7786 is offered | E (core and rows, both modes) | equal | |

### 1.5 Prince Thunderaan, "TH" (`si:596-678`)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| TH1 | The turn-in of 7786 summons him (30 min) | the core runs `quest_end_scripts` | `quest_end_scripts` 7786 (`command` 10, 14435, 1800000) | | E (rows on both modes) | equal | |
| TH2 | Emerge 20568 on his first update | `si:648` | none | a wire cast 20568 by 14435 within 2 s of `seen` | M | D3 | si-demitrian |
| TH3 | The aggro yell (a literal string in the C++; broadcast 9572 holds the same words) | `si:637-641` | none | a yell from Prince Thunderaan | U (he is faction 35 in w0510: friendly, he cannot be fought on either mode; D4, open check 6.3) | D3 | |
| TH4 | Tendrils of Air 23009 at 8 s, then 12-20 s; its hit wipes the player's threat | `si:657`, `SpellHitTarget` (the threat wipe) | `ces` 9026003 (the threat wipe only) | | U (D4) | D3 | |
| TH5 | Tears of the Wind Seeker 23011 at 15 s, then 8-11 s | `si:665` | none | | U (D4) | D3 | |

### 1.6 The wind stones, "WS" (`si:142-276` and the gossip rows)

The gossip half is rows on both modes: menus 6540 / 6542 / 6543 with pages by condition (887 not disguised: 7744 / 7749 / 7754;
888 disguised: 7771 ...), options 654001-654005, 654201-654205, 654301-654305 gated on the Twilight Cultist Disguise aura 24746
(condition 888, the set of mantle 20406, cowl 20408 and robe 20407), the Medallion of Station aura 24748 (892) and the Ring of
Lordship aura 24782 (894), plus one crest (templar: 895-898 = 20416 / 20419 / 20418 / 20420), signet (duke: 354, 904-906 = 20432 /
20435 / 20433 / 20436) or scepter (royal: 911-914 = 20447 / 20449 / 20448 / 20450). The option's `gossip_scripts` cast the
trigger spell (24745 / 24747 / 24759 / 24757 / 24761, 24762 ..., 24785 ...), which triggers the summon spell (24744 ..., effect
86 ACTIVATE_OBJECT, misc 16 = MakeInert).

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| WS1 | The menus, pages, conditions and the trigger cast | the core | `gossip_menu`, `gossip_menu_option`, `gossip_scripts`, `conditions` 887-914 | the option list as the disguise and the crest are equipped | M | equal | si-windstones |
| WS2 | The activate goes to the GO's AI first | `se:4450-4458`, `si:176` | no AI: the switch runs MakeInert | | E (core read) | D5 | |
| WS3 | Lesser stone: the templar of the crest (24744 -> 15209, 24756 -> 15212, 24758 -> 15307, 24760 -> 15211; 24734 random) | `si:176-200` | none: the stone goes inert, nothing comes | `seen 15209` (the Fire crest) within 3 s of the select | M | D5 | si-windstones |
| WS4 | Wind Stone: the duke (24765 -> 15206, 24768 -> 15220, 24770 -> 15208, 24772 -> 15207) | `si:176-200` | none | `seen` the duke of the signet | M | D5 | si-windstones |
| WS5 | Greater stone: the royal (24786 -> 15203, 24788 -> 15204, 24789 -> 15205, 24790 -> 15305) | `si:176-200` | none | `seen` the royal of the scepter | M | D5 | si-windstones |
| WS6 | The summon spot: fixed for 180461 (-7927.48 1935.30 5.61), 180534 (-6998.52 1223.02 9.16), 180554 (-6716.82 1674.36 8.51); else the stone's own spot | `si:211-238` | none | a `.gps`-distance of the summon to the stone under 4 yd | M | D5 | si-windstones |
| WS7 | The summon: TIMED_OR_DEAD 60 s, pacified 7 s; 1.5 s faces the caster; 1.6 s says one of four (templar 10686 / 10694 / 10695 / 10696, duke 10801-10804, royal 10805 / 10806 / 10807 / 10810); 8 s attacks the caster (IMMUNE_TO_PLAYER off, loot recipient set) | `si:240-266` (lambdas on the summon's own event list: no dangling pointer) | none | a say from the summon within 1-4 s (any of the four, lesson c); no blow from it before 7 s; a blow naming One by 10 s | M | D5 | si-windstones |
| WS8 | The stone despawns after the summon (`Despawn()`) and comes back after its respawn (300 / 900 / 10800 s) | `si:268` | the stone stays, inert (MakeInert), until its respawn | `gone 180518` within 2 s (after `.gm off` and 2 s, lesson a) | M | D5 | si-windstones |
| WS9 | A stone not spawned: the hook returns true (nothing) | `si:208-209` | | | U (no player path reaches an unspawned stone) | | |
| WS10 | An unknown spell: an error log and false (the switch runs) | `si:203-205` | | | U (the gossip casts only known spells) | | |
| WS11 | The reagents are taken by the trigger spells | spell data | spell data | the crest's `GetItemCount` drops to 0 | M | equal | si-windstones |

### 1.7 Nelson and Solenor, "SO" (`si:278-594`)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| SO1 | Nelson's walk (movement 2) and reset home (-7724.21 1676.43 7.06) | `si:328-350` | the spawn's waypoints | | E (the walk is rows on both) | equal | |
| SO2 | The option "Show me your real face, demon.": shown if 7636 is incomplete, or a level 60 hunter holds 51636 | `si:545-556` | none (no gossip menu; npc_flags 1) | the option is listed after `.quest add 7636` | M | D6 | si-solenor |
| SO3 | The select: the gossip closes, he stops (idle, flags none); 5 s a laugh; 10 s he becomes Solenor 14530 at his spot | `si:355-370` (`UpdateEntry` at `si:367`), `si:557-565` | none | npcFlags 0 at sel+1; a laugh emote at 4-7 s; a `.npc info` entry 14530 at 11 s (or an entry change on the wire) | M | D6 | si-solenor |
| SO4 | Solenor: Soul Flame 23272 at 150 ms; Dreadful Fright 23275 every 10-15 s (only rooted, victim beyond 5 yd); Creeping Doom 23589 at 3-6 s then 15 s | `si:502`, `si:520`, `si:534` | none | a cast 23272 within 2 s of the change; a cast 23589 at 3-7 s | M | D6 | si-solenor |
| SO5 | A non-hunter (or another hunter) in his fight: The Cleaner 14503 comes, attacks all on the threat list, Solenor despawns | `si:391`, `DemonDespawn` `si:412-439` | none | `seen 14503`; `gone 14530` | M | D6 | si-solenor |
| SO6 | A threat list of two: the same end | `si:516` | none | | U (the non-hunter path ends first; one seat only) | D6 | |
| SO7 | Twenty minutes out of combat: the quiet despawn | `si:491` | none | | U (a 20 min wait; recorded) | D6 | |
| SO8 | Wing Clip (2974 / 14267 / 14268) on him: Crippling Clip 23279 and "%s is immobilized." (-1000650) | `si:445-455` | `ces` 9026012-9026014 on 14536 only (Nelson, not Solenor) | | U (a hunter's spell; no hunter seat; the census row is on the wrong entry, D7) | D7 | |
| SO9 | Frost Trap 13810 removes Soul Flame | `si:536-540` | none | | U (hunter only) | D6 | |
| SO10 | Creeping Doom 14761 passes its damage taken as threat to its owner | `si:569-594` | none | | U (a threat number the client cannot read) | D6 | |

### 1.8 The colossi, "CO" (`si:681-815`)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| CO1 | Their spawns belong to game event 65 "AQ War - Spawn of Crystals" (disabled) | | `game_event_creature` 112004-112006 event 65 | `.event start 65`, then `seen 15742` | M (GM-set, section 5) | equal | si-colossus |
| CO2 | The constructor sends the zone line: Zora -1000017 and Regal -1000016 (type 3), Ashi -1000009 (**type 0, a say**) | `si:700-712` | none | Ashi's line "Colossus of Ashi breaks free of its cocoon beneath Hive'Ashi." as a say at the spawn (unverified) | M | D8 | si-colossus |
| CO3 | Colossal Smash 26167 first at 60 s with "Colossus begins to cast Colossus Smash" and, 5 s later, "Colossus lets loose a massive attack"; then 10 s / 60 s alternating | `si:750-776` | none | the two emotes and a cast 26167 at 58-66 s after the pull | M | D8 | si-colossus |
| CO4 | Evade: auras and threat cleared, `MoveIdle`; no return home, no Reset (by design: the Nostalrius comment "must neither resume life if Evade, nor return to its starting point") | `si:740-748` | the core's evade (home and full health) | | U (a raid boss's evade; the rows must copy it: R1) | D8 | |
| CO5 | Death ORs its bit into `VAR_WE_HIVE_REWARD` (not saved) and forces the world events update: events 62 Ashi, 63 Regal, 64 Zora start | `si:779-800`, `he:1522-1539` | none | `.event info 62` (or `.event list`) shows 62 active after Ashi dies (unverified command output) | M | D8 | si-colossus |

### 1.9 Geologist Larksbane, "LA" (`si:819-1111`)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| LA1 | The reward of 8315: his giver and gossip flags off, three crystals summoned (180514 at (-6826.51 809.08 51.86) and (-6827.54 806.71 51.98), 210342 at (-6825.31 805.15 51.94)) | `si:854-880`, the hook `si:1103-1111` (`pQuestRewardedNPC`) | none | npcFlags 0 at rew+1; `seen 180514` and `seen 210342` | M | D9 | si-larksbane |
| LA2 | The show: 28 actions over 234 s of timers: say 10762 at 4 s; he uses the crystals; says 10829-10833, 10836 (exclaim), the emote 10837, says 10838-10852 | `si:880-1060` | none | the says in order (first words, unverified), each in its window | M | D9 | si-larksbane |
| LA3 | Baristolth 15180 (within 50 yd): emote 10853 and say 10854 | `si:1060-1080` | none | a say from Baristolth after 200 s | M | D9 | si-larksbane |
| LA4 | The crystals deleted and the flags restored (case 28) | `si:1080-1095` | none | `gone 180514`; npcFlags 3 at the end | M | D9 | si-larksbane |
| LA5 | A reset mid-show clears the list: the crystals stay (orphans) | `si:845-853` | none | | U (module defect 6; recorded) | | |
| LA6 | The hook returns false for other quests | `si:1105` | | | E (read) | | |

### 1.10 Emissary Roman'khan, "RK" (`si:1113-1269`)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| RK1 | He comes from the Glyphs of Calling: event 9208 summons the three overlords (Xil'xix 15286, Aluntir 15288, Arakis 15290) and adds them to map event 9208; `generic_scripts` 920802 summons him at (-7307.85 838.67 1.64) | the core | `event_scripts` 9208, `generic_scripts` 920801-920802 | three "dies." lines, then `seen 14862` | M (rows, both modes) | equal | si-romankhan |
| RK2 | Reset: mana 0, no mana regen; regen on aggro | `si:1139-1150` | none | `UnitMana('target')` 0 before the pull | M | D10 | si-romankhan |
| RK3 | Wilt 23772 at 3-5 s | `si:1211` | none | a cast 23772 at 2-6 s | M | D10 | si-romankhan |
| RK4 | System Shock 23774 on a random player at 8-12 s, then 6-10 s | `si:1197` | none | a cast 23774 at 7-13 s | M | D10 | si-romankhan |
| RK5 | Suffering of Sanity 23773 each second at full mana | `si:1223` | none | | U (full mana needs dead players: +2% each, 50 deaths; a lab cannot) | D10 | |
| RK6 | The hit list (60 guids): sets them in combat each second; each dead one gives +2% mana | `si:1240-1255` | none | | U (as RK5) | D10 | |

### 1.11 Vam, "VM" (`si:2442-2526`)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| VM1 | Berserker Charge 26561 at 15-27 s, then 8-16 s | `si:2493` | none | | U (no spawn and no summoner: `creature`, every script table and the module name 15547 nowhere) | D11 | |
| VM2 | Impale 28783 at 8-20 s, then 15-25 s | `si:2505` | none | | U (as VM1) | D11 | |
| VM3 | Enrage 34624 after 240 s: **spell 34624 is not in `spell_template`** | `si:2448`, `si:2515` | none | | U (as VM1; module defect 9) | D11 | |

### 1.12 The Crystalline Tear and Anachronos, "AN" (`si:1271-2251`)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| AN1 | The Tear is the quest giver of 8519 and ender of 8305 | the core | `gameobject_questrelation` 180633 / 8519, `gameobject_involvedrelation` 180633 / 8305 | 8519 offered after 8305 is turned in | E (rows, both modes) | equal | si-tear (a step) |
| AN2 | The accept of 8519: if no Anachronos within 180 yd, the player summons 15381 at the Tear (CORPSE_DESPAWN) and the scene begins | `si:2228-2251` | none (the accept is silent) | `seen 15381` within 3 s of the accept | M | D12 | si-tear |
| AN3 | A second accept while he stands there: nothing | `si:2234` | | | U (one seat; recorded) | | |
| AN4 | The scene's dragons and Fandral: 15382, 15380, 15379, 15378 around (-8031 1534 2.6) with the intro lines -1000753 ... | `si:1822-1871` | none | `seen 15382`; Anachronos's first say "We must act quickly or shall be lost!" (unverified) | M | D12 | si-tear |
| AN5 | Stage 2 opens the gates if closed (176146 / 176147 / 176148 within 200 yd), stages 32, 33, 35 close them | `SetupAQGate` `si:1507`, calls `si:1828`, `si:1970`, `si:1777` | none | a GO state change of 176146 (wire) | M | D12 | si-tear |
| AN6 | The battle: 20 Kaldorei infantry 15423 (faction 1608), 6 wasps 15414, 6 drones 15421, 6 tanks 15422, 3 Anubisath Conquerors 15424 (faction 14) around (-8096.54 1525.84) | `si:1640-1680` | none | `seen 15423` and `seen 15424` | M | D12 | si-tear |
| AN7 | The dragons' spells (Wake 25145, Vengeance 25149, Molten Rain 25150), Time Stop 25158, the seal spells 25166 / 25159 / 25167, Shatter Hammer 25182; the transforms 25105-25108 (25108 noted "removed" but cast) | `si:1685-1739`, `si:1892-2087`, `si:2142`, `si:2200` | none | casts 25158 and 25159 by 15381 | M | D12 | si-tear |
| AN8 | Stage 50: `GroupEventHappens(8519)` for the player | `si:2181` | none | `.quest status 8519` "[COMPLETE]" after the scene (lesson b) | M | D12 | si-tear |
| AN9 | The end: stage 54 ForcedDespawn 5 s and flight; the epilogue `AQ_RESET` | `si:2200-2208`, `si:1777` | none | `gone 15381` by the end mark | M | D12 | si-tear |
| AN10 | His death or an abort: all summons removed, gates closed quietly, invisible, despawn after 15 min | `si:1478-1505` | none | | U (he is faction 35; a lab cannot kill him; recorded) | D12 | |
| AN11 | `JustSummoned` makes Anachronos himself `MoveChase` each infantry | `si:1665` | | | U (module defect 2; seen as Anachronos running to the battle) | | |
| AN12 | The raw `GameObject*` gate pointers kept across stages | `si:1436-1438` | | | U (module defect 1) | | |

### 1.13 The Scarab Gong, "GG" (`si:2253-2440`) and the war effort, "WE" (core)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| WE1 | The gong is spawned only in game event 85 (disabled), which the core's war effort starts at stage GONG_WAIT | `he:1166-1300` | `game_event_gameobject` 49451 / 85 | `.wareffort setstage 7` (GM, SEC_DEVELOPER), then `seen 180717` | M (GM-set, both modes) | equal | si-gong |
| GG1 | The hello: the quest menu of the GO | `si:2411-2420` | the core's GO quest menu (questrelation 180717 / 8743) | the quest frame of 8743 | M | equal | si-gong |
| GG2 | The turn-in of 8743 adds 1 to `VAR_WE_GONG_BANG_TIMES`; only the first ringer (count 0) begins the opening | `si:2422-2438` (count `si:2427-2430`) | none | `.wareffort info` before and after (unverified output) | M | D13 | si-gong |
| GG3 | The opening: aborts any Anachronos, world text -1000007 with the ringer's name; roots 176147 open + sound 7114; 5 s runes 176148 + 7116; 8 s barrier 176146 + 7115 | `BeginAQOpeningEvent` `si:2354-2392`, the stages `si:2290-2340` | none | the world text "..., Champion of the Bronze Dragonflight, has rung the Scarab Gong..." (unverified); three GO state changes at 0-2 s, 5-7 s, 13-15 s | M | D13 | si-gong |
| GG4 | 10 s later: `VAR_WE_GONG_TIME` set, the war effort moves to GONG_RUNG (event 83 stopped, a world text, `BeginWar`) | `si:2346`, `he:1166-1300` | none | `.wareffort info` stage 8 (unverified) | M | D13 | si-gong |
| GG5 | Missing gates: the opening returns silently, the counter is already up | `si:2364-2365` | | | U (module defect 4) | | |
| GG6 | `ResetAQGates` is never reached | `si:2394` | | | U (module defect 7, dead code) | | |
| WE2 | The later stages (BATTLE ... COMPLETE) and the war effort counters | the core | | | U (core, not the module; a server-wide state for days) | | |

### 1.14 Field Duty Alliance, "FA" (part 2: `field_duty_alliance/`, 1640 lines)

Files and keys: `fad` = `defines.h` (entries, the 30 spots, quest 8507, the texts -1250900 ... -1250909, the four states);
`ja` / `jah` = `npc_janela_stouthammer.cpp` (244) / `.h` (51); `ba` / `bah` = `npc_captain_blackanvil` (111 / 32); `nz` / `nzh` =
`npc_arcanist_nozzlespring` (58 / 29); `hz` / `hzh` = `npc_hivezora_abomination` (163 / 44); `tfa` / `tfah` =
`trigger_field_duty_alliance` (733 / 97). Each file defines the `RegisterScript()` that `RegisterScripts_Silithus` calls
(`ja:234-242`, `ba:101-109`, `nz:50-56`, `hz:155-161`, `tfa:725-731`): none is dead. `AbilityTimer(spell, min, max[, first])`
is the core's cooldown helper (min-max between casts, `first` the delay before the first).

The flow: quest 8507 "Field Duty" (`RequiredRaces` 589, Alliance; given and ended by Windcaller Kaldon 15540 at Cenarion Hold,
it wants the Signed Field Duty Papers 20810) is the gate of Janela's option. Captain Blackanvil gives and ends 8508 "Field Duty
Papers" (repeatable: Prepared Field Duty Papers 23024 for 20810). The event is a defense show at the Ironforge Brigade post
(-7172 1395 2.8) by Hive'Zora, run by the trigger 2509000 (guid 2582815 at (-7182.17 1406.58 2.38)). Its cast: Janela 42914,
Nozzlespring 42915, Sergeant Carnes 15903 (42749), 3 + 1 footmen 15442 and 7 + 1 riflemen 15441 (42904-42913, 2582816-2582817),
and the DB Blackanvil 166513 at (-7168.18 1389.3 2.92), respawn 25 s. Texts: `script_texts` -1250900 ... -1250909; the gossip
lines are `npc_text` / `broadcast_text` 2593001-2593005 (they exist: the rows can use them).

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| FA1 | Janela's hello: with any status of 8507 the option "I'm reporting for Field Duty. I need someone to sign my papers." (2593001) on her page (`GetGossipTextId`: menu 6623, page 7874) | `ja:175-203` | menu 6623, page 7874, no option | the option listed after `.quest add 8507` | M | D14 | si-fieldduty-a |
| FA2 | Its select: page 2593002 "Is that so? We're expecting an attack..." with "I'm ready. (Start Event)" (2593003) | `ja:218-223` | none | the page's first words, the option | M | D14 | si-fieldduty-a |
| FA3 | "I'm ready": the gossip closes, the trigger starts; Janela loses her gossip flag | `ja:225-230`, `tfa:238-241`, `tfa:435-446` | none | the frame closes; Janela's npcFlags lose 1 at sel+1 | M | D14 | si-fieldduty-a |
| FA4 | The Hive'Zora Abomination 15449 is summoned at (-7241.50 1503.58 -6.57) (DEAD_DESPAWN), immune | `tfa:203-218`, `hz:136-142` | none | `seen 15449` within 1 s | M | D14 | si-fieldduty-a |
| FA5 | The dialog by 0.4 s pulses: 3 s Janela "Wait! It appears our lookout has spotted something." and a point; 7 s "Soldier, call Captain Blackanvil at once!"; 10 s the nearest footman runs to (-7161.42 1380.78) and a second Blackanvil is summoned at (-7163.36 1379.96 2.92) (the old one first `DisappearAndDie`s); 14 s the footman "Captain! Lieutenant Stouthammer requests your presence!..."; 16 s Janela yells "Look alive, lads!..." and the abomination runs its 5 points; 18 s Blackanvil "This better be important!", the troops form on 12 slots; 28 s "Looks like it's going to be one of those days."; 32 s he steps forward; 34.5 s yell "Stand ready!"; 37.5 s yell "Footmen, make a line!" (the abomination attackable, the footmen engage); 40.5 s Blackanvil engages; 42.5 s yell "Open fire!" (all engage); 47.5 s the fight state | `tfa:433-716` | none | each line in its window (+-1.5 s; first words, unverified); `seen 15440` (the summon) at 9-12 s | M | D14 | si-fieldduty-a |
| FA6 | A stalled stage (a speaker dead or missing) resets the event after 60 s (`m_eventForceResetTimer`) | `tfa:262-266` | none | | U (needs a guard killed first; the same reset function as FA11) | D14 | |
| FA7 | The fight: each idle guard is pushed onto the abomination every pulse while it and Blackanvil live | `tfa:361-412` | none | | E (read; seen as FA8) | D14 | |
| FA8 | The abomination's death (or Blackanvil's) ends the fight: 3 s later it is removed, the state is FINISHED | `tfa:413-430` | none | one "Hive'Zora Abomination dies." line (FALLBACK `.die` on it after 120 s, counted) | M | D14 | si-fieldduty-a |
| FA9 | The end: all walk home (Janela, Nozzlespring, Carnes, the troops); 4 s Blackanvil walks to (-7168.18 1389.30 2.92); 10 s later he gets the gossip and quest giver flags | `tfa:268-346` | none | a place read of Janela near her spawn (`.gps` distance under 3 yd by 15 s); the summoned Blackanvil's npcFlags 3 by 20 s | M | D14 | si-fieldduty-a |
| FA10 | Blackanvil's hello: as a quest giver, the quest menu on page 2593004 "So ye helped us fend off that attack, eh? Don't think I'm impressed."; else his default page | `ba:78-94` | the core's quest menu on the default page | the page's first words with 8508 listed | M | D15 | si-fieldduty-a |
| FA11 | 180 s after the end the event resets: the summoned Blackanvil and the abomination `DisappearAndDie`, Janela walks home and gets her gossip flag back | `tfa:347-358`, `tfa:116-170`, `ja:157-168` | none | `gone 15440` (the summon) at 180-185 s; Janela's option back on a hello | M | D14 | si-fieldduty-a |
| FA12 | Janela's hello in the FINISHED state: page 2593005 "Thanks for the assist..." | `ja:188-192` | none | the page's first words after the fight | M | D14 | si-fieldduty-a |
| FA13 | Janela: Crusader Strike 14518 (7.5-15 s), Divine Shield 13874 at 15 % health (60-120 s), Holy Light 25263 (5-10 s) on herself or Blackanvil under 50 % or the lowest friend in 40 yd | `ja:71-155`, `jah:22-26` | none | a cast 14518 by Janela in the fight | M (Crusader Strike); U (the health-gated two) | D16 | si-fieldduty-a |
| FA14 | Blackanvil: Mortal Strike 16856 (4-10 s), Thunder Clap 15548 (10-15 s) | `ba:32-71`, `bah:13-15` | none | a cast 16856 by 15440 in the fight | M | D16 | si-fieldduty-a |
| FA15 | Nozzlespring: Fireball 13375 on every global cooldown (1.5 s) | `nz:16-43`, `nzh:15-16` | none | casts 13375 by 15444 in the fight | M | D16 | si-fieldduty-a |
| FA16 | The abomination: Abomination Spit 25262, Enveloping Winds 23103 (a random foe in 30 yd), Poison Cloud 25198 (10-20 s each), Wings of Despair 25260 (30-45 s); an evade or a combat stop makes it vanish | `hz:21-125`, `hzh:18-22` | none | a cast 25262 or 25198 by 15449 | M | D16 | si-fieldduty-a |
| FA17 | 8508 at Blackanvil: 23024 for 20810 | the core | `creature_questrelation` / `involvedrelation` 15440 / 8508 | the turn-in gives 20810 | E (rows on both modes) | equal | |
| FA18 | Janela's hello never prepares the quest menu: her quest ends 8780 "Armor Kits for the Field" and 8781 "Arms for the Field" (`creature_involvedrelation` 15443) cannot be turned in on a C++ world | `ja:175-203` | rows: the core's gossip lists them | | U (module defect 12; recorded) | D17 | |
| FA19 | `EventReset` removes `UNIT_FLAG_SPAWNING` (0x2) from the NPC flags, where 0x2 is `UNIT_NPC_FLAG_QUESTGIVER`; the abomination's `BecomeImmune` / `BecomeAttackable` write unit flags into its NPC flags too | `ja:167`, `hz:128-142`, `UnitDefines.h:406, 430` | | | U (module defect 13; seen on a run as Janela's npcFlags 1 after FA11, recorded) | | |
| FA20 | The DB Blackanvil 166513 is made to `DisappearAndDie` at the start and respawns 25 s later at his spot, which is also the summon's end spot: two Blackanvils stand there until the reset | `tfa:182-200`, `tfa:331` | | | U (module defect 14; recorded: the card notes the count of 15440 seen) | | |

### 1.15 Field Duty Horde, "FH" (part 3: `field_duty_horde/`, 980 lines)

Files and keys: `fhd` = `defines.h` (30: the entries 15612, 15613, 15615, 15620, the spots, quests 8731 and 8732); `kr` =
`npc_krug_skullsplit.h` (360); `hk` = `npc_hiveregal_hunterkiller.h` (178); `mk` = `npc_merok_longstride.h` (203); `sha` =
`npc_shadow_priestess_shai.h` (105); `gr` = `npc_orgrimmar_legion_grunt.h` (104). Each file defines the `register_script()` that
`RegisterScripts_Silithus` calls (`silithus.h:28-32`): none is dead. The camp has no trigger: Krug runs the event himself.

The flow: quest 8731 "Field Duty" (`RequiredRaces` 434, Horde; given and ended by Windcaller Kaldon 15540, it wants the Signed
Field Duty Papers 20810) is the gate of Krug's option. Krug Skullsplit 15612 gives and ends 8732 "Field Duty Papers" (repeatable:
23024 for 20810; `PrevQuestId` -8731 in the base, 0 since w0507). The camp of the Orgrimmar Legion is by Hive'Regal: Krug 46167 at
(-7547.94 718.82 -16.29), Merok Longstride 15613 (46168, ends 8786 and 8787, menu 6926 on page 8215), Shadow Priestess Shai 15615
(46170, ends 8785), four Orgrimmar Legion Grunts 15616 (42733-42736, a line at y 725, respawn 600 s). The Hive'Regal Hunter-Killer
15620 has no spawn: Krug summons it. Krug's lines are `script_texts` -1780131 ... -1780139, say or yell in Orcish (language 1);
-1780140 ... -1780142 (an Alliance welcome in Common) are used by nothing in the module.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| FH1 | Krug's hello: with 8731 incomplete and the event not started, "Continue." on his default page and no quest list; after a win (FH12) the quest list; any other case the page alone | `kr:302-325` | menu 0, the default page with the core's quest list (8732 offered) | "Continue." listed, 8732 not listed | M | D18 | si-fieldduty-h |
| FH2 | "Continue." -> "Very well, let's go!" on the same page | `kr:329-333` | none | the option | M | D18 | si-fieldduty-h |
| FH3 | "Very well, let's go!": the gossip closes; Krug says "Lok'tar Ogar!", summons the Hunter-Killer 15620 at (-7765 536 -43) (faction 35, despawn after 450 s out of combat) and loses the quest giver flag | `kr:89-120`, `kr:335-340`, `fhd:18` | none | the frame closes; the line within 1 s; Krug's npcFlags 1 at sel+1 | M | D18 | si-fieldduty-h |
| FH4 | Krug's speech by 10 s steps: 10 s "Get into the ranks!..."; 20 s "Our scouts have reported..."; 30 s "Be ready! If I am to sign those papers..."; 40 s the emote "Krug suddenly halts..."; 46.5 s "Look! Something's coming!"; 47.5 s "Shai, Merok! To my side!" and both walk to (-7542.45 720.16) / (-7553.46 720.92); 53.5 s yell "Strength and Honor!" | `kr:194-254`, `fhd:19-22` | none | each line in its window (+-1.5 s; first words, unverified) | M | D18 | si-fieldduty-h |
| FH5 | The Hunter-Killer walks 16 points (337 yd; the step timer assumes 7.5 yd/s, about 45 s) while friendly, then turns faction 14, attacks Krug within 50 yd and makes the camp its home | `hk:18-37`, `hk:45`, `hk:85-114` | none (no spawn, no summon) | `seen 15620` by 60 s; it can be attacked (`UnitCanAttack`) by 65 s | M | D19 | si-fieldduty-h |
| FH6 | The grunts see it within 100 yd while it is friendly and take the ready stance, then attack when it turns hostile | `gr:36-86` | none | | E (the stance; the attack is seen as FH9) | D20 | |
| FH7 | Merok joins Krug's or Shai's target or the Hunter-Killer within 60 yd; Shai the Hunter-Killer within 100 yd | `mk:34-73`, `sha:30-52` | none | | E (seen as FH9) | D20 | |
| FH8 | The Hunter-Killer's spells: Thunderclap 15588 (17 s, then 20 s), Cleave 11427 (4-8 s, then 5-12 s), Fear 25815 on its victim (5-10 s, then 58-63 s), Charge 25821 only on a player 5-30 yd away on its threat list (15-20 s, then 30-35 s) | `hk:57-64`, `hk:116-161` | none | a cast 11427 or 15588 by 15620 | M; U (Charge: the card does not fight) | D20 | si-fieldduty-h |
| FH9 | The camp's spells: Krug Mortal Strike 16856 (5-8 s), Thunder Clap 15548 (10-15 s); Merok Lightning Shield 15507 when it is gone, Flame Shock 15616 (first at 3 s, then 12-15 s), Healing Wave 15982 under 80 % (himself, Krug, Shai, then the lowest friend in 60 yd; 2-6 s); Shai Shadow Word: Pain 17146 when missing, Mind Blast 17194 (first at 2 s, then 6-10 s) | `kr:21-23`, `kr:273-299`, `mk:14-18`, `mk:89-185`, `sha:14-18`, `sha:54-86` | none | casts 16856 by 15612, 17194 by 15615, 15507 by 15613 in the fight | M; U (Healing Wave: health-gated) | D20 | si-fieldduty-h |
| FH10 | The Hunter-Killer's death wins the event: Krug gets the quest giver flag back; the state stays COMPLETE for 30 min | `kr:122-129`, `kr:156-162` | none | one "Hive'Regal Hunter-Killer dies." line (FALLBACK `.die` on it at 120 s after it turns hostile, counted); Krug's npcFlags 3 by 2 s after | M | D18 | si-fieldduty-h |
| FH11 | 3 s after the death each grunt that fought it leaves the stance and yells "FOR THE HORDE!" (Orcish) | `gr:47-65` | none | the yell (one to four) at 2-6 s after the death line | M | D20 | si-fieldduty-h |
| FH12 | Krug's hello after the win (8731 incomplete): his page with the quest list, 8732 offered | `kr:315-321` | the same list, but always | 8732 listed | M | D18 | si-fieldduty-h |
| FH13 | 8732 at Krug: 23024 for 20810 | the core | `creature_questrelation` / `involvedrelation` 15612 / 8732 | the turn-in gives 20810 | E (rows on both modes) | equal | |
| FH14 | The reset: 30 min after the win, or as soon as the Hunter-Killer is gone before its death (450 s out of combat), Krug removes it and Merok and Shai walk home | `kr:68-87`, `kr:164-170`, `kr:184-192`, `kr:256-271` | none | | U (30 min; the failed path needs the Hunter-Killer to leave alive) | D18 | |
| FH15 | Krug's death resets the event | `kr:172-175` | none | | U (needs Krug killed) | D18 | |
| FH16 | Merok's and Shai's quest ends (8786, 8787; 8785): no gossip hook, the core's menus on both modes | `mk:190-201`, `sha:91-102` | menu 6926 on page 8215 (Merok); the default page (Shai) | | E (equal on both modes) | equal | |
| FH17 | A failed run leaves Krug without the quest giver flag: the start removes it, the reset's `SetFlag` is commented out | `kr:86`, `kr:118` | | | U (module defect 17; recorded) | | |
| FH18 | An accepted 8732 can be turned in only in the 30 min after a win: outside it Krug's hello shows no quest list to anyone | `kr:302-325` | rows: always | | U (module defect 18; recorded) | D21 | |
| FH19 | Dead code: Krug's `m_uiMoveTimer`, `InitTimer`, `m_bAlreadyMoved`, `SAY_LINE_9`; `SetRespawnDelay(460)` on a summon; the Hunter-Killer's step timer from the walk speed | `kr:33`, `kr:45-50`, `kr:110`, `hk:106` | | | U (module defect 19; nothing to see) | | |

### 1.16 Parity differences (D)

| D | Rows | What a rows world does today | Verdict |
|---|---|---|---|
| D1 | Demitrian has no gossip menu | the quest menu only: no vessel, so 7785 cannot start and **the Thunderfury chain cannot begin** | rows wrong (R1) |
| D2 | no option 2 | Thunderaan comes only by the turn-in of 7786 (TH1), not by the option | rows wrong (R1) |
| D3 | Thunderaan's EventAI has the threat wipe only | no emerge, no yell, no Tendrils, no Tears | rows wrong (R1) |
| D4 | faction 35 in w0510 (91 in the base) | he is friendly on both modes: no fight at all | world defect, both modes (decision 2) |
| D5 | the stones have no AI | the select takes the reagents, the stone goes inert, **nothing is summoned** | rows wrong (R1) |
| D6 | Nelson has only the census Wing Clip rows; Solenor none | no option, no transform, no Solenor, so **7636's Solenor head cannot drop** | rows wrong (R1) |
| D7 | the census Wing Clip rows sit on 14536 | in C++ the answer works on Nelson and Solenor (one AI after UpdateEntry); rows: Nelson only | rows wrong (R1: put them on 14530) |
| D8 | the colossi have no AI | no spawn line, no Colossal Smash, no hive bit, so events 62-64 never start | rows wrong (R1) |
| D9 | Larksbane has no hook | the turn-in of 8315 is plain: no crystals, no show | rows wrong (R1) |
| D10 | Roman'khan has no AI | a plain melee mob with full mana | rows wrong (R1) |
| D11 | Vam has no AI and no spawn | nothing on either mode | equal (dead content; decision 4) |
| D12 | the Tear and Anachronos have no AI | the accept of 8519 is silent and **8519 can never complete** (SpecialFlags 2), so 8555 and the scepter chain stop | rows wrong (R1) |
| D13 | the gong has no AI | the turn-in gives the crystal 21176 but the gates never open and the war effort never leaves GONG_WAIT | rows wrong (R1) |
| D14 | Janela, Blackanvil, Nozzlespring, the abomination and the trigger have no AI | Janela shows page 7874 with no option: no event at all | rows wrong (R1) |
| D15 | Blackanvil's hello | the quest menu on his default page, not 2593004 | rows wrong (R1, small) |
| D16 | no spells | the post's NPCs melee only | rows wrong (R1) |
| D17 | Janela's quest ends | rows list 8780 / 8781; C++ hides them | module wrong (defect 12): R1 keeps the quests listed (decision 6) |
| D18 | Krug has no AI (menu 0, no hooks) | his default page with 8732 offered to anyone: no event, the papers ungated | rows wrong (R1) |
| D19 | the Hunter-Killer has no spawn and no summoner | nothing comes | rows wrong (R1) |
| D20 | no spells, no assist, no cheer at the camp | Krug, Merok, Shai and the grunts melee only, each on its own | rows wrong (R1) |
| D21 | Krug's quest list | rows list 8732 always; C++ only in the 30 min after a win (defect 18) | rows wrong (R1 copies the gate, decision 7) |

### 1.17 Under the loaded module (what the rows do on a C++ world)

- The census EventAI rows of 14435 and 14536 (`ces`) are idle under the module: the registered `script_name` wins.
- The wind stone gossip rows (WS1, WS11) run on both modes: they are what leads into the C++ hook.
- `quest_end_scripts` 7786 summons Thunderaan on both modes, besides the C++ option 2; the script has no 200 yd guard, so a turn-in
  next to an option-called prince makes two (recorded, not expect-failed).
- Event 9208 (the Calling's overlords and Roman'khan) runs on both modes; only Roman'khan's AI differs.
- The game events 65, 83, 85 and the war effort stages are core: the same on both modes.
- Field Duty: the quest relations (8507 at 15540, 8508 at 15440, 8780 / 8781 at 15443) are rows on both modes; under the module
  Janela's hello hides 8780 / 8781 (FA18) and Blackanvil's hello shows 8508 only while the summoned one has the flag (FA10).
- Field Duty Horde: 8731 at 15540, 8732 at 15612, 8785 at 15615, 8786 / 8787 at 15613 are rows on both modes; under the module
  Krug's hello lists 8732 only in the 30 min after a win (FH1, FH12); Merok's and Shai's menus are the core's (FH16).

## 2. Existing cards (read)

Grep of the flat cards (`Claude outputs/karty/test/*.toml`) and `test-cases/**` on fork tc/cards-new-way for every name and entry
of section 1.1 and "Silithus": the hits are only the Ahn'Qiraj raid cards that `.go` through Silithus to the instance portal
(a24, a24b, a24bp, a24p, a24e1-a24e6, a24ed1-a24ed6, a29, a29-d6, a29f, a29w1-huhuran, a29w1c-huhuran, ar20, b294p3, b294p9,
b294p9c, b294pc3, b294pc9, b294pc9c, b72, zoom-proof). None reads a module mechanic. **Keep all** (other subjects; no overlap).
The Stave quest 7636's other demons are covered by Burning Steppes (bp-klinfran) and Winterspring (Artorius): their rows packages
are the model for SO, not an overlap. No `si-` card exists: the prefix is free (`sl-` and `sv-` are taken).

## 3. Gap classes (every U line)

- **Dead content:** VM1-VM3 (Vam has no spawn).
- **A lab cannot reach:** RK5, RK6 (50 player deaths), SO6 (two seats in one fight), AN3 (a second accepting player), AN10
  (killing a faction 35 dragon), WE2 (days of war effort).
- **A world defect blocks it:** TH3-TH5 (Thunderaan is friendly; decision 2 lifts it).
- **A hunter's tool:** SO8, SO9 (no hunter seat; the non-hunter path is played).
- **Module defects recorded, not measured:** DM5, LA5, AN11, AN12, GG5, GG6.
- **A raid evade:** CO4 (R1 copies it; no lab pull holds a 3.3 M hp colossus to evade on cue).
- **Unreachable by design:** WS9, WS10, SO10 (a threat number), SO7 (a 20 min idle wait).
- **Log reads:** W1.
- **Field Duty Alliance:** FA6 (a stalled stage), FA7 (read), FA13 in part (the health-gated heals), FA18-FA20 (module defects 12-14).
- **Field Duty Horde:** FH6, FH7 (read, seen as FH9), FH8 and FH9 in part (Charge, Healing Wave), FH14, FH15 (the reset and
  Krug's death), FH17-FH19 (module defects 17-19).

## 4. Party

One player per card, GM only for the Setup and the reads. The Calling (8315) and the colossi are raid content: a lab character
in god mode with a named FALLBACK `.aoedamage` stands for the raid.

### 4.1 Character and faction

- **One** (the level 60 Human Paladin, Alliance) plays every card of part 1: every quest of section 1.1 has `RequiredRaces` 0,
  Cenarion Hold and the Brood of Nozdormu are of no side, and the colossi and the stones are hostile to all.
- si-solenor plays the non-hunter's path like bp-klinfran (7636 is Hunter only: `.quest add 7636` as a premise, the option shows
  on "7636 incomplete").
- **si-fieldduty-a plays One**: 8507 is Alliance only (`RequiredRaces` 589), the Ironforge Brigade is faction 1611 (Alliance).
- **si-fieldduty-h plays Orko** (the Horde lead): 8731 is Horde only (`RequiredRaces` 434), the Orgrimmar Legion is faction 1612
  (Horde), and Krug's lines are Orcish (language 1): One would be attacked by the camp and read gibberish.

## 5. Card plan

| Card | Folder | Lead | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|---|
| si-demitrian | `Thunderfury` | One | i1 / i2 / w2 | i3 / w1 | Setup; Hello; Story; Vessel; Ready; Call; Guard | W2, DM1-DM4, DM6-DM8, TH2 | about 3 min |
| si-windstones | `Wind-Stones` | One | i1 / i2 / w2 | i3 / w1 | Setup; Disguise; Templar; Duke; Royal | W2, WS1, WS3-WS8, WS11 | about 6 min |
| si-solenor | `Solenor` | One | i1 / i2 / w2 | i3 / w1 | Setup; Option; Unmask; Spells; Cleaner | W2, SO2-SO5 | about 2 min |
| si-colossus | `Colossi` | One | i1 / i2 / w2 | i3 / w1 | Setup (event 65 started); Spawn; Smash; Death; Restore | W2, CO1-CO3, CO5 | about 4 min |
| si-larksbane | `The-Calling` | One | i1 / i2 / w2 | i3 / w1 | Setup; Turn-in; Show; Baristolth; End | W2, LA1-LA4 | about 5 min |
| si-romankhan | `The-Calling` | One | i1 / i2 / w2 | i3 / w1 | Setup; Glyphs; Overlords; Emissary; Spells | W2, RK1-RK4 | about 3 min |
| si-tear | `Eternal-Board` | One | i1 / i2 / w2 | i3 / w1 | Setup; Memories; Accept; Scene; Battle; Seal; Complete | W2, AN1, AN2, AN4-AN9 | about 6 min |
| si-fieldduty-a | `Field-Duty-Alliance` | One | i1 / i2 / w2 | i3 / w1 | Setup; Report; Ready; Dialog; Fight; End; Blackanvil; Thanks; Reset | W2, FA1-FA5, FA8-FA16 | about 7 min |
| si-fieldduty-h | `Field-Duty-Horde` | Orko | i1 / i2 / w2 | i3 / w1 | Setup; Hello; Continue; Go; Speech; Hunter; Fight; Cheer; Papers | W2, FH1-FH5, FH8-FH12 | about 4 min |
| si-gong | `Scarab-Gong` | One | i1 only | i3 only | Setup (stage 7 by GM); Ring; Opening; War; Restore | W2, WE1, GG1-GG4 | about 3 min |

One card per subject for both modes: no `-cpp` twin. Each card tells the modes apart by W2 in its Setup. Every check the rows do
not meet today carries a per-world `expect_fail` on i3 / w1 naming R1 (lifted when R1 is applied and its run is green). No check
reads a module defect of 8.2: those are recorded, not expect-failed. **si-gong changes a server-wide state** (the war effort stage
and the gong counter), so it runs on one world per mode (i1, i3) with a Restore step (decision 3).

Expected today: green on C++; on rows every M row past W2 is red and expect-failed by R1, except WS1, WS11, CO1, RK1, AN1, WE1 and
GG1, which are rows on both modes and green.

### 5.1 Card spec

Rules every card keeps (from the Westfall, Wetlands, Searing Gorge and Blackrock Spire rounds):
- Setup: `.gm on`, `.god on` (FALLBACK), one `.go xyz` hop to a clear spot, the AI read (`.npc aiinfo`, W2) and the quest premises
  by `.quest add` / `.quest status` (never `.quest complete` as a premise, lesson b); then `.gm off` and 2 s before any
  `seen` / `gone` check (lesson a).
- The judged part is a player's: walk, click, gossip select, accept, turn in. GM lines after the Setup are FALLBACKs, named and
  counted.
- Texts (gossip, quest, say, emote, world text) are quoted by their first words and marked unverified (lesson c).
- A forbid window that may stay silent gets a `.gps` probe first with `TargetUnit('player')` (lesson d, `gps_probe` in
  `test-cases/Blackrock-Spire/bs_cards.py`); windows close on the end mark.
- No `wait_for` on a line the rows may never produce (lesson e): every wait on a C++-only line is a fixed window.
- Kills are counted by "X dies." lines only; a wave or a camp gets a named FALLBACK `.aoedamage` with its count recorded.
- Timer windows: C++ timers +-1 s plus one wire frame; after R1, rows ticks are 1.25-1.35 s (lesson g).
- A return to home of a living unit is a place read, never `gone` / `seen`.

**si-demitrian** (Lead faction: One; neutral content, the quests have no race mask). Setup: `.go xyz -6152 1775 29.1` (inside
Cenarion Hold, 7 yd from Demitrian, among friendly guards); `.npc aiinfo` on him (W2); `.quest status 7785` "not taken";
`.additem 18563`. Hello: right-click him; the frame lists "What do you know of it?" (DM1, DM2). Story: select it and each next
option; record each page's first words and the next title (DM3). Vessel: the last select; `GetItemCount(19016)` 1 (DM4). Ready:
`.additem 17771 10`, `.additem 19017`, `.additem 18564`, `.quest add 7786`; `.quest status 7786` "[COMPLETE]" (lesson b); remove
the vessel (`.quest remove 7785` is not needed: 7785 not taken). Call: hello; the option "Summon forth your cowardly master..."
is listed (DM6); select; page 6984; `seen 14435` within 3 s and a cast 20568 by it within 2 s (DM7, TH2). Guard: hello and select
again within 30 s; a fixed 5 s window with no second `seen 14435` (DM8; forbid with a `.gps` probe first). Rows today: Hello
lists no option: Story, Vessel, Call and Guard "cannot judge" by their premise; expect_fail i3 / w1 on DM1, DM2 (R1). The prince
stays 30 min: the card ends with `.npc despawn` on him (FALLBACK, counted) so a rerun is clean.

**si-windstones** (Lead faction: One). Setup: `.go xyz -7935 1925 5.7` (the south-west camp by the Wind Stone 180461 and the
Lesser 180518 at 25 yd, the Greater 180466 at 30 yd); FALLBACK `.aoedamage` until no hostile is within 40 yd (record the count of
"dies." lines); `.additem 20406`, `20408`, `20407`, `20416`, `20422`, `20432`, `20451`, `20447`; W2 on the Wind Stone is not a unit:
W2 is read on a cultist's absence of a hook, so the card reads W2 by `.npc aiinfo` on the summoned templar (C++ only) and records
the world's mode from the run's world name. Disguise: equip the three robes; the aura 24746 on One; click the Lesser stone 180518:
the options of 654001-654005 listed (WS1). Templar: select the Fire option (24745); `seen 15209` within 3 s, its distance to the
stone under 4 yd (WS3, WS6); a say from it at 1-4 s (WS7); `gone 180518` within 3 s (WS8); `GetItemCount(20416)` 0 (WS11); no blow
from it before 7 s, then a blow naming One by 10 s; kill it (swing until a blow names it, FALLBACK `.damage`); one "dies." line.
Duke: equip the medallion 20422 (aura 24748), click the Wind Stone 180461; the duke of the signet 20432 is `seen` within 3 s at
(-7927.48 1935.30 5.61) (WS4, WS6). Royal: put on the ring 20451 (aura 24782), click the Greater stone 180466; the royal of the
scepter 20447 `seen` (WS5). Rows today: the selects take the reagents, nothing is seen: expect_fail i3 / w1 on WS3-WS8 (R1); the
stones' inert state lasts until their respawn (300 / 900 / 10800 s): a rows rerun needs `.gobject respawn`-like help or another
camp (lab question 7.2).

**si-solenor** (Lead faction: One; the non-hunter's path, as bp-klinfran). Setup: `.go xyz -7716 1680 7.1` (8 yd from Nelson's
spawn; he walks a loop: `.go creature 43224` as the FALLBACK hop); W2 on Nelson; `.quest add 7636`; `.quest status 7636` not
complete. Option: right-click Nelson; "Show me your real face, demon." listed (SO2). Unmask: select; npcFlags 0 at sel+1; a laugh
at 4-7 s; entry 14530 at 10-12 s (SO3). Spells: a cast 23272 within 2 s of the change, a cast 23589 at 3-7 s once he fights One
(SO4). Cleaner: One swings (a non-hunter): `seen 14503` within 3 s and `gone 14530` (SO5). Rows today: no option; expect_fail i3 /
w1 on SO2-SO5 (R1).

**si-colossus** (Lead faction: One; GM-set). Setup: `.go xyz -6560 975 0.4` (15 yd west of Ashi's spot, open sand); W2 is read
after the spawn. Spawn: `.wareffort setstage 9` (GM, BATTLE: the stage whose update enables and starts the crystals event 65; at
stages 0-8 the next events update stops a hand-started 65, and the lab saw the colossus go 57 s after its spawn, `he:1395-1470`);
Setup's premise is stage 0, which Restore sets back; `seen 15742` within 5 s and the say "Colossus of
Ashi breaks free..." (CO1, CO2). Smash: GM off, the pull is the colossus's aggro on One (its smash timer runs only with a victim,
`si:749-752`), the swing within 28 yd (its melee reach is beyond 9.9 yd); the emote "Colossus begins to cast Colossus Smash" at 58-62 s,
"lets loose a massive attack" 5 s later, a cast 26167 (CO3); god mode holds One. Death: FALLBACK `.die` on it (counted); one
"dies." line; `.event info 62` active; `.variable 30055 0` reads "value is 1" (or 9 over the restore value 8) (CO5). Restore:
`.variable 30055 8`, `.wareffort setstage 0`, `.event stop 62`. Rows (update 20261118290000): the smash pairs and the bit are
written; no say and no forced events update: expect_fail i3 / w1 on Spawn (CO2) and Death (event 62) (R1).

**si-larksbane** (Lead faction: One). Setup: `.go xyz -6820 812 51.6` (Cenarion Hold's tent, 6 yd from Larksbane, friendly
ground); W2 on him; `.quest add 8315`; `.additem 20465`; `.quest status 8315` "[COMPLETE]". Turn-in: right-click him, turn in
8315; npcFlags 0 at rew+1; `seen 180514` and `seen 210342` within 2 s (LA1). Show: a fixed 240 s window: his says in order
(first words; the first at 3-6 s) (LA2). Baristolth: a say from 15180 at 190-240 s (LA3). End: `gone 180514` and npcFlags 3 by
245 s (LA4). Rows today: a plain turn-in; expect_fail i3 / w1 on LA1-LA4 (R1).

**si-romankhan** (Lead faction: One). Setup: `.go xyz -7223 875 <floor>` (5 yd from the Bones of Grakkarond's spell focus 180505:
the Glyphs 24815 need focus 1346 and the core searches only 10 yd, `Spell.cpp:7426-7430`; the first hop at -7275 845 was 65 yd off
and the cast failed with 0x5e REQUIRES_SPELL_FOCUS on both modes);
FALLBACK `.aoedamage` on the silithid about (count recorded); `.additem 20464` (Glyphs of Calling). Glyphs: use the glyphs; the
three overlords `seen` (RK1). Overlords: FALLBACK `.aoedamage` (or `.die` on each) until three "dies." lines. Emissary: `seen
14862` (RK1); W2 on him; `UnitMana('target')` 0 (RK2). Spells: One pulls him; a cast 23772 at 2-6 s (RK3) and 23774 at 7-13 s
(RK4). End: FALLBACK `.die` on him. Rows today: RK2 reads full mana, no casts: expect_fail i3 / w1 on RK2-RK4 (R1).

**si-tear** (Lead faction: One; Brood of Nozdormu). Setup: `.go xyz -8020 1545 2.6` (8 yd from the Tear, by the Scarab Wall:
open ground, check aggro: open check 6.6); `.modify rep 910 3000` if One is below neutral (open check 6.5); `.quest add 8305`,
`.quest complete 8305` (an event quest its own start script completes as Anachronos gives it; `.quest add` runs no start script),
`.quest status 8305` "[COMPLETE]" as a premise. Memories: click the Tear, turn in 8305 (AN1). Accept: accept 8519 at the Tear;
`seen 15381` within 3 s (AN2); W2 on him. Scene: Anachronos's first say, `seen 15382` (AN4). Battle: `seen 15423`, `seen 15424`;
a state change of 176146 (AN5, AN6). Seal: casts 25158 and 25159 by 15381 (AN7). Complete: `.quest status 8519` "[COMPLETE]"
(AN8); `gone 15381` by the end mark (AN9). A fixed 360 s window (196 s of timers plus the moves). One stands aside on the Tear's
side: the battle (faction 14 conquerors) is 70 yd west; lesson h: nothing of One's must fight the scene. Rows today: the accept
is silent; expect_fail i3 / w1 on AN2, AN4-AN9 (R1).

**si-fieldduty-a** (Lead faction: One; Alliance content). Setup: `.go xyz -7174 1400 2.7` (inside the post among the friendly
Ironforge Brigade, 5 yd from Janela; the hive is 100 yd north-west: open check 6.6); W2 on Janela; `.quest add 8507`; `.quest
status 8507` (taken, not complete). Report: right-click Janela; the option "I'm reporting for Field Duty..." (FA1); select; the
page "Is that so?..." and "I'm ready. (Start Event)" (FA2). Ready: select; the frame closes; Janela's npcFlags lose the gossip bit
(FA3); `seen 15449` within 1 s (FA4). Dialog: the lines of FA5 in fixed windows from the select (no `wait_for`, lesson e);
`seen 15440` at 9-12 s; record how many 15440 are seen (FA20). Fight: One stands by Janela and does not swing (the guards
fight); casts 14518, 16856, 13375 and one of 25262 / 25198 in the fight (FA13-FA16); one "Hive'Zora Abomination dies." line (FA8);
FALLBACK `.die` on it if it lives at 120 s (counted). End: Janela back near her spawn by 15 s (a place read, FA9); the summoned
Blackanvil's npcFlags 3 by 20 s (FA9). Blackanvil: right-click him; page "So ye helped us fend off that attack..." with 8508
listed (FA10); `.additem 23024`, turn in 8508, `GetItemCount(20810)` 1 (FA17). Thanks: right-click Janela; page "Thanks for the
assist..." (FA12). Reset: a fixed window to 185 s after the quest giver flags: `gone 15440` (FA11), then Janela's option back on a
hello; record her npcFlags (FA19). Rows today: Report shows no option; every later step "cannot judge" by its premise;
expect_fail i3 / w1 on FA1 (R1).

**si-fieldduty-h** (Lead faction: Orko; Horde content). Setup: `.go xyz -7552 732 -16.4` (inside the camp among the friendly
Orgrimmar Legion, 14 yd from Krug, 25 yd from the Hunter-Killer's last point; open check 6.10); W2 on Krug; `.quest add 8731`;
`.quest status 8731` (taken, not complete). Hello: right-click Krug; "Continue." listed, 8732 not listed (FH1). Continue: select;
"Very well, let's go!" (FH2). Go: select; the frame closes; "Lok'tar Ogar!" within 1 s; Krug's npcFlags 1 (FH3). Speech: the
lines of FH4 in fixed windows from the select (no `wait_for`). Hunter: `seen 15620` by 60 s; `UnitCanAttack` on it true by 65 s
(FH5). Fight: Orko stays at the spot and does not swing (the camp fights); casts 16856, 17194, 15507 and one of 11427 / 15588 in
the fight (FH8, FH9); one "Hive'Regal Hunter-Killer dies." line (FH10); FALLBACK `.die` on it if it lives 120 s after it turned
hostile (counted). Cheer: a "FOR THE HORDE!" yell 2-6 s after the death (FH11); Krug's npcFlags 3 (FH10). Papers: right-click
Krug; 8732 listed (FH12); `.additem 23024`, accept and turn in 8732, `GetItemCount(20810)` 1 (FH13). Rows today: Hello shows 8732
and no "Continue."; every later step "cannot judge" by its premise; expect_fail i3 / w1 on FH1 (R1).

**si-gong** (Lead faction: One; GM-set, a server-wide state). Setup: `.go xyz -8060 1635 27` (8 yd from the gong on the
terrace); `.wareffort info` recorded (the stage before); `.wareffort setstage 7` (GONG_WAIT); `.gm off`, 2 s; `seen 180717`
(WE1). Ring: `.modify rep 910 3000` and `.additem 21175` BEFORE `.wareffort setstage 7` (the gong's "can be used" flag is written
as the client first sees it, `GameObject.cpp:1314-1334`; a standing set after the spawn left the click with nothing to do);
click the gong, accept and turn in 8743 (GG1). Opening: the world
text with One's name at 0-2 s; GO state changes of 176147 at 0-2 s, 176148 at 5-7 s, 176146 at 13-15 s (GG2, GG3). War:
`.wareffort info` stage 8 by 25 s (GG4). Restore: `.wareffort setstage <the recorded stage>` and the gong counter back to 0 by
`.wareffortset 30053 0` (SEC_ADMINISTRATOR; lab question 7.3). Rows today: the crystal 21176 is given and nothing opens:
expect_fail i3 on GG2-GG4 (R1).

## 6. Open checks (the lab, read-only)

1. W1: the world log of each world at boot: "[mod-zone-silithus] Silithus's scripts registered from the module" (i1, i2, w2) or
   "disabled by mod-zone-silithus.Enable" (i3, w1).
2. `SELECT entry, faction, ai_name, script_name FROM creature_template WHERE entry IN
   (14347,14435,14536,14530,14761,15740,15741,15742,15183,14862,15547,15381);` expected as section 1.1 (14435 faction 35).
3. Thunderaan's faction: `SELECT faction FROM creature_template WHERE entry=14435;` expected 35 (w0510); with
   `SELECT * FROM faction_template WHERE id IN (35,91);` 35 is friendly to all, so TH3-TH5 cannot be played (decision 2).
4. The stones: `SELECT guid, id, state, spawntimesecsmin FROM gameobject WHERE id IN
   (180456,180461,180466,180518,180529,180534,180539,180544,180549,180554,180559,180564);` expected 12 rows as 1.1.
5. Brood standing of One and Orko: `SELECT faction, standing FROM character_reputation WHERE guid=<One> AND faction=910;` (the
   gate of 8519 / 8743 is at least 0).
6. Aggro around the planned spots of section 5.1: `SELECT id, position_x, position_y FROM creature WHERE map=1 AND
   ABS(position_x - X) < 30 AND ABS(position_y - Y) < 30;` for each spot (expected: guards only at the Hold; cultists at the
   stones, cleared by the FALLBACK; nothing hostile within 25 yd of (-8020 1545) and (-8060 1635); at si-fieldduty-a's spot (-7174 1400) the Ironforge Brigade
   only, the hive's mobs more than 40 yd away).
7. The war effort state: `SELECT * FROM saved_variables WHERE ...` (the server's stage, 30052, 30053, 30055) on i1 and i3 before
   si-gong runs; expected stage below 7 and 30053 = 0.
8. Events: `SELECT entry, disabled FROM game_event WHERE entry IN (62,63,64,65,83,85);` expected 62-65 and 85 disabled, 83
   enabled.
9. Field Duty Alliance: `SELECT entry, npc_flags, gossip_menu_id, script_name FROM creature_template WHERE entry IN
   (15443,15440,15444,15449,15442,15441,15903,2509000);` expected Janela 15443 with gossip menu 6623 and the gossip and quest giver
   flags, the trigger 2509000 with its script name; `SELECT ID FROM npc_text WHERE ID BETWEEN 2593001 AND 2593005;` 5 rows;
   `SELECT * FROM creature_involvedrelation WHERE id=15443;` expected 8780 and 8781 (FA18).
10. Field Duty Horde: `SELECT entry, faction, npc_flags, gossip_menu_id, script_name FROM creature_template WHERE entry IN
   (15612,15613,15615,15616,15620);` expected as 1.15 (15620 faction 1395, no spawn: `SELECT COUNT(*) FROM creature WHERE
   id=15620;` 0); the spot of si-fieldduty-h (-7552 732) has only the camp within 30 yd (as check 6).

## 7. Notes for the first runs, lab questions

1. `.event start 65` and `.event info 62`: confirm the command names and the output words on benilla (used by si-colossus).
2. A rows rerun of si-windstones: the inert stone stays until its respawn; does `.gobject respawn` (or a re-`.event`) bring it
   back, or does the rerun move to the next camp?
3. si-gong's restore: `.wareffortset` is SEC_ADMINISTRATOR; does the lab's GM account have it? Without it, si-gong runs once per
   world and 230 resets the saved variables.
4. si-tear's window: measure the scene's real length on the first C++ run and set the window to it plus 30 s.
5. si-fieldduty-a's fight: measure from "Open fire!" to the abomination's death on the first C++ run; if the guards cannot kill it
   by 120 s, the FALLBACK `.die` is counted and the window stays. The 180 s reset makes a rerun wait 3 min (or `.npc respawn`).
6. si-fieldduty-h's rerun: after a win Krug stays COMPLETE for 30 min (FH14), so a rerun within 30 min sees the quest list and
   no "Continue."; a rerun needs Krug's respawn (`.die` on him, 120 s) or a 30 min gap. Measure the Hunter-Killer's arrival on
   the first C++ run (the module assumes about 45 s).

## 8. Coverage check (Opus, 2026-11-16)

### 8.1 Every row to its card

| Card | Rows |
|---|---|
| si-demitrian | W2, DM1-DM4, DM6-DM8, TH2 |
| si-windstones | WS1, WS3-WS8, WS11 |
| si-solenor | SO2-SO5 |
| si-colossus | CO1-CO3, CO5 |
| si-larksbane | LA1-LA4 |
| si-romankhan | RK1-RK4 |
| si-tear | AN1, AN2, AN4-AN9 |
| si-fieldduty-a | FA1-FA5, FA8-FA16 |
| si-fieldduty-h | FH1-FH5, FH8-FH12 |
| si-gong | WE1, GG1-GG4 |

### 8.2 Module defects and rows defects

Module defects:
1. **Medium:** Anachronos keeps raw `GameObject*` pointers to the three gates across the scene (`si:1436-1438`, used by `SetupAQGate` `si:1507`
   at `si:1828`, `si:1970`, `si:1777`); a gate despawned by the war effort (event 83 stopped) in between leaves them dangling. The gong's AI keeps the
   same raw pointers and leaves them uninitialized in its constructor (`si:2281-2285`). Fix: keep the guids and look the GOs up
   each time. The rows copy keeps nothing: door commands by guid (66334-66336).
2. **Low:** `JustSummoned` calls `m_creature->GetMotionMaster()->MoveChase(target)` (`si:1665`): Anachronos himself chases
   each infantry. Fix: `summoned->AI()->AttackStart(...)` on the summon.
3. **Low:** Demitrian's vessel is stored without a check: a full bag gives nothing and no message (`si:122-125`). Fix: send the
   inventory error.
4. **Medium:** the gong adds to `VAR_WE_GONG_BANG_TIMES` before the opening, which returns silently when a gate is missing
   (`si:2364-2365`, `si:2427-2436`): after one failed ring, nobody can open the gates. Fix: count only after a started opening.
5. **Trivial:** the colossus's emote timer subtracts while at 0 and wraps (`si:768-774`); harmless, as each smash sets it
   to 5000 again. Fix: guard the else branch. (The evade without a return home is by design, `si:742`.)
6. **Low:** Larksbane's reset clears his action list but leaves the three crystals (`si:845-853`). Fix: delete them in Reset.
7. **Trivial:** `ResetAQGates` is never reached (`si:2394`). Fix: remove or wire it.
8. **Trivial:** spell 25108 is commented "removed" but still cast (`si:1339`, `si:2200`); the client shows nothing.
9. **Low:** Vam's Enrage 34624 is not in `spell_template` (the cast fails); Vam has no spawn at all. Fix: 8599-like enrage id or
   drop; decide the content (decision 4).
10. **Trivial:** Thunderaan's yell is a literal string (`si:639`); broadcast 9572 has the same words. Fix: use 9572.
11. **Doc:** Ashi's spawn line -1000009 is type 0 (a say) while Zora's and Regal's are type 3 (zone emotes): a world data
    inconsistency the C++ only forwards.

12. **Medium:** Janela's `GossipHello` never calls `PrepareQuestMenu` (`ja:175-203`), and with the gossip flag the client opens
    the gossip: her quest ends 8780 and 8781 are hidden on a C++ world. Fix: `player->PrepareQuestMenu(creature->GetGUID())` first.
    (FA18.)
13. **Medium:** `EventReset` removes `UNIT_FLAG_SPAWNING` from `UNIT_NPC_FLAGS` (`ja:167`): 0x2 there is the quest giver flag,
    so after the first event Janela is no quest giver until she respawns. The abomination's `BecomeImmune` / `BecomeAttackable`
    set and clear 0x80000002 in its NPC flags (`hz:128-142`). Fix: the unit flags field only. (FA19.)
14. **Low:** the start kills the DB Blackanvil 166513 (respawn 25 s) and summons a second one, which ends on the same spot:
    two Blackanvils stand there until the reset (`tfa:182-200`, `tfa:331`). Fix: script the DB spawn instead of summoning, or
    hide it for the event's length. (FA20.)
15. **Low:** the fight ends as a win when Blackanvil dies, or when the abomination evades (it vanishes, `hz:21-25`), since the
    end only asks whether both still live (`tfa:367-418`). Fix: tell a kill from a loss.
16. **Doc:** the event gates nothing: Blackanvil 166513 signs papers (8508) whether or not the post was defended, on both modes.

17. **Low:** the start removes Krug's quest giver flag (`kr:118`) and the reset's `SetFlag` is commented out (`kr:86`): after a
    failed run (the Hunter-Killer gone alive) Krug has no quest marker until a later win or his respawn. Fix: set the flag in
    `ResetEvent`. (FH17.)
18. **Low:** Krug's hello prepares the quest menu only in the 30 min after a win and only for 8731 incomplete (`kr:302-325`): a
    player holding 8732 cannot turn it in outside that window. Fix: always list quest ends, gate only the 8732 offer. (FH18.)
19. **Trivial:** dead members (`kr:45-50`: the move timer, `InitTimer`, `m_bAlreadyMoved`), `SAY_LINE_9` (`kr:33`, the grunts use
    the same text), `SetRespawnDelay(460)` on a temporary summon (`kr:110`), the texts -1780140 ... -1780142 used by nothing, and
    the Hunter-Killer's step timer computed from the walk speed times 0.003 (`hk:106`: about the run speed, so it may re-point a
    little early). Fix: remove; time the path by `MovementInform`. (FH19.)

Rows defects:
- **R1 (high):** the module's units and objects have no rows; on a rows world the Thunderfury chain (7785), the Solenor head
  (7636), the Calling's show (8315), the Eternal Board (8519, never completes) and the gong (8743, the gates never open) are
  broken or silent; the wind stones eat the reagents and summon nothing; the Field Duty Alliance defense never starts; Krug's camp never fights and offers 8732 to anyone.
- **R2 (medium, world, both modes):** Thunderaan is faction 35 since w0510 (91 in the base): friendly, unfightable (decision 2).

**R1, the rows package plan** (id block **5501301-5501399**, the block reserved for Silithus; checked: git grep of
`\b55013[0-9]{2}\b` in `sql/`, `modules/` and `src/` on fork/1181dev 2f235bcb9 finds nothing; every id is below 16777215; no
`test-cases/*/SHEET.md` on fork tc/cards-new-way 783ca01fc names 55013xx; the neighbours Moonglade 5501201-5501299 and Stormwind
City 5501101-5501199 are untouched). Quest scripts use the quest's own id (the core rule of `LoadQuestStartScripts` /
`LoadQuestEndScripts`): `quest_end_scripts` 8315 (free), `quest_start_scripts` 8519 (free), `quest_end_scripts` 8743 (free);
`quest_end_scripts` 7786 is taken (the summon) and stays as it is. Every menu R1 writes gets a page that exists (the Alah'thalas
rule): where the C++ shows the fallback page (Demitrian's hello, Nelson's hello) R1 adds a new `npc_text` equal to the fallback
(all 8 slots on a broadcast "Greetings $N" at probability 0).
- **Demitrian:** gossip_menu_id 5501301 (page: a new fallback `npc_text` 5501301); option 1 (condition: 7785 none AND (18563 OR
  18564)) -> menus 5501302-5501308 on pages 6842, 6843, 6844, 6867, 6868, 6869, 6870 with the C++ option titles; the last option's
  `gossip_scripts` gives 19016 (command 17); option 2 (broadcast 9574; condition 7786 complete AND 7787 none AND NOT 19018 AND NOT a
  14435 within 200 yd) -> page 6984 and the summon of 14435 at (-6255.0 1706.59 6.137) for 30 min (command 10).
- **Thunderaan:** EventAI 5501310-5501315: spawned -> cast 20568; aggro -> yell 9572 (once); Tendrils 23009 at 8 s then 12-20 s;
  Tears 23011 at 15 s then 8-11 s; keep `ces` 9026003.
- **Wind stones:** each option's `gossip_scripts` add, after the trigger cast: summon the option's creature at the C++ spot
  (fixed for 180461 / 180534 / 180554, else the stone) for 60 s with pacify, and despawn the stone (command 81); generic scripts
  5501320-5501335 on the summons: 1.5 s turn to the player, 1.6 s a random say of the four, 8 s flags off and attack the player.
- **Solenor:** copy the Burning Steppes Klinfran / Winterspring Artorius rows (Nelson 14536 gossip on a fallback page, the
  select's 5 s laugh and 10 s update entry 14530; Solenor's spells, The Cleaner on a non-hunter or second attacker, the 20 min
  quiet despawn; move the `ces` Wing Clip rows to 14530 too), ids 5501340-5501359.
- **Colossi:** EventAI 5501360-5501369: spawned -> the line; Colossal Smash at 60 s with the two emotes, then 10 / 60 s; death ->
  `SET_SERVER_VARIABLE` 30055 with the colossus's bit (or `PICK_FREE_BIT`; lab question for the R1 author: does command 54 OR or
  set?) and command 53 to start 62 / 63 / 64.
- **Larksbane:** `quest_end_scripts` 8315: flags off, the three crystals (command 76), the 28 steps with the C++ delays, Baristolth's
  emote and say, the crystals removed (command 81), flags back.
- **Roman'khan:** EventAI 5501370-5501379: spawned -> mana 0 (command 94-like, open for the author), Wilt, System Shock, Suffering at
  100 % mana; a killed-unit event adds 2 % mana (the C++ counts any listed target's death: a recorded difference).
- **Anachronos and the Tear:** `quest_start_scripts` 8519: summon 15381 at the Tear unless one stands within 180 yd, then a map
  event 5501380 with the 55 stages as generic scripts 5501380-5501399 (the summons, texts, spells, gate doors by guid, the quest
  credit `GroupEventHappens` as command 83 to the starter's group, the despawn). The block is tight: if the scene needs more than
  20 script ids the author takes the next free 100-block and says so.
- **Field Duty Alliance:** Janela 15443 keeps menu 6623 (page 7874) and gets option 1 (text 2593001; condition: 8507 taken,
  incomplete or complete) -> a menu on page 2593002 with the option "I'm ready" (2593003) -> `gossip_scripts`: close, a map event
  on the trigger 2509000; the trigger's dialog, the abomination summon, the line-up spots, the fight push, the end and the 180 s
  reset as generic scripts on the trigger with the C++ delays (the map event is the timer: no pointer kept); the spells as
  `creature_spells` lists for 15443, 15440, 15444 and 15449; Blackanvil's hello page 2593004 (a gossip_menu row under a "quest
  giver" condition); Janela's FINISHED page 2593005 under a map-event condition. Ids 5501401-5501419 (menus, conditions,
  scripts; the Field Duty block below). R1 does not copy module
  defects 12-14 (decision 6).
- **Field Duty Horde:** Krug 15612 gets gossip_menu_id 5501420 on a new fallback `npc_text` 5501420 (all 8 slots on a broadcast
  "Greetings $N" at probability 0: the C++ shows the default page); option 1 "Continue." (condition 5501421: 8731 incomplete AND
  no Hunter-Killer alive within 300 yd AND Krug without the quest giver flag) -> menu 5501421 on the same page with "Very well,
  let's go!" -> `gossip_scripts` 5501421: close, "Lok'tar Ogar!", npc flags minus 2, summon 15620 at (-7765 536 -43) for 450 s
  with faction 35, the speech as generic scripts 5501422-5501429 with the C++ delays (Merok and Shai move at 47.5 s); the
  Hunter-Killer's 16 points as `creature_movement_template` path 5501420 whose last point sets faction 14 and attacks Krug;
  `creature_spells` lists 5501430-5501434 for 15620, 15612, 15613, 15615 (Charge with a player target); the Hunter-Killer's
  death (EventAI 5501435-5501439): Krug's npc flags plus 2, the grunts' yell 3 s later, a 30 min timer that removes the flag
  and walks Merok and Shai home. Krug's template npc flags go to 1 (the quest list shows only after a win: decision 7; the
  flag comes back on every reset, so defect 17 is not copied). Ids 5501420-5501449.
- **The Field Duty block:** the Silithus block 5501301-5501399 is full with the part 1 subjects, so both camps take the next
  block 5501401-5501499 (Alliance 5501401-5501419, Horde 5501420-5501449; checked: git grep of `\b5501[45][0-9]{2}\b` on
  fork/1181dev b6afd16df in `sql/`, `modules/`, `src/` and on fork tc/cards-new-way 7509d5b5f in `test-cases/` finds nothing;
  decision 8).
- **The gong:** `quest_end_scripts` 8743: if 30053 is 0 -> the world text -1000007, doors 176147 (+ sound 7114), 5 s 176148
  (+ 7116), 8 s 176146 (+ 7115), 10 s `SET_SERVER_VARIABLE` 30052 to now; 30053 + 1 always (the C++ order, defect 4 copied).

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | yes: every M check falls on a rows world today (the expect_fail lines of 5.1) or on a missing line, cast, `seen` / `gone`, flag or item; the forbid windows (DM8) have a `.gps` probe first; no check reads a spawn the world may lack without a `seen` premise |
| 2. GM-set vs played | played: the clicks, gossip selects, accepts, turn-ins, the robe and ring equips, the stone clicks, the pulls; GM-set: the hops, god mode, the item and quest premises (`.additem`, `.quest add`), `.event start 65` (si-colossus), the war effort stage (si-gong), the FALLBACK `.die` / `.damage` / `.aoedamage`, all named and counted |
| 3. places a player cannot reach | none: every spot is open sand or a camp (Cenarion Hold, the stones' camps, the two Field Duty posts, the gong's terrace); the hops replace a flight, not a door |
| 4. which world | W2 (`.npc aiinfo` class of the card's subject) in each Setup; si-windstones reads it on the summon and the world name (5.1) |
| 5. shortcut kills | the colossus (`.die`, a raid boss), the Calling's overlords and Roman'khan (`.aoedamage` / `.die` after his casts are read), the Field Duty foes after 120 s (counted FALLBACKs), the templar by `.damage` only if One's swings fail; Thunderaan cannot be fought (R2) and Anachronos's battle is watched, not fought |
| 6. anchored windows | every window starts at the act (sel, rew, the death line); C++-only lines get fixed windows, never `wait_for` (lesson e); after R1 the rows' 1.25-1.35 s ticks are in the +-1.5 s windows (lesson g) |
| 7. scaled | none: the full 240 s show, the full scene, the full Field Duty dialogs; the 30 min and 180 s resets are U or a fixed 185 s window (si-fieldduty-a) |
| 8. what the card does not see | the E and U rows (section 3); the stance emotes (FH6), the gates' look and the wind stones' visuals (no `eyes` check in the plan; the GO state changes stand in for the gates) |
| 9. console errors | `forbid_err` from Setup; none expected on C++; on a rows world "Script not found" lines at boot are before the run |
| 10. staleness | `depends` = `core:modules/mod-zone-silithus/`, `rows:<the si rows package>`, `trt:crates/trt/`; si-gong also on the core's `HardcodedEvents.cpp` |
| 11. Setup does only its subject | one hop each, to a same-level spot within 15 yd of the subject (5.1); a clear (`.aoedamage`) only at the wind stones' camp, where the cultists aggro; the premises only the subject's quest or item |
| 12. the lead's faction | One (Alliance) for the neutral Cenarion Circle content and Field Duty Alliance; Orko (Horde) for Field Duty Horde (4.1: quest race masks 589 / 434, camp factions 1611 / 1612, Krug's Orcish) |

## DECISIONS (for the reviewer; the default first)

1. **R1 scope:** one rows package for the whole module (default) / one package per subject.
2. **Thunderaan's faction 35 (R2):** R1 restores 91 from the base (default; a summoned boss that cannot be fought is a data
   error) / keep 35 and leave TH3-TH5 U.
3. **si-gong's world state:** run on i1 and i3 only with a Restore step (default) / a watch card only (no GM stage set) / U.
4. **Vam:** U as dead content, no rows (default) / ask the owner where Turtle spawns him.
5. **Module defect 4 (the gong counter):** R1 copies the C++ order (default, rows equal the C++) / R1 counts only after an
   opening, and the module gets the same fix.
6. **Janela's module defects 12-13 (hidden quest ends, lost quest giver flag):** R1 keeps the quests listed and the flag set
   (default; the module gets the same fix) / R1 copies the C++.
7. **Krug's gate (FH1, FH12, module defect 18):** R1 copies it: 8732 only after a win, by the quest giver flag (default; the gate
   is the event's point) / R1 lists 8732 always and the module gets the same change.
8. **The Field Duty ids:** claim the next free block 5501401-5501499 for both camps (default; 5501301-5501399 is full with the
   part 1 subjects) / ask for another block.

## Counts

116 mechanic rows: M 69, E 12, U 35. Every M row is read by a card (8.1); FA13, FH8 and FH9 are M with a U part (the health-gated
heals, the Charge).

| Class | Rows |
|---|---|
| M (69) | W2, DM1-DM4, DM6-DM8, TH2, WS1, WS3-WS8, WS11, SO2-SO5, CO1-CO3, CO5, LA1-LA4, RK1-RK4, AN2, AN4-AN9, WE1, GG1-GG4, FA1-FA5, FA8-FA16, FH1-FH5, FH8-FH12 |
| E (12) | DM9, TH1, WS2, SO1, LA6, AN1, FA7, FA17, FH6, FH7, FH13, FH16 |
| U (35) | W1, DM5, TH3-TH5, WS9, WS10, SO6-SO10, CO4, LA5, RK5, RK6, VM1-VM3, AN3, AN10-AN12, GG5, GG6, WE2, FA6, FA18-FA20, FH14, FH15, FH17-FH19 |

D: 21:

| Class | Count | D |
|---|---|---|
| rows wrong | 18 | D1-D3, D5-D10, D12-D16, D18-D21 |
| module wrong | 1 | D17 |
| world defect, both modes | 1 | D4 |
| equal on both | 1 | D11 |

Module defects: 19 items: medium 4 (items 1, 4, 12, 13), low 8 (items 2, 3, 6, 9, 14, 15, 17, 18), trivial 5 (items 5, 7, 8, 10,
19), doc 2 (items 11, 16). Rows defects: 2 (R1 high, R2 medium). Rows wip: **needed** (R1, one package, ids 5501301-5501399 and
5501401-5501449, quest scripts 8315, 8519, 8743).

Old cards: none of this module's; the AQ raid cards that pass through Silithus are kept (section 2).

Open checks: 10 (6.1-6.10). Lab notes: 6 (7.1-7.6).

New cards: 10, nine led by One (Alliance), one by Orko (Horde):

| Card | Lead | Folder |
|---|---|---|
| si-demitrian | One | `Thunderfury` |
| si-windstones | One | `Wind-Stones` |
| si-solenor | One | `Solenor` |
| si-colossus | One | `Colossi` |
| si-larksbane | One | `The-Calling` |
| si-romankhan | One | `The-Calling` |
| si-tear | One | `Eternal-Board` |
| si-fieldduty-a | One | `Field-Duty-Alliance` |
| si-fieldduty-h | Orko | `Field-Duty-Horde` |
| si-gong | One | `Scarab-Gong` |
