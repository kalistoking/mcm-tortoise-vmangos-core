# Zul'Farrak (map 209): the audit sheet

Opus 5.5, 2026-11-01 (board ZF1 box 1). Same structure as `test-cases/Uldaman/SHEET.md` and `test-cases/Razorfen-Downs/SHEET.md`.
The sheet behind `zf_cards.py` (section 5.1 is its spec). Row ids (PY3, CR7, AZ11 ...) are cited in the quotes of the generated cards;
D-numbers are the parity differences of section 1.14. It covers the whole dungeon: every boss (Gahz'rilla, Antu'sul, Theka the Martyr,
Witch Doctor Zum'rah, Nekrum Gutchewer and Shadowpriest Sezz'ziz, Sergeant Bly, Hydromancer Velratha, Ruuzlu, Chief Ukorz Sandscalp,
Zel'jeb, Kath'zen, Juthza, Champion Razjal, the rares Sandarr Dunereaver, Dustwraith and Zerillis), every instance event (the pyramid
and its three waves, the End Door, the gong, Zum'rah's sanctum, the Farraki arena, the state after a load), every scripted NPC (Bly's
crew, Weegli Blastfuse, the Ward of Zum'rah), every scripted object (the Troll Cages, the Shallow Graves, the Tablet of Theka, the Gong of
Zul'Farrak, the Flame of Farrak) and every areatrigger on map 209.

Research only, no run, no MySQL. Live-only facts are open SELECTs in section 6 (the port notes in the maintainer
repo; answers to the port notes). Sources:

- **C++** = `modules/mod-zulfarrak/src/` in `tortoise-wow_AIBot/tortoise-wow` (1181dev, read only): `zf` = `zulfarrak.cpp` (Bly, Weegli,
  the cages, the graves, `at_zumrah`), `inst` = `instance_zulfarrak.cpp` (the pyramid's waves, the End Door's save, Gahz'rilla's guard,
  `Load`), `arena` = `farraki_arena.cpp` (Kath'zen, Juthza, Razjal, the sands, the scorpids, the reset), `tw` =
  `zulfarrak_tablet_ward.cpp` (the Tablet of Theka, the Ward of Zum'rah). Entry point `Addmod_zulfarrakScripts` calls `AddSC_zulfarrak`,
  `AddSC_instance_zulfarrak`, `AddSC_farraki_arena`, `AddSC_zulfarrak_tablet_ward`. Eleven names are registered: `npc_sergeant_bly`,
  `npc_weegli_blastfuse`, `go_shallow_grave` (`GOOpen`, `zf:564`), `go_troll_cage` (`pGOHello`, `zf:256`), `at_zumrah`,
  `instance_zulfarrak`, `npc_kathzen_the_brutal`, `npc_juthza_the_cunning`, `npc_champion_razjal_the_quick` (with `pGossipSelect`),
  `ward_zumrah`, `go_table_theka` (`pGOHello`, `tw:65`). `selectAI` asks the script by name first: on a C++ world no EventAI row of a
  scripted creature runs.
- **rows** = d6 69ebb79f8, `sql/d6/zulfarrak_as_rows.sql` (520 lines, cited `rows:<line>`, trt generator `scripts/tier2/zulfarrak.py`)
  with `zulfarrak_restore.sql` (84 lines), and `sql/d6/zulfarrak_tablet_ward_as_rows.sql` (65 lines, cited `tw_rows:<line>`) with its
  restore. On a rows world map 209 runs `GenericInstanceData` with `instance_data_slot` 209 slots 1-6 (`rows:505-520`): slots 1, 2, 4, 5,
  6 flags 4 (`TRANSIENT`, back to 0 on a load), slot 3 flags 0 (kept). Flags: `src/game/ObjectMgr.h:655-666`.
- **Same on both sides**: core `sql/base/tw_world_*.sql` plus `sql/database_updates/world` (cited `base:<table> <id>`): `creature`,
  `creature_template` (final values after 20260510092659, 20260624094237, 20260626153218), `creature_ai_events` / `_scripts`,
  `creature_spells`, `event_scripts`, `gameobject`, `gameobject_template`, `areatrigger_*`, `broadcast_text`, `gossip_*`, `conditions`.
- **Old cards** = `ZulFarrak/_dungeon/{a37,a37i3,ar24}`, `ZulFarrak/Razjal/{ar24d,ar24dc}`, `ZulFarrak/Zumrah/{a45,a45c}`,
  `ZulFarrak/_events/{a37k3,a37k3b}` (all read; section 2).

World convention: ONE card per mechanic, the same file run twice by the lab, on a C++ world (mod-zulfarrak loaded; i1, i2,
w2) and on a rows world (the module not loaded, the as_rows applied; i3, w1). The world picks the mode; the card neither cleans nor
switches it: no `module load/unload` line, no clean/restore SQL, no `.reload`, no `[env] d6` pin, no `c` twin. The C++ is the reference:
both runs expect the C++ behaviour; a red rows run beside a green C++ run is a rows defect (section 8.4), never worked around in a card. A
premise failure is "nelze posoudit", not red.

**World proof.** The module owns these AI classes: `npc_sergeant_blyAI` (7604), `npc_weegli_blastfuseAI` (7607),
`npc_kathzen_the_brutalAI` (62496), `npc_juthza_the_cunningAI` (62497), `npc_champion_razjal_the_quickAI` (62498) (the first two
arena ones derive from `farraki_arena_combatantAI`) and `ward_zumrahAI` (7785). On a rows world the first five answer
`CreatureEventAI` (the as_rows sets `ai_name`, `rows:28-34`); the ward is a totem and answers `TotemAI` there (no script, `tw:1-3`). A
card that reads one of them carries a GM `.npc aiinfo` at that unit and a premise that accepts either line, `<C++ class>|CreatureEventAI`
(the ward: `ward_zumrahAI|TotemAI`). The cards whose mechanic has no AI class (the graves, the tablet, the gong, the reload) take the
proof at Bly (`npc_sergeant_blyAI|CreatureEventAI`): the module is one switch.

**Slots a card may read.** The C++ `GetData` (`inst:209-221`) answers 1 (the pyramid's phase), 3 (the End Door) and 4 (Zum'rah) and
returns 0 for everything else. Slot 2 (Gahz'rilla) and slot 5 (the arena) are rows-only (the C++ keeps Gahz'rilla in a member and the
arena in the AI): on a C++ world `.debug instancedata 2` / `5` always read 0, so no card reads them. Slot 6 (`rows:2090012` p1, "the rows
drive it") is rows-only too.

Classes: **M** measurable (wire / chat / trt.log / Lua / GM read, a value a clause can hold), **E** eyes (a shot a person judges),
**U** unobservable (the reason given). Parity: `=` the same on both worlds, or a D-number. Column "Card": the card that reads the row, or
"none" and why.

## 1. Inventory

### 1.1 Units (map 209)

| Unit | Entry | Spawn guid | Position | HP | AI |
|---|---|---|---|---|---|
| Sergeant Bly | 7604 | 81555 (group leader, flags 6) | the cages, ~1886 1297 48 | 20328 | C++ `npc_sergeant_blyAI` / rows 760401-760402, menu 760400 |
| Weegli Blastfuse | 7607 | 81553 | the cages | 18310 | C++ `npc_weegli_blastfuseAI` / rows 760701-760713, menu 760700 |
| Raven / Oro Eyegouge / Murta Grimgut | 7605 / 7606 / 7608 | 81557 / 81554 / 81556 | the cages | 6861 / 4800 / 5490 | base: 760501-760503 (list 76050), list 76060, 760801 (list 76080) |
| Witch Doctor Zum'rah | 7271 | 81524 | 1912.17 1016.11 11.60 | 19745 | base 727101-727104, list 72710; faction 35 |
| Ward of Zum'rah | 7785 | summoned (11086) | | 6 | C++ `ward_zumrahAI` / `TotemAI` + rows aura 11087 (`tw_rows:41-42`) |
| Zul'Farrak Zombie / Dead Hero | 7286 / 7276 | summoned (graves, 10731) | | 6362 / 2199 | base 728601 / 727601 (under 298), list 72760 |
| Gahz'rilla | 7273 | summoned (event 2488) | 1664.65 1187.67 -2.89 | 34899 | base EventAI 2090101 (walk, `rows:496`), list 72730; faction 107; rows 727311-727313 |
| Antu'sul | 8127 | 81519 | 1815.85 670.39 15.02 | 16008 | base 812701-812709, list 81270 |
| Theka the Martyr | 7272 | 81463 | 1778.01 859.67 (path) | 10993 | base 727202, list 72720 |
| Hydromancer Velratha | 7795 | 81570 | 1698.24 1210.74 9.42 (path) | 4794 | no `ai_name`, list 77950 (+ rows `scriptId_2` 2091502) |
| Nekrum Gutchewer | 7796 | wave 3 summon | | 6597 | rows `ai_name` EventAI (779611), list 77960 |
| Shadowpriest Sezz'ziz | 7275 | wave 3 summon | | 9654 | base 727501, list 72750 |
| Sandfury Executioner | 7274 | 81552 | 1886.79 1286.76 44.19 | 11416 | base 727401-727405, list 72740 |
| Ruuzlu / Chief Ukorz Sandscalp | 7797 / 7267 | 37997 / 37996 | 1730.28 1015.17 / 1727.48 1017.35, z 54.91 | 11416 / 32488 | base 779703 / 726701-726707; lists 77970 / 72670 |
| Zel'jeb | 62495 | 2589561 | 1764.37 1437.86 -0.10 | 27941 | base 6249501-6249504 |
| Kath'zen the Brutal / Juthza the Cunning | 62496 / 62497 | 2589528 / 2589527 | 1490.75 993.62 / 1484.99 1029.15, z 12.15 | 10429 / 10436 | C++ arena AIs / rows 6249611-6249614, 6249711-6249714; lists = entry |
| Champion Razjal the Quick | 62498 | 2589526 | 1483.08 1011.05 12.15 | 11237 | C++ `npc_champion_razjal_the_quickAI` / rows 6249811-6249814; menu 62498; npc_flags 1 |
| Sandfury Scorpid | 62499 | summoned (the sands) | four places | 2028 | rows 2090018 |
| Sandarr Dunereaver / Zerillis | 10080 / 10082 | 44148 (pool 1502, 25 %) / 155625 (pool 1501, 30 %) | 1661.51 900.46 / 1707.91 881.42 | 6597 | base flee + lists 100800 / 100820 |
| Dustwraith | 10081 | none found locally (section 6) | | 6597 | base (12254 on spawn, 15667, flee) |
| Elder Wildmane | 78382 | game event 7 | 1689.15 1147.89 | | quests |
| Sandfury wave trolls | 7787, 7788, 7789, 8876, 8877 | summons only (no base spawn on map 209) | the foot of the pyramid, z 8.87 | 1591-4287 | base EventAI (7788 rows EventAI) + rows 778711-887711 |
| Farraki Ritualist | 62500 | | | 5126 | list (18270, 10392) |

### 1.2 Objects and areatriggers

| What | Entry | Guid / position | Script |
|---|---|---|---|
| Troll Cage (x5) | 141070-141074 | 27093, 27092, 27091, 27089, 27090 (~1886 1297 48); type 0, lock 420 | C++ `go_troll_cage` / rows `gameobject_scripts` -> 2090001 under 230000 (`rows:394-399`) |
| End Door | 146084 | 27086, 1854.53 1142.89 16.08; flags 32 | opened by the charge / rows cmd 80 (`rows:153`) and `gameobject_spawn_state` 27086 under 532003 (`rows:498-503`) |
| Explosive Charge | 144065 | summoned at 1856.31 1144.99 15.49 | C++ (never despawned) / rows 760711 for 86400 s |
| Shallow Grave (chest) | 128308 | nine: 27101, 27107, 27109, 27110, 27112, 27116, 27122, 27127, 27136; lock 1539, loot 8367 | C++ `go_shallow_grave` (`GOOpen`) / rows `gameobject_scripts` -> 2090003 / 2090004 under 230000 (`rows:400-410`) |
| Shallow Grave (Zum'rah's) / TRAP | 128403 / 128972 | type 31 / type 31, spell 10247 | none (128403 is the condition 125 object) |
| Gong of Zul'Farrak | 141832 | 27140, 1650.91 1171.88 10.90; type 10, lock 459, event 2488 | base `event_scripts` 2488 (respawn GO guid 209001 for 3600 s; at 2 s summon 7273) |
| Tablet of Theka | 142715 | 27094, 1800.81 857.59 8.66; type 2, menu 1053 | C++ `go_table_theka` / rows menu 1053 script 2091501 (`tw_rows:48`, `:54`, `:63`) |
| Flame of Farrak | 2020161 | 5025115, 1724.11 1029.07 53.46; menu 41845 | base `gossip_scripts` 4184501 (item 41685) |
| Witch Doctor's Chest, Cauldron, Campfire, Bonfire, Pickled Sludge, Solid Chest, Ancient Burial Container (x2) | 141596, ..., 153451, 2010915 | | base |
| Areatrigger 962 | | 1909.27 1015.11 11.52, r 10 | C++ `at_zumrah` (`zf:581-598`) / rows `areatrigger_generic_script` 962 -> 2090005 under 10209020, flags 1 (`rows:494`) |
| Areatriggers 924 / 922 | | the entrance (map 1 -6773.49 -2889.77, r 20, level 35) / the exit (map 209 1190.35 840.59, r 20) | base `areatrigger_teleport` |
| Areatrigger 1447 | | 1811.05 700.98 15.29, box 20 | no relation found (section 6) |

### 1.3 The way in and the outside point

`OUTSIDE = ".go xyz -6795.6 -2890.7 8.9 1"` (922's exit target, 22 yd from 924's centre, out of its r 20), `UNBIND = ".instance unbind
209"`, `ENTRANCE = ".go xyz 1212.7 842.0 8.9 209"` (924's target). The old cards' Dustwallow point (-4708 -3727 54 map 1) is dropped: it
was a parking spot, not the dungeon's door. A load (zf-reload) walks out through 922 and back through 924.

## 1.4 The pyramid and its three waves, "PY"

C++: a cage's `GOHello` (`zf:236-249`) sets slot 1 = 1 (CAGES_OPEN) and sends the five crew (`initBlyCrewMember`, `zf:221-234`: faction
250, a walk to point 1 at the top of the stairs, home and combat start there); it returns false, so the door opens. Weegli's
`MovementInform` (`zf:388-397`) at point 1 sets slot 1 = 2 and says 3744, runs to point 2. The instance's `Update` (`inst:281-362`): 2 ->
wave 1 (23 trolls at z 8.87, `inst:30-86`) and 3; every 10 s `SendAddsUpStairs` (`inst:414-430`) sends a growing group (2, 3, 4 ...) to
1880..1890 1274 42; the wave's GUIDs all dead -> 4, 10 s -> wave 2 (24) and 5; dead -> wave 3 (7, with Sezz'ziz 7275 and Nekrum 7796) and
6; 5 s -> the crew to the foot of the stairs (`inst:333-344`) and 7; dead -> 8 and the crew to their places below (`inst:347-356`).
Rows: the cages' `gameobject_scripts` -> 2090001 (`rows:202-217`), 760701 (`rows:97`, `:132-135`, `:161`), 2090012-2090015
(`rows:234-320`), the batches 2090006-2090011 (`rows:228-233`), the wave deaths 778711-779611 under 10209051 (`rows:108-114`: none of
the seven entries alive within 150 yd of the last to die). Marks: `c0` the keyless click, `cg` the cage, `oh` Weegli's line, `s1`-`s3`
the sweeps.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| PY1 | a cage without its key opens nothing | lock 420 | the same | F `go~ 14107` in c0..c0+5; `Instance data 1 = 0` after c0+4 | M | = | zf-pyramid |
| PY2 | a cage opened with the key starts the pyramid: slot 1 = 1 | `zf:240` | 2090001 p0 | E `go~ 14107` within 3 of `cg`; E `Instance data 1 = 1` at cg+3 | M | = | zf-pyramid |
| PY3 | the five crew are freed (faction 250) and walk to the top of the stairs | `zf:221-234` | 2090001 p1-p15 | `.npc info` at Bly `Faction: 250` at cg+5; E `move 7604` in cg..cg+5 | M | = | zf-pyramid |
| PY4 | Weegli at the top: slot 1 = 2, "Oh no! Here they come!" | `zf:394-397` | 760701 (`rows:132-135`) | chat E `Oh no! Here they come!` mn 1 mx 1 in cg..cg+45 (mark `oh` by `wait_for`) | M | = | zf-pyramid |
| PY5 | wave 1: 23 trolls at the foot, slot 1 = 3 | `inst:287-293`, `inst:379-391` | 2090012 p1-p25 | E `seen 7787\|seen 7789\|seen 8876\|seen 8877\|seen 7788` mn 10 in oh..oh+6; E `Instance data 1 = 3` at oh+5 | M | = | zf-pyramid |
| PY6 | the trolls come up the stairs in growing groups, every 10 s | `inst:301-306`, `inst:414-430` | 2090006-2090011 at 0-50 s | E `attack start by 7787\|attack start by 7789\|attack start by 8876\|attack start by 8877\|attack start by 7788` mn 2 in oh..oh+26 | M | D1 | zf-pyramid |
| PY7 | the crew fight beside the player | Weegli's assist `zf:353-366` | 760704 under 209007 / 209009 | E `attack start by 7604\|attack start by 7605\|attack start by 7606\|attack start by 7608` mn 1 in oh..oh+26 | M | = | zf-pyramid |
| PY8 | wave 1 dead: slot 1 = 4; 10 s later wave 2 and slot 1 = 5 | `inst:297-300`, `:309-318` | 2090013 | E `Instance data 1 = 4` at s1+5; E `seen 7787\|seen 7789\|seen 8876\|seen 8877\|seen 7788` in s1+8..s1+16; E `Instance data 1 = 5` at s1+16 | M | D2 | zf-pyramid |
| PY9 | wave 2 dead: wave 3 at once (Sezz'ziz, Nekrum and five), slot 1 = 6 | `inst:320-325` | 2090014 p0-p8 | E `seen 7275` and E `seen 7796` in s2..s2+5; E `Instance data 1 = 6` at s2+3 | M | D2 | zf-pyramid |
| PY10 | 5 s later the crew walk to the foot of the stairs, slot 1 = 7 | `inst:328-341` | 2090014 +5 p9-p20 | E `move 7604` in s2+4..s2+9; E `Instance data 1 = 7` at s2+9 | M | = | zf-pyramid |
| PY11 | wave 3 dead: slot 1 = 8, the crew to their places below | `inst:345-356` | 2090015 | E `Instance data 1 = 8` at s3+6; E `move 7604` within 5 of `s3` | M | D2 | zf-pyramid |
| PY12 | the pyramid swarming (the trolls on the stairs, the crew at the top) | | | shot `stairs` at oh+22 | E | = | zf-pyramid |
| PY13 | a troll already fighting is sent up anyway (C++) / not (rows) | `inst:414-430` | 2090006-11 idle only | none | U | D1 | none (no read tells a sent troll from one that came by aggro) |
| PY14 | the crew's combat start positions | `SetCombatStartPosition` (`zf:228`, `:394-405`) | none | none | U | D5 | none (shows only after an evade, which the waves never give) |
| PY15 | a second cage clicked mid-event sets slot 1 back to 1 | `zf:240` on every use | 2090001 p0 on every cage | none | M | = | none (the same on both worlds and not a designed mechanic; section 8.4 note) |

## 1.5 The crew after the pyramid: Weegli, Bly and the End Door, "CR"

C++: Weegli's menu (`zf:495-513`): phase 0 -> 1511, 8 -> 1514 with "Will you blow up that door now?", else 1513. Bly's (`zf:182-198`):
0 -> 1515, 8 -> 1517 with "That's it! I'm tired of helping you out. ...", else 1516. Weegli's option (`zf:484-492`) -> `DestroyDoor`
(`zf:447-458`: faction 35, runs to 1858.57 1146.35, says 3785) -> the charge 144065 (`zf:410-416`) -> `RunAfterExplosion1` (`zf:460`) ->
at point 1 the charge (13259), the door (`DoUseDoorOrButton`), slot 3 = DONE and saved (`inst:269-277`), Ukorz's yell 6067
(`zf:425-432`) -> `RunAfterExplosion2` (`zf:471`) -> at point 2 `ForcedDespawn` (`zf:436`). Bly's option (`zf:168-180`) -> `UpdateAI`
(`zf:92-135`): at once 3882, +5 s 3884, +5 s faction 14 and attack the chooser, Weegli `DoAction` + 3811, Raven / Oro / Murta hostile if
alive (`zf:122-124`, `:160-164`). Rows: menus 760700 (`rows:442-464`) and 760400 (`rows:466-488`), `gossip_scripts` 760701 (`rows:416`) and
760401 (`rows:417-424`), 2090002 (`rows:218-222`), 760711-760713 (`rows:149-158`), Bly's spells 760401 / 760402 (`rows:106-107`). Marks:
`wo` Weegli's option, `bo` Bly's option.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| CR1 | Weegli's menu by phase: 0 -> 1511, 1-7 -> 1513, 8 -> 1514 + the option | `zf:495-513` | 760700 under 209001 / 10209005 / 209004 | `gossip_read`: the text (section 6 point 9) and the option count 0 / 0 / 1 | M | = | zf-bly (0, 1, 8), zf-pyramid (8) |
| CR2 | Bly's menu by phase: 0 -> 1515, 1-7 -> 1516, 8 -> 1517 + the option | `zf:182-198` | 760400 | the same at Bly | M | = | zf-bly |
| CR3 | Weegli's option: he turns friendly, runs to the door, "Ok, here I go!" | `zf:447-458` | 760701 -> 2090002 | chat E `Ok, here I go!` within 3 of `wo`; `.npc info` `Faction: 35` at wo+2 | M | = | zf-pyramid |
| CR4 | he plants the Explosive Charge at the door | `zf:410-416` | 760711 | E `go+ 144065` in wo..wo+30 | M | = (D4) | zf-pyramid |
| CR5 | the charge goes off and the End Door opens | `zf:419-424` | 760712 p0-p1 (cmd 80, state 2) | `.gobject info` at the door: E `GO State: 2` at the read after the yell (`d1`) | M | = (D11) | zf-pyramid, zf-bly |
| CR6 | the door is saved: slot 3 = 3 | `inst:269-277` | 760712 p2 | E `Instance data 3 = 3` at d1+2 | M | = | zf-pyramid, zf-bly |
| CR7 | Ukorz yells "Who dares step into my domain! Come! Come, and be consumed!" | `zf:431-432` | 760712 p3 | chat E `Who dares step into my domain` mn 1 mx 1 in wo..wo+45 (mark `d1`) | M | = | zf-pyramid, zf-bly |
| CR8 | Weegli runs off and despawns | `zf:433-436`, `:471-480` | 760712 p4, 760713 | Lua `TargetByName('Weegli Blastfuse')` -> nil at d1+15 | M | = | zf-pyramid |
| CR9 | Bly's option: at once "What? How dare you say that to me?!?" | `zf:100-104` | 760401 +0 | chat E `How dare you say that to me` within 3 of `bo` | M | = | zf-bly |
| CR10 | +5 s "After all we've been through? Well, I didn't like you anyway!!" | `zf:106-108` | 760401 +5 | chat E `After all we've been through` in bo+4..bo+7 | M | = | zf-bly |
| CR11 | +10 s Bly hostile (14) and attacks the chooser | `zf:110-114` | 760401 +10 p0-p1 | E `attack start by 7604 on player` in bo+9..bo+13; `.npc info` `Faction: 14` at bo+14 | M | = | zf-bly |
| CR12 | +10 s Weegli "I'm out of here!" and off to blow the door | `zf:116-120` | 760401 +10 p2-p3 | chat E `I'm out of here!` in bo+9..bo+13; CR5-CR7's reads in bo+10..bo+55 | M | = | zf-bly |
| CR13 | +10 s Raven, Oro and Murta hostile if alive | `zf:122-124` | 760401 +10 p4-p6 under 1000 | E `attack start by 7605\|attack start by 7606\|attack start by 7608` mn 2 in bo+9..bo+16 | M | = | zf-bly |
| CR14 | Bly's Shield Bash 11972 (5 s, then 15 s) and Revenge 12170 (8 s, then 10 s) | `zf:126-134` | 760401 / 760402 | E `start 11972 by 7604` in bo+12..bo+30, after One's `.damage 1` and swing on the hostile Bly (9.2) | M | = | zf-bly |
| CR15 | the crew's base spells: Raven's Gouge 12540, Murta's Power Word: Shield 11974 at aggro, Oro's list | base 760501-760503, 760801, list 76060 | the same | E `start\|spell 11974 by 7608` within 4 of Murta's attack | M | = | zf-bly |
| CR16 | Weegli's Bomb 8858 every 10 s | `zf:368-374` | 760705 | none: range 5-30 yd (SpellRange 54) and Weegli fights in melee, so no world casts it in the hold (9.2) | U | = | zf-pyramid |
| CR17 | Weegli's Shoot 6660 | swing ready and out of reach (`zf:376-380`) | every 2 s at >= 5 yd (209012) | none | M | D3 | none (when it fires differs by design; no clause holds both) |
| CR18 | at slot 8 Weegli heals the crew to full | `zf:324-346` | 760703 (cmd 94) | none | U | D16 | none (a GM hit on a crew member to prove the heal puts him in combat with One) |
| CR19 | Bly's and Weegli's betrayal fight looks like a betrayal | | | shot `betrayal` at bo+14 | E | = | zf-bly |

## 1.6 The gong and Gahz'rilla (7273), "GZ"

Base `event_scripts` 2488 (the same on both worlds): at 0 the GO guid 209001 (entry 20901, type 5) respawns for 3600 s, at 2 s Gahz'rilla
is summoned at 1664.65 1187.67 -2.89 (despawn 3600000). His base spawn event 2090101 casts 33007 (event 2489: six MOVE_TO points over
1-6 s, ending 1702.58 1224.19 8.88), gated by the as_rows to 209053 (slot 2 = 0, `rows:496`). C++: `OnCreatureCreate` (`inst:188-193`):
a second Gahz'rilla in the same instance life `DisappearAndDie`s (a member, never saved, never in `GetData`). Rows: 727312 under 209053 ->
727313 (+1 s slot 2 = 1, `rows:321`), 727311 under 209052 (slot 2 >= 1) -> despawn (`rows:115-116`, `:183-184`). Marks: `g1` the first
ring, `g2` the second.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| GZ1 | the gong needs the Mallet (lock 459) | lock | the same | F `seen 7273` in g0..g0+6 after a keyless click | M | = | zf-gahzrilla |
| GZ2 | a ring with the mallet summons Gahz'rilla 2 s later | event 2488 | the same | E `seen 7273` in g1+1..g1+6 | M | = | zf-gahzrilla |
| GZ3 | he walks out of the water to 1702.6 1224.2 | 2090101 / 33007 / event 2489 | the same, gated 209053 | E `move 7273` in g1+2..g1+10; FERR (a37's `SCRIPT_COMMAND_MOVE_TO (script id 2489)` console error forbidden) | M | C++ defect (8.4, 9.2) | zf-gahzrilla |
| GZ4 | a second ring brings no second Gahz'rilla | `DisappearAndDie` at create (`inst:188-193`) | 727311 despawn at the first update | E `seen 7273` mx 1 in g1..g2+10 (a guess, section 7); F `attack start by 7273` in g2..g2+10 | M | D12 | zf-gahzrilla |
| GZ5 | his spells: Freeze Solid 11836, Gahz'rilla Slam 11902, Icicle 11131 | list 72730 | the same | E `start 11836 by 7273\|start 11902 by 7273\|start 11131 by 7273` mn 2 in the fight | M | = | zf-gahzrilla |
| GZ6 | the guard does not survive a load (a new ring after a load calls him again) | a member | slot 2 flags 4 | none | U | = | none (the gong's own 3600 s respawn of 209001 is between; one instance life) |
| GZ7 | his rise from the pool | | | shot `gahzrilla` at g1+5 | E | = | zf-gahzrilla |

## 1.7 Witch Doctor Zum'rah (7271) and his ward, "ZM"

C++: `at_zumrah` (`zf:581-598`): a living Zum'rah within 30 yd whose faction is not 37 -> slot 4 = 1, faction 37, says 3622; returns true
while he lives. His fight is base EventAI on both worlds (727101 aggro yell 6221 Zandali + zone, 727102 kill yell 6222, 727103 under 125:
10731 + script 10747 "Come to me, my children!" (Zandali), 1-5 s then 18 s; 727104 death `SetData(4, 3)`; list 72710: 12739, 15245, Ward
of Zum'rah 11086 (7-20 s / 15-32 s), 12491). The ward: C++ `ward_zumrahAI` (`tw:20-50`) casts 11088 (Summon Zombie Skeleton) every 5 s,
the first at 5 s; rows: `creature_spells_scripts` 2091502 on 72710 `scriptId_3` (`tw_rows:61`, `:64`) -> 2091510 at 1 s gives every ward
within 40 the aura 11087 under 209082 (`tw_rows:41-42`). Rows for the trigger: `areatrigger_generic_script` 962 -> 2090005 under
10209020 (Zum'rah within 30 AND slot 4 = 0), flags 1 (`rows:494`, `rows:225-227`). The Zandali lines (6221, 6222, 3621) are read by the
speaker prefix only (`Witch Doctor Zum'rah yells:` / `says:`). Marks: `at` One's step into 962, `zp` the pull, `wd` the ward seen, `zd`
his death.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| ZM1 | he stands friendly at spawn | template faction 35 | the same | `.npc info` `Faction: 35`; `Instance data 4 = 0` | M | = | zf-zumrah |
| ZM2 | stepping into his sanctum turns him: faction 37, slot 4 = 1, "How dare you enter my sanctum!" | `zf:589-595` | 2090005 under 209021, flags 0 (update 20261116160000) | chat E `How dare you enter my sanctum!` within 4 of `at`; `Faction: 37` and E `Instance data 4 = 1` at at+4 | M | D10 | zf-zumrah |
| ZM3 | a second step in says nothing more | the faction check | the first step of 2090005: TERMINATE_CONDITION 32 under 309321 (IS_HOSTILE_TO) with Zum'rah as target (update 20261116160000) | chat `How dare you enter my sanctum!` mx 1 to the pull | M | = (D10) | zf-zumrah |
| ZM4 | his aggro yell (Zandali) | 727101 | the same | chat E `Witch Doctor Zum'rah yells:` within 16 of `zw` (before the walk up to him; 9.1) | M | = | zf-zumrah |
| ZM5 | "Come to me, my children!" and 10731 while a grave 128403 stands within 100 | 727103 under 125 | the same | E `seen 7286 hp\|seen 7276 hp` in zp..zp+8 (10731 Awaken Zul'Farrak Zombie is hidden, attributes 0x80; the line is a 30 % START_SCRIPT 10747, not read; 9.2) | M | = | zf-zumrah |
| ZM6 | the risen zombies (7286) and dead heroes (7276) go to him while slot 4 = 1 | 728601 / 727601 under 298 | the same (298 reads the C++ store's 4 on a C++ world) | E `seen 7286\|seen 7276` in zp..zp+25 (a guess on 10731, section 7) | M | = | zf-zumrah |
| ZM7 | the Ward of Zum'rah | list 72710 11086 | the same | E `start 11086 by 7271` in zp+6..zp+34; E `seen 7785` within 4 of it (mark `wd`) | M | = | zf-zumrah |
| ZM8 | the ward is the module's (world proof) | `ward_zumrahAI` | `TotemAI` | premise `.npc aiinfo` at the ward | M | world | zf-zumrah |
| ZM9 | the ward raises a Zombie Skeleton (7786) every 5 s | `tw:20-50` (first at 5 s) | aura 11087 at +1 s (first at about +6 s) | E `seen 7786` mn 2 in wd..wd+16 | M | D14 | zf-zumrah |
| ZM10 | his spells: Shadow Bolt 12739, Shadow Bolt Volley 15245, Heal 12491 | list 72710 | the same | E `start 12739 by 7271\|start 15245 by 7271` mn 1 in zp..zp+30 | M | = | zf-zumrah |
| ZM11 | his death sets slot 4 = 3 | 727104 -> C++ `SetData` | 727104 -> the store | E `Instance data 4 = 3` at zd+3 | M | = | zf-zumrah |
| ZM12 | after his death the sanctum says nothing | the alive check | 209021 (NEARBY_CREATURE 7271 within 30, alive only), flags 0 (update 20261116160000) | chat F `How dare you enter my sanctum!` in zd..zd+10 after a step out and in | M | D10 | zf-zumrah |
| ZM13 | his kill yell 6222 | 727102 | the same | none | U | = | none (the `.god on` One never dies) |
| ZM14 | `SAY_ZUMRAH_YELL` / `SAY_ZUMRAH_KILLED` in the C++ | unused (`zf:577-578`) | | none | U | = | none (dead code; the base EventAI says them) |
| ZM15 | the skeletons pouring out of the ward | | | shot `ward` at wd+12 | E | = | zf-zumrah |

## 1.8 The Shallow Graves, "GV"

C++: `go_shallow_grave` is registered as `GOOpen` (`zf:544-557`, `zf:564`), called from the open-lock effect
(`Spells/SpellEffects.cpp:2005`, its return value ignored, so the loot follows on both worlds). On the grave's first use
(`GetUseCount() == 0`): `urand(0, 100)` < 65 -> a Zombie 7286, (r - 65) < 10 -> a Dead Hero 7276 (64.4 % / 9.9 %, nothing 25.7 %),
`TIMED_OR_DEAD_DESPAWN` 30 s. Rows: `gameobject_scripts` on the nine graves -> 2090003 at 64 % / 2090004 at 10 % under 230000
(`rows:400-410`, `rows:223-224`). Marks: `o1`..`o9` the openings.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| GV1 | a grave opens to a loot (lock 1539) | lock / loot 8367 | the same | Lua `LootFrame:IsVisible()` 1 at each o+6 | M | = | zf-graves |
| GV2 | an opening raises a Zombie or a Dead Hero about three times in four | `zf:548-554` | 2090003 / 2090004 | E `seen 7286\|seen 7276` within 6 of o1..o9: mn 3 of 9 (fewer than 3 at 74 %: 0.2 %) | M | D6 | zf-graves |
| GV3 | the raised one attacks the opener | base (hostile, aggro) | the same | E `melee by 7286 on player\|target 7286 -> player` (and 7276, and the attack starts) mn 1 in o1..o1+250: the raised come up already fighting (9.2) | M | = | zf-graves |
| GV4 | a grave raises at most once (use count) | `GetUseCount` | may raise again after 30 s | none | U | D6 | none (a looted chest is not usable again until it respawns; the second opening needs a respawn the card cannot wait for) |
| GV5 | the raised one despawns 30 s after, out of combat | `TIMED_OR_DEAD_DESPAWN` 30000 | the same | none | U | = | none (One fights it; it dies first) |
| GV6 | the Dead Hero's Shield Bash 3427 | list 72760 | the same | none | M | = | none (a 9.9 % draw; no clause can wait for it) |

## 1.9 The Tablet of Theka, "TK"

C++: `go_table_theka` (`tw:10-18`): with quest 2936 ("The Spider God") incomplete, `AreaExploredOrEventHappens(2936)`; always
`SEND_GOSSIP_MENU(1653)`, no quest list (the tablet is the quest's objective, not its giver). Rows: `gossip_menu` 1053 -> text 1653, script
2091501 (explored 2936 under 209081 = rows map AND 2936 incomplete, `tw_rows:48`, `:63`); the base QUESTGIVER option on 1053 only under
429055 (the module loaded, `tw_rows:54`): hidden on a rows world, as the C++ hides it. Marks: `t0` the click without the quest, `t1` with it.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| TK1 | the click shows the tablet's text and no quest | `tw:16` | 1053 -> 1653, the option gated | `gossip_read`: the text (a45: `Eraka no Kimbul`) and `quests=0` after the click with the quest (mark `t1`); without the quest the tablet takes no click (flags 4, no activation; 9.2) | M | = | zf-tablet |
| TK2 | with 2936 in the log the click completes its objective | `tw:12-13` | 2091501 under 209081 | Lua the quest's objective done (the log line `(Complete)` / `IsQuestComplete`) at t1+3 | M | = | zf-tablet |
| TK3 | without the quest nothing is credited | | | Lua no quest 2936 in the log after t0 | M | = | zf-tablet |

## 1.10 The Farraki arena: Kath'zen, Juthza, Razjal and the sands, "AZ"

C++ (`arena`): Razjal's gossip select (`arena:652-666`) remembers the challenger and `ACTION_ARENA_START` (`arena:490-497`: the gossip
flag off, the intro). `UpdateAI` (`arena:528-633`): 5 s -> 6249803; 8 s -> Kath'zen (`arena:328-333`); Kath'zen dead -> Juthza at once,
else 30 s -> Juthza (`arena:335-342`); both dead -> Razjal at once, else 30 s -> Razjal (`arena:345-352`). Each joins hostile (14), with
threat on the challenger's party and his line (`arena:309-319`). Kath'zen's Enrage 15716 at <= 50 % (`arena:191-195`). Razjal at <= 50 %:
the sands (`arena:354-374`): immunities, passive, a teleport to 1512.2 1016.0 11.7, Nature Channeling 13236, 6249805; after 5 s a scorpid
every 2 s (`arena:577-598`, never at the place of the one before, `arena:391-414`), ten in all, then `EndSandsIntermission` (`arena:376-389`).
At <= 10 %: 6249806 and Hellfire 11684 at no mana cost (`arena:615-623`, `:117-133`). An evade of any of the three (`arena:167-171`,
`:515-521`) -> `ResetArena` (`arena:454-468`). His death drops the immunity (`arena:523-526`). Rows: `gossip_scripts` 6249801
(`rows:425-440`), 2090016 / 2090017 (`rows:322-332`), 2090018-2090022 (`rows:333-338`), 2090023 (`rows:339-374`), 2090024
(`rows:375-378`), 2090025 / 2090026 (`rows:379-391`), events 6249611-6249813 (`rows:117-126`). Marks: `ch` the challenge, `kz` / `jz`
the GM kills, `h48` the push into the sands (`s` = the yell), `h8` the final push.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| AZ1 | Razjal offers "I challenge you to combat." | menu 62498 + `pGossipSelect` | the same menu, 6249801 | `gossip_read`: one option at ch-2 | M | = | zf-arena |
| AZ2 | the challenge closes his gossip | `arena:492` | 6249801 p3 (cmd 4, 147) | a second click: F `GOSSIP_SHOW` in ch+1..ch+4 | M | = | zf-arena |
| AZ3 | +5 s "You challenge me? You'll have to beat my best warriors first." | `arena:531-535` | 6249801 +5 | chat E `You challenge me?` in ch+4..ch+7 | M | = | zf-arena |
| AZ4 | +13 s Kath'zen: hostile, "I shall crush your bones..", at the challenger | `arena:538-548`, `:309-319` | 6249801 +13 | E `attack start by 62496 on player` in ch+12..ch+16; chat E `I shall crush your bones` in ch+12..ch+16 | M | = | zf-arena |
| AZ5 | Kath'zen alive 30 s: Juthza joins, "I be elusive... You cannot escape me!" | `arena:550-556` | 6249801 +43 | E `attack start by 62497 on player` in ch+42..ch+47; chat E `I be elusive` | M | = | zf-arena |
| AZ6 | Kath'zen dead: Juthza at once | `arena:498-502` | 6249611 -> 2090017 | E `attack start by 62497` within 3 of `kz` | M | = (D7) | zf-arena |
| AZ7 | both dead: Razjal at once, "I am Razjal, champion of Zul'Farrak, who you be mon?" | `arena:503-507` | 6249612 / 6249711 -> 2090016 | E `attack start by 62498` within 3 of `jz`; chat E `I am Razjal, champion` within 3 of `jz` | M | = (D7) | zf-arena |
| AZ8 | Kath'zen and Juthza alive 30 s more: Razjal joins | `arena:558-563` | 6249801 +73 / 2090017 +30 | E `attack start by 62498 on player` in ch+72..ch+77 | M | = | zf-arena |
| AZ9 | Kath'zen's Enrage 15716 at half health | `arena:191-195` (<= 50) | 6249613 (HP 49) | E `15716 by 62496` within 4 of his `hp_to` 48 | M | D15 | zf-arena |
| AZ10 | the three's spells: Kath'zen 21553 / 16095, Juthza 6533 / 12540 / 15656, Razjal 22886 | lists = entry | the same | E `start 21553 by 62496\|start 16095 by 62496` mn 1 in ch+13..ch+43 | M | = | zf-arena |
| AZ11 | Razjal at half health: the sands (teleport, Nature Channeling, "Be consumed by the sand!") | `arena:354-374` | 6249811 (HP 49) -> 2090023 p0-p12 | chat E `Be consumed by the sand!` within 4 of `h48` (mark `s`); `.list auras` E `id: 13236 eff: 0 type: ` at s+3 | M | D15 | zf-arena, zf-razjal-death |
| AZ12 | in the sands he takes no damage | `ApplySpellImmune` (`arena:100-110`) | cmd 101 p2-p4 | a GM holy hit after the walk-in (`.cast 585 triggered`, mark `hd`): wire E `spell 585 by player Immune on 62498` and F `hp- 62498` in hd..hd+3; One's own swing never starts in the sands and a GM `.damage` passes the immunity (9.2, 9.3) | M | = | zf-arena |
| AZ13 | in the sands he does not attack | passive, `AttackStart` blocked (`arena:470-483`) | cmd 106 hold, 59 passive | F `attack start by 62498` in s+1..s+20 | M | = | zf-arena |
| AZ14 | ten scorpids, the first 5 s in, one every 2 s, at the challenger | `arena:577-598` | 2090023 +5..+23 | E `seen 62499` mn 10 mx 10 in s..s+26; E `attack start by 62499 on player` mn 1 in s+4..s+26 | M | = (D7) | zf-arena |
| AZ15 | a scorpid never comes at the place of the one before | `arena:393-396` | random of four | none | U | = | none (positions; the wire's `seen` has no reliable place) |
| AZ16 | after the tenth the channel ends and he attacks the challenger again | `arena:376-389` | 2090023 +23 p23-p35 | E `attack start by 62498 on player` in s+20..s+28 (rows release 21.5 s after the mark, C++ 22.8 s; 9.2); `.list auras` F `id: 13236` at n2 | M | = | zf-arena |
| AZ17 | at a tenth: "I am the only champion, not you, not anyone!" and Hellfire 11684 | `arena:615-623` (<= 10) | 6249812 (HP 9) -> 2090024 | chat E `I am the only champion` within 4 of `h8`; E `start 11684 by 62498\|11684 by 62498` within 4 of `h8` | M | D15 | zf-arena |
| AZ18 | his death drops the sands' immunity | `arena:523-526` | 6249813 | after `.respawn` and `.modify faction 14`: E `One hits Champion Razjal` (combat log) in r..r+8 (ar24d's read) | M | = | zf-razjal-death |
| AZ19 | an evade resets the arena: the scorpids go (8 s), the three back as they were, the gossip back | `arena:437-468`, `:515-521` | 6249614 / 6249714 / 6249814 under 209070 -> 2090026 | after `.gm on` at `rs`: `gossip_read` one option at rs+15; `.npc info` at Kath'zen `Faction:` (the template's) at rs+15 | M | D8, D9 | zf-arena |
| AZ20 | a second challenge while one is on does nothing | `CanStartEvent` | 6249801 p0 under 209060 | none | U | = | none (the gossip is closed: AZ2) |
| AZ21 | the challenger's party (C++) vs the zone's players (rows) join each fight | `AddThreatToParty` | cmd 49 | none | U | D7 | none (One alone) |
| AZ22 | a wipe during the sands | evade ~23 s later | evade at once | none | U | D9 | none (the `.god on` One never wipes; open G21 Q2) |
| AZ23 | the sands: Razjal channelling in the middle, the scorpids pouring in | | | shot `sands` at s+12 | E | = | zf-arena |

## 1.11 The other bosses (base rows only; one card each, world any)

The same base rows on both worlds; the cards prove the fight, not a module line. Velratha's ward is the module's ward (ZM8/ZM9's class),
so zf-velratha is "both".

| # | Mechanic | Source | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|
| AS1 | Antu'sul's aggro yell "Lunch has arrived, my beautiful children. Tear them to pieces!" | 812701 | chat E within 4 of `p` | M | = | zf-antusul |
| AS2 | at 3 s four Sul'lithuz basilisks (8138, 120 s) | 812702 | E `seen 8138` mn 4 in p+2..p+7 | M | = | zf-antusul |
| AS3 | Earthgrab Totem 8376 / Healing Ward 11899 (11.6 s, then 13.3-21.7 s) | 812704 | E `start 8376 by 8127\|start 11899 by 8127` in p+10..p+26 | M | = | zf-antusul |
| AS4 | at 75 % "Rise and defend your master!" + 11894 | 812705 | chat E within 4 of `h74` | M | = | zf-antusul |
| AS5 | at 60 % Flash Heal 10915 | 812709 | E `start 10915 by 8127` within 5 of `h59` | M | = | zf-antusul |
| AS6 | at 30 % and 20 % 11895 | 812708 / 812707 | E `11895 by 8127` in b29..b24 (the heal lifts him over 29 %, so `h29` may never come; 9.2) | M | = | zf-antusul |
| AS7 | at 25 % "The children of Sul will protect their master. Rise once more Sul'lithuz!" + 2x 11894 | 812706 | chat E within 4 of `h24` | M | = | zf-antusul |
| AS8 | an evade removes his guardians | 812703 | none | U | = | none (One never leaves the fight; the guardians die in it) |
| TH1 | Theka's transform 11089 at 30 % | 727202 | E `11089 by 7272` within 4 of `h29` | M | = | zf-theka |
| TH2 | Theka's Fevered Plague 8600 | list 72720 | E `start 8600 by 7272` in p..p+20 | M | = | zf-theka |
| UK1 | Ukorz's aggro yell "This desert be mine!" | 726701 | chat E within 4 of `p` | M | = | zf-ukorz |
| UK2 | at 60 % Frenzy 8269 and "The Sandfury reign supreme!" | 726706 | E `8269 by 7267` within 4 of `h59`; chat E | M | = | zf-ukorz |
| UK3 | at 30 % "Feel the fury of the sands!" | 726707 | chat E within 4 of `h29` | M | = | zf-ukorz |
| UK4 | Ukorz's Cleave 15496, Wide Slash 11837 | list 72670 | E `start 15496 by 7267\|start 11837 by 7267` mn 1 in p..p+20 | M | = | zf-ukorz |
| UK5 | his kill yell "Die, outlander!" | 726705 | none | U | = | none (One never dies) |
| UK6 | Ruuzlu's Cleave 15496 | list 77970 | E `start 15496 by 7797` in p..p+20 | M | = | zf-ukorz |
| UK7 | Ruuzlu's Execute 7160 below 20 % of his target | 779703 | none | U | = | none (the `.god on` One never drops below 20 %) |
| UK8 | the Flame of Farrak: "Take the Flame of Farrak." gives item 41685 | base `gossip_scripts` 4184501 | Lua bag count of `item:41685:` 1 after the option (benilla has no `GetItemCount`; 9.2) | M | = | zf-ukorz |
| EX1 | the Executioner's aggro yell "Let the executions begin!" | 727401 | chat E within 4 of `p` | M | = | zf-executioner |
| EX2 | his Cleave 15496 | list 72740 | E `start 15496 by 7274` in p..p+20 | M | = | zf-executioner |
| EX3 | Execute 7160 / the kill yell "Justice is done!" | 727404 / 727405 | none | U | = | none (One never drops or dies) |
| SN1 | Sezz'ziz's spells: Psychic Scream 13704, Heal 12039, Renew 8362, Shadow Bolt 15537 | list 72750 | E `start 15537 by 7275\|start 13704 by 7275` mn 1 in p..p+20 | M | = | zf-sezzziz |
| SN2 | Sezz'ziz flees at 15 % | 727501 | E `move 7275` within 4 of `h14` | M | = | zf-sezzziz |
| NK1 | Nekrum's spells (list 77960) | 7796, rows `ai_name` EventAI on every world | E `start\|spell 8600 by 7796` (Fevered Plague, the list's one spell) mn 1 in np..np+24 (9.1) | M | D13 | zf-sezzziz |
| ZJ1 | Zel'jeb's aggro yell "These halls be sacred, you shall be banished from them." | 6249501 | chat E within 4 of `p` | M | = | zf-zeljeb |
| ZJ2 | at 50 % "I shall live forever!", the emote and Curse of Years 52695 | 6249502 / 6249504 | chat E within 4 of `h49`; E `start 52695 by 62495\|52695 by 62495` within 5 of `h49` | M | = | zf-zeljeb |
| ZJ3 | his death line "No! Once more I return to sand..." | 6249503 | chat E within 3 of `k` | M | = | zf-zeljeb |
| ZJ4 | his spells 8147, 22678, 11876 | list 62495 | E `start 8147 by 62495\|start 22678 by 62495\|start 11876 by 62495` mn 1 in p..p+25 | M | = | zf-zeljeb |
| VE1 | Velratha casts her ward | list 77950 (11086) | E `start 11086 by 7795` in p..p+30; E `seen 7785` within 4 | M | = | zf-velratha |
| VE2 | her ward raises skeletons | the ward's class (`tw`) / rows aura 11087 via 77950 `scriptId_2` 2091502 (`tw_rows:65`) | E `seen 7786` mn 2 in the 16 s after the ward; premise `.npc aiinfo` at the ward | M | D14 | zf-velratha |
| RA1 | Sandarr flees at 15 %; his spells 13730, 12555, 11976 | base, pool 1502 | E `move 10080` within 4 of `h14` | M | = | zf-rares |
| RA2 | Zerillis flees at 15 %; spells 6533, 12551, 15547 | base, pool 1501 | E `move 10082` within 4 of `h14` | M | = | zf-rares |
| RA3 | Dustwraith: 12254 on spawn, Sinister Strike 15667, flees | base | E `12254 by 10081` within 4 of the summon | M | = | zf-rares |

## 1.12 The state after a load ("L")

C++: `SetData(EVENT_END_DOOR, DONE)` saves `"0 0 0 3"` (`inst:269-277`); `Load` (`inst:437-456`) reads token 3 (else token 0), anything
not DONE -> NOT_STARTED; `OnObjectCreate` (`inst:197-207`) `UseDoorOrButton`s a DONE door. The phase (slot 1), Zum'rah (slot 4) and
Gahz'rilla's guard are members, never saved. Rows: slot 3 flags 0 (kept), slots 1, 2, 4, 5, 6 flags 4 (0 on a load);
`gameobject_spawn_state` 27086 ord 0 under 532003 (slot 3 = 3), state 2 (`rows:498-503`). Mark `re` = One back in after the unload.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| L1 | the broken End Door survives a load: slot 3 = 3 | token 3 | flags 0 | E `Instance data 3 = 3` at re+4 | M | = | zf-reload |
| L2 | the door comes open | `inst:197-207` (`DoUseDoorOrButton`, state 2) | spawn state 2 | `.gobject info` E `GO State: 2` at re+6 | M | = (D11) | zf-reload |
| L3 | the pyramid's phase is back to 0 | a member | flags 4 | E `Instance data 1 = 0` at re+4 | M | = | zf-reload |
| L4 | Zum'rah's slot is back to 0 | a member | flags 4 | none | M | = | none (reaching him needs the fight zf-zumrah reads; a reload adds nothing but this 0) |
| L5 | an old one-token C++ save keeps the door | `inst:451` (`tokens[0]`) | the generic store reads token 3 | none | U | = | none (no lab world holds a pre-A37 save; `rows:26`) |
| L6 | the unload itself (marker: the instance id changes or the console's unload line) | | | the reload control step (bfd-reload, uld-reload) | M | = | zf-reload |

## 1.13 Trash, objects and areatriggers (no card)

The same base rows on both worlds, no module line: a card would compare a world with itself.

| # | What | Source | Class | Card |
|---|---|---|---|---|
| T1 | the trash's EventAI (Sandfury Slave / Acolyte flee, Cretin Demon Skin 20798, Zealot Enrage 8599 + emote at 30 %, the Shadowcasters, the Sul'lithuz, the Scarabs) | base | M | none (trash; the wave trolls die in zf-pyramid as setup) |
| T2 | the paths (Theka, Velratha, the patrols) | base `creature_movement` | U | none (a path) |
| T3 | the crew's creature group (leader 81555, flags 6) | base `creature_groups` | M | none (the group's follow is the same on both; PY3 reads the walk) |
| T4 | Zum'rah's Shallow Graves 128403 (condition 125's object) and the Shallow Grave TRAP 128972 (spell 10247) | base | M | none (objects; ZM5 depends on 128403 standing) |
| T5 | the chests (Witch Doctor's Chest, Solid Chest, Ancient Burial Containers), the Cauldron, Campfire, Bonfire, Pickled Sludge | base | M | none (loot and decoration) |
| T6 | Elder Wildmane 78382 (Lunar Festival, game event 7) | base `game_event_creature` | M | none (a seasonal questgiver) |
| T7 | the Farraki Ritualist 62500 (18270, 10392) | base | M | none (trash) |
| T8 | the gong's twin 209001 (entry 20901, type 5) respawned for 3600 s by event 2488 | base | U | none (no player read; section 6 point 7 asks what it blocks) |
| X1 | areatriggers 924 / 922: the way in and out | base `areatrigger_teleport` | M | zf-reload (out and in; Lua `map=` premises) |
| X2 | areatrigger 1447 (box 20 at 1811.05 700.98, near Antu'sul) | `areatrigger_template` only | U | none (no relation found locally; section 6 point 13) |

## 1.14 Parity differences (D)

C++ is the reference; a D is a rows detail the rows cannot say, or a defect for the rows package, never worked around in a card. D1-D10
are written in the as_rows header (`rows:12-25`); D11-D16 are this sheet's.

| D | What differs | C++ | Rows | Seen by |
|---|---|---|---|---|
| D1 | the adds sent up the stairs | every 10 s the next 2, 3, 4 ... of the wave's list, fighting or not, to 1880+0..10 1274 42 | batches 2-7 at 0-50 s (2090006-2090011), idle trolls only, within 5 yd of 1885 1274 42 | PY6 (mn 2 in 26 s holds both); PY13 U |
| D2 | when a wave is dead | the wave's own GUIDs (`inst:393-412`) | none of the seven entries alive within 150 yd of the last to die (10209051) | PY8, PY9, PY11: the sweeps kill everything; no base spawn of the seven entries on map 209, so the 150 yd test sees only the waves |
| D3 | Weegli's Shoot | swing ready and out of reach | every 2 s at >= 5 yd | CR17: no clause |
| D4 | the charge's life | never despawned | 86400 s | CR4 (`go+` holds both) |
| D5 | the crew's combat start positions | set (`zf:228`, `:394-405`, `:454`, `:461`, `:472`) | not set | PY14: U |
| D6 | the graves | first use only, `urand(0,100)`: 64.4 % / 9.9 % | 64 % / 10 %, may raise again after 30 s | GV2 (mn 3 of 9 holds both); GV4 U |
| D7 | at whom the arena's fighters go | the challenger, kept across the fights; his party into each fight | the killer of the last; the zone's players (cmd 49) | AZ6, AZ7, AZ14 read `on player`: One alone, the same |
| D8 | a reset then a new challenge within 43 s | clean | the old 6249801 timers may bring Juthza or Razjal early | AZ19: zf-arena waits 80 s after the reset before the second challenge |
| D9 | a wipe in the sands | evades ~23 s later | closed: the hold keeps the self-evade off until the release at 23 s (update 20261116160000) | AZ22: U (open G21 Q2) |
| D10 | the sanctum trigger | faction != 37 test, Zum'rah alive (`zf:587-596`) | closed: 209021 alive only, flags 0, and a hostility terminate (update 20261116160000) | ZM2, ZM3, ZM12 hold both |
| D11 | the End Door's open state | `DoUseDoorOrButton(door, 0, true)`: from state 1 it gives ACTIVE_ALTERNATIVE = 2, and the instance repeats it on load (`inst:203-204`): `GO State: 2` | cmd 80 state 2 and spawn state 2: `GO State: 2` | CR5, L2 expect 2 on both worlds. C++ gives 2 (alternative door use); rows follow; the real defect was the spawn-state row 27086 acting on C++ worlds, fixed in zf-rows 6e9dc122 with condition 10531017. On a rows world a click on the door after the event closes it, while the C++ ignores the click: a card must not click the End Door after the event |
| D12 | the second Gahz'rilla | `DisappearAndDie` in `OnCreatureCreate` (never shown, a guess) | 727311 despawns him at his first update (may show for a tick) | GZ4: `seen 7273` mx 1 is a guess on both (section 7) |
| D13 | Sandfury Drudge 7788 and Nekrum 7796 | no `ai_name` before the package | `ai_name` EventAI (`rows:28-34`) on every world that carries the package | NK1; section 1.15 (acts on a C++ world too) |
| D14 | the ward's first skeleton | 5 s after the ward (`tw:25-40`) | the aura at +1 s, its first tick about +6 s | ZM9, VE2 (mn 2 in 16 s holds both) |
| D15 | the HP thresholds | Kath'zen <= 50, Razjal <= 50 / <= 10 | 49 / 49 / 9 (`EVENT_T_HP` n - 1) | AZ9, AZ11, AZ17: the `hp_to` steps (48, 48, 8) sit below both |
| D16 | Weegli's heal of the crew at phase 8 | `zf:324-346` (derefs each crew member without a null check) | 760703 cmd 94 | CR18: U |

Equal by construction (no D): the pyramid's phases 1-8 and their order (2 and 6 last a tick or 5 s on both); the three waves' units
(23 / 24 / 7, `inst:30-86` vs 2090012-2090014); the 10 s pause before wave 2 and the 5 s before the crew walk; the menus and their
texts; Bly's 0 / 5 / 10 s; the door's slot 3 and Ukorz's yell; the gong's event 2488 (base); Zum'rah's fight (base); the arena's 5 / 13 /
43 / 73 s, the ten scorpids at 2 s, the 23 s sands, the Hellfire's zero cost (`arena:117-133` vs 2090024 flags 4097); the tablet's text
and credit.

## 1.15 Under the loaded module (what the as_rows state adds on a C++ world)

The as_rows keeps every `script_name` (AM1); a script found by name comes first. the lab’s Uldaman answers showed the package on every world
(open SELECT 1 checks it for 209).

| Rows the package writes | Acts on a C++ world that carries them? | Why |
|---|---|---|
| `ai_name` EventAI and `creature_ai_*` rows of 7604, 7607, 62496-62498; menus 760400 / 760700 | no | the C++ AI and gossip take them by script name (`GossipHello` returns true) |
| `gossip_scripts` 6249801 | no | `pGossipSelect` returns true (`arena:652-666`) |
| `gameobject_scripts` on the cages and the graves | runs, every step skipped | the cage's `GOHello` returns false and the grave's `GOOpen` result is ignored, so the DB script starts; every step under 230000 (`CONDITION_SCRIPT_LOADED` reversed) |
| `areatrigger_generic_script` 962 | no | `at_zumrah` returns true while he lives; with him dead its own condition fails |
| the wave deaths 778711-779611 | no | 10209051 needs slot 6 = 1, which the C++ `GetData` never gives |
| Gahz'rilla's 727311 / 727312 / 2090101's gate 209053 | 727312 runs (727313's `SetData(2, 1)` is a C++ no-op); 2090101 walks him | slot 2 reads 0 on a C++ world; harmless: the C++ guard removes a second one at create |
| `ai_name` EventAI on 7788 and 7796 (D13) | yes | no script name: they run EventAI (their only rows, 778811 / 779611, never pass); their spell lists run as before |
| `gameobject_spawn_state` 27086 under 532003 | no, since zf-rows 6e9dc122 (condition 10531017) | before the fix 532003 read the C++ store's slot 3 and the row acted on a C++ world; the C++ gives state 2 itself (`DoUseDoorOrButton(door, 0, true)`, `inst:203-204`), so both worlds read `GO State: 2` (D11) |
| the tablet / ward rows (`tw_rows`) | no | 43001 / 209081 fail on a C++ map; `GOHello` returns true; the ward's class takes it |
| `instance_data_slot` 209 | no effect | read only by the generic store |
| conditions (`INSERT IGNORE`, `rows:71-85`) | as written by whichever package came first | open SELECT 4 |

Verdict: a C++ world may carry the package; D13 acts there (section 8.4); the End Door's spawn-state row no longer does (D11, zf-rows 6e9dc122).

## 2. Existing cards (read)

| Old card | Covers | Measures what it claims? | Replaced by |
|---|---|---|---|
| a37 (`_dungeon`, 204 lines) | Bly's gossip at phase 0, the gong and Gahz'rilla (`.aoedamage`, `.respawn`, a second ring forbidden, the console's `SCRIPT_COMMAND_MOVE_TO (script id 2489)` forbidden, `seen 7273` mx 1), the arena with ten scorpids | a two-mode card (`module unload/load mod-zulfarrak` inside it), forbidden by the one-card rule; its own verdict "nelze posoudit" by design | zf-gahzrilla (GZ1-GZ5, GZ7, its console forbid), zf-arena (AZ14) |
| a37i3 (`_dungeon`, 157) | a37 without the module lines, for i3 | a world twin | the same |
| ar24 (`_dungeon`, 275) | Krok 1: the phases by `.debug instancedata 1 0/1/8`, Bly's and Weegli's menus, Bly's betrayal timings, Shield Bash, Murta hostile, the End Door's `GO State: 0` / `2`, slot 3 = 3, Ukorz's yell, Weegli gone. Krok 2: the arena's timings, the teleport, 13236 by `.list auras`, the ten scorpids, the finale and Hellfire, the evade reset | yes, on both worlds (no module line); two mechanics in one card, and the door clause accepts the rows' state 2 (D11) | zf-bly (CR1, CR2, CR5-CR7, CR9-CR15, CR19), zf-pyramid (CR3-CR8 played), zf-arena (AZ1-AZ19) |
| ar24d / ar24dc (`Razjal`, 173 / 172) | Razjal killed mid-sands, respawned, `.modify faction 14`, One's melee proves no immunity before sands+23 | yes; a rows / C++ pair of the same card | zf-razjal-death (AZ11, AZ18) |
| a45 / a45c (`Zumrah`, 109 each) | the tablet (2936 explored, `Eraka no Kimbul`, `quests=0`) and the ward (`seen 7785`, `seen 7786` mn 3 within 22, a world line forbidding `ward_zumrahAI` on rows) | yes; a rows / C++ pair, and a world line that forbids instead of a premise naming either | zf-tablet (TK1-TK3), zf-zumrah (ZM7-ZM9) |
| a37k3 / a37k3b (`_events`, 117 / 51) | rows-only via a module unload: the waves by `.aoedamage` for ~4 min, Weegli's option, `GO State: 2`; then a server restart, the same instance, the door still state 2 | a two-mode card plus a restart card: the restart is not the instance's own unload | zf-pyramid (PY1-PY12, CR3-CR8), zf-reload (L1-L3, L6) |

All nine are removed (section 8.2); none is kept as is. `MAP.tsv` (lines 655-663) and `INDEX.md` (lines 355-358, 367-368, 412-414) lose
their lines when the builder retires them. Run ids kept for section 7: i1-20261014-070549 (a37: Gahz'rilla goes for One at once; the
scorpid count), i3-20261024-132016 (the client's percent rounds up), i3-20261025-015623 and i3-20261025-020939 (ar24d: the kill clears
One's target; a press a second for the melee), ar24's -232110 (Ukorz yells 0.2 s after "Ok, here I go!": the lab's Weegli run is near
instant), i3-20261021-144115 (B281's red, A37's rows defects since fixed).

## 3. Gap classes (every E and U line)

- **E** (eyes): PY12 (the waves), CR19 (the betrayal), GZ7 (Gahz'rilla's rise), ZM15 (the ward's skeletons), AZ23 (the sands).
- **U** (unobservable), each with its reason in its row: PY13 (no tell between a sent troll and an aggro), PY14 (no evade), CR18 (a GM hit
  on the crew starts a fight), GZ6 (one instance life), ZM13, UK5, EX3 (One never dies), ZM14 (dead code), GV4 (a looted chest), GV5 (it
  dies first), AZ15 (positions), AZ20 (the gossip is closed), AZ21 (One alone), AZ22 (One never wipes; G21 Q2), AS8 (no evade), UK7 (One
  never drops below 20 %), L5 (no pre-A37 save), T2 (a path), T8 (no player read), X2 (no relation).

## 4. Party spec

One alone (`party = ["One"]`, `group = false`), a level 60 warrior, `.god on` in the setup (the fights are read, not survived). GM only
for the setup and for reads (`.gm on/off`, `.god on`, `.instance unbind 209`, `.go creature|xyz`, `.damage`, `.aoedamage`, `.die`,
`.respawn`, `.additem`, `.quest add`, `.debug instancedata`, `.gobject info`, `.list auras`, `.npc info`, `.npc aiinfo`, `.npc summon`,
`.modify faction`, `.combatstop`), each that stands in for a player act marked `# FALLBACK`. A pull is One at `.gm off` 2 yd from the
unit; a click is One at `.gm off` within 3 yd; no `.go` past a door the card has not opened (the End Door is opened by Weegli in every card
behind it). No bot.

**Lead faction:** the lead follows the faction of the content (Zul'Farrak is neutral; the cards play One unless a quest or an NPC is faction-gated).
- `zf-tablet`: Orko (Horde, alone, no bots). The Spider God (2936) is a Horde quest (RequiredRaces 434, giver Master Gadrin 3188, faction 126 Darkspear); `.quest add 2936` stays as a setup step, his race can take it.

## 5. Card plan (17 cards, the whole of Zul'Farrak)

| Card | Group | World | Steps | Measures | Est |
|---|---|---|---|---|---|
| zf-pyramid | `Pyramid` | both | Setup; Locked; Cage; Wave 1; Wave 2; Wave 3; Door | PY1-PY12, CR1 (8), CR3-CR8, CR16 | 420 s |
| zf-bly | `Pyramid` | both | Setup; Menus; Betrayal; Door | CR1, CR2, CR5-CR7, CR9-CR15, CR19 | 200 s |
| zf-reload | `_dungeon` | both, i2 or i3 only | Setup; Door; Out; In; Reads; Control | L1-L3, L6, X1 | 240 s (+ the wait) |
| zf-gahzrilla | `Gahzrilla` | both | Setup; No mallet; Gong; Walk; Second ring; Fight | GZ1-GZ5, GZ7 | 200 s |
| zf-zumrah | `Zumrah` | both | Setup; Sanctum; Again; Fight; Ward; Death; After | ZM1-ZM12, ZM15 | 240 s |
| zf-graves | `Zumrah` | both | Setup; Nine graves | GV1-GV3 | 200 s |
| zf-tablet | `Theka` | both | Setup; No quest; Quest | TK1-TK3 | 80 s |
| zf-arena | `Razjal` | both | Setup; Challenge; Reset; Pause; Challenge again; Sands; Final | AZ1-AZ14, AZ16, AZ17, AZ19, AZ23 | 480 s |
| zf-razjal-death | `Razjal` | both | Setup; Challenge; Sands; Death; Respawn | AZ11, AZ18 | 160 s |
| zf-velratha | `Velratha` | both | Setup; Fight; Ward | VE1, VE2 | 100 s |
| zf-antusul | `Antusul` | any | Setup; Fight | AS1-AS7 | 120 s |
| zf-theka | `Theka` | any | Setup; Fight | TH1, TH2 | 70 s |
| zf-ukorz | `Ukorz` | any | Setup (the door by Weegli); Fight; Flame | UK1-UK4, UK6, UK8 | 220 s |
| zf-executioner | `Executioner` | any | Setup; Fight | EX1, EX2 | 70 s |
| zf-sezzziz | `Pyramid` | any | Setup; Sezz'ziz; Nekrum | SN1, SN2, NK1 | 110 s |
| zf-zeljeb | `Zeljeb` | any | Setup; Fight | ZJ1-ZJ4 | 100 s |
| zf-rares | `Rares` | any | Setup; Sandarr; Zerillis; Dustwraith | RA1-RA3 | 150 s |

"both" = a card whose rows differ between the worlds (the module's units, the instance's slots, the arena, the ward, the module's objects);
"any" = no module line and no slot read. The lab runs every card on a C++ and a rows world either way. No known reds: the End Door reads `GO State: 2` on both worlds
(D11, settled by the zf-rows check; no card clicks the door after the event).

### 5.1 Card spec for `zf_cards.py`

Write `test-cases/ZulFarrak/zf_cards.py` on the pattern of `Uldaman/uld_cards.py` (its helpers, `reload_steps` with
`RELOAD_UNLOAD_DELAY_MS` 20000, `GM_HIT = ".damage %d 1 585"`, `plain_boss`, `render`, `write_card`, `update_map`, `retire`) and
`Wailing-Caverns/wc_cards.py` (`gated_dmg`, `gm_kill`, `kill_nearby`, `gossip_read`, `EC`). `OUTSIDE`, `UNBIND`, `ENTRANCE` as in 1.3.
Each card's `[card]`: `dungeon = "ZulFarrak"`, `suites = ["ZulFarrak"]`, `covers = ["modules/mod-zulfarrak/"]`, `depends` = core module,
`rows:ZulFarrak`, `trt:crates/trt/`; `[env] party = ["One"]`, `group = false`. Quotes cite the row ids. Card text, step names and
comments in English. `retire` removes the nine old cards and their `MAP.tsv` / `INDEX.md` lines.

Rules every card keeps:
- Every Setup opens with the lint's lab proof (`{mark="ai"}`, `.npc aiinfo` at the card's unit, `wait 2`); the "both" cards' premise
  accepts `<C++ class>|CreatureEventAI` (the ward: `ward_zumrahAI|TotemAI`; the graves, the tablet, the gong, the reload at Bly).
- Every NPC aura is a `.list auras` read in the form `id: <spell> eff: 0 type: `; a faction is `.npc info` `Faction: N`; a door is
  `.gobject info` `GO State: N` (ar24's read).
- Every slot is `.debug instancedata N` -> `Instance data N = V`, read after a `.gps` chat line inside the window; only slots 1, 3, 4.
- `.debug instancedata 1 N` (N 0, 1, 8) is the only slot write, a FALLBACK quoted "the pyramid's phase set by GM: the waves themselves
  are zf-pyramid's" (ar24's method); never 2-7 (on a C++ world 3-7 start the instance's own wave logic).
- Every kill is an `until` on `UnitName('target')` first; a GM kill of a unit the card does not fight is marked FALLBACK; GM hits are
  `.damage N 1 585`, in steps small enough that an HP event fires at its mark (the client's percent rounds up: push to 48, not 50).
- `pick_alive` tabs past corpses; `.combatstop One` after every pack kill; `.aoedamage 999999 100` only in zf-pyramid's sweeps (it skips
  friendly units: the crew lives, a37k3).
- The player walks into reach (3 yd) before every click and every gossip; the menus open out of combat.
- Every window is bounded by marks inside its step; every chat forbid has a chat line inside its window (a `.gps`); yells that reach
  only chat take `anchor_log = "chat"`. Zandali lines (6221, 6222, 3621) are read by the speaker prefix only.
- Triggered or self-cast spells (10731, 11089, 11895, 15716, 52695, 11684) are read as `X by Y`, not `start`.
- Premises are `premise=True`. The `.god on` One never dies: no kill yell is read.

**zf-pyramid** (PY1-PY12, CR1 at 8, CR3-CR8, CR16), timeout 600
- Setup: new instance, `ENTRANCE`, `.go xyz 1880.0 1290.0 46.0 209` (by the cages; the trash on the pyramid's top within 40 yd dies,
  FALLBACK, the Executioner included), `.combatstop One`, lab proof at Weegli (premise E `npc_weegli_blastfuseAI|CreatureEventAI`).
  `.debug instancedata 1`: premise E `Instance data 1 = 0`.
- "Locked": `.gm off`, click the nearest cage (mark `c0`), `.gps` and `.debug instancedata 1` at c0+4. Checks: F `go~ 14107` in c0..c0+5;
  E `Instance data 1 = 0` (PY1).
- "Cage": `.additem 8444` (FALLBACK: the Executioner's key; section 6 point 8 confirms lock 420), click (mark `cg`), `.debug instancedata
  1` at cg+3, `.npc info` at Bly at cg+5, `clear_target()`, follow the crew to `walk_to(1885.0, 1268.0)`; `wait_for` chat `Oh no! Here
  they come!` (timeout 45, mark `oh`), `.debug instancedata 1` at oh+5. Checks: PY2, PY3, PY4, PY5.
- "Wave 1": hold at the top in melee (`pick_alive`), shot `stairs` at oh+22; at oh+26 `.aoedamage 999999 100` (mark `s1`) and again at
  s1+3, `.combatstop One`; `.debug instancedata 1` at s1+5 and s1+16. Checks: PY6, PY7, PY8 (CR16 is U, 9.2).
- "Wave 2": `.aoedamage 999999 100` at s1+18 (mark `s2`; once only: wave 3 must outlive the crew's 5 s walk), `.debug instancedata 1` at
  s2+3 and s2+9. Checks: PY9, PY10.
- "Wave 3": `.aoedamage 999999 100` at s2+12 (mark `s3`) and s3+3, `.combatstop One`, `.debug instancedata 1` at s3+6. Check: PY11.
- "Door": `walk_to` Weegli's place below (1877.5, 1199.6), `gossip_read` (CR1 at 8: text 1514, one option), choose it (mark `wo`), `.npc
  info` at wo+2; `wait_for` chat `Who dares step into my domain` (timeout 45, mark `d1`); `.gobject info` at the door
  (`.go xyz 1858.0 1150.0 14.8 209`, outside it, a setup move) at d1+3, `.debug instancedata 3` at d1+4, the Weegli Lua at d1+15.
  Checks: CR3-CR8; FERR from Setup.

**zf-bly** (CR1, CR2, CR5-CR7, CR9-CR15, CR19), timeout 360
- Setup: new instance, by the cages as zf-pyramid, the trash on the top dies (FALLBACK), lab proof at Bly (premise E
  `npc_sergeant_blyAI|CreatureEventAI`).
- "Menus": for N in 0, 1, 8: `.debug instancedata 1 N` (FALLBACK, quoted), `gossip_read` at Weegli and at Bly through the bars (ar24).
  Checks: CR1 (1511 / 1513 / 1514 + 1), CR2 (1515 / 1516 / 1517 + 1).
- "Betrayal": choose Bly's option (mark `bo`), hold in melee on Bly to bo+30, shot `betrayal` at bo+14, `.npc info` at Bly at bo+14.
  Checks: CR9-CR11, CR13-CR15.
- "Door": `wait_for` chat `Who dares step into my domain` (timeout 50, mark `d1`), `.gobject info` at the door (the setup move), `.debug
  instancedata 3`. Checks: CR12, CR5-CR7; FERR from Setup.

**zf-reload** (L1-L3, L6, X1), timeout 420 (+ the wait), i2 or i3 only (UnloadDelay 20000 there; 1800000 on i1 / w1 / w2)
- Setup: new instance, lab proof at Bly, `.debug instancedata 1 8` (FALLBACK), Weegli's option, `wait_for` Ukorz's yell (the door is
  broken; slot 3 = 3 is a premise here, CR6's card reads it).
- "Out": walk out through 922 (`.go xyz 1195.0 842.0 8.9 209` beside it, a setup move, then into it); `reload_steps` (the unload delay,
  the marker). "In": through 924 (mark `re`). "Reads": `.debug instancedata 3` and `1` at re+4, `.gobject info` at the door at re+6
  (the walk from the entrance passes no shut door: the door is the read). Checks: L1, L2, L3; the control step (L6).

**zf-gahzrilla** (GZ1-GZ5, GZ7), timeout 360
- Setup: new instance, lab proof at Bly (`.go creature 81555` and back, setup moves), `.go xyz 1648.0 1175.0 10.9 209` (3 yd from the
  gong), the trash within 40 yd dies (FALLBACK).
- "No mallet": click the gong (mark `g0`), `.gps` at g0+6. Check: GZ1.
- "Gong": `.additem 9240` (FALLBACK: the Mallet of Zul'Farrak, a quest item; lock 459 by section 6 point 7), click (mark `g1`), shot
  `gahzrilla` at g1+5. Checks: GZ2, GZ3, GZ7.
- "Second ring": click again at g1+8 (mark `g2`; if the gong is gone, the clause is "nelze posoudit", section 7). Check: GZ4.
- "Fight": `pick('Gahz\'rilla')` in melee 25 s, gated kill (34899 HP). Check: GZ5; FERR with a37's `SCRIPT_COMMAND_MOVE_TO (script id
  2489)` forbidden from Setup.

**zf-zumrah** (ZM1-ZM12, ZM15), timeout 420
- Setup: new instance, `.go xyz 1880.0 1016.0 11.6 209` (32 yd from him, outside 962's r 10 and his 30 yd), the trash within 40 yd of him
  dies (FALLBACK), `.npc info` at him and `.debug instancedata 4` (ZM1; premise `Instance data 4 = 0`).
- "Sanctum": `walk_to(1907.0, 1015.0)` (into 962, mark `at`), `.npc info` and `.debug instancedata 4` at at+4. Check: ZM2.
- "Again": walk out 15 yd and back in (mark `at2`), `.gps` at at2+4. Check: ZM3.
- "Fight": `pick('Witch Doctor Zum\'rah')` (mark `zp`), hold in melee; `wait_for` wire `seen 7785` (timeout 34, mark `wd`); lab proof at
  the ward (premise E `ward_zumrahAI|TotemAI`, ZM8), `clear_target()`, shot `ward` at wd+12, hold to wd+16. Checks: ZM4-ZM7, ZM9, ZM10.
- "Death": gated kill (19745 HP, mark `zd`), `.debug instancedata 4` at zd+3. Check: ZM11.
- "After": walk out and back into 962 (mark `at3`), `.gps` at at3+4. Check: ZM12; FERR from Setup.

**zf-graves** (GV1-GV3), timeout 360
- Setup: new instance, lab proof at Bly (setup moves), the trash around the graves dies (FALLBACK); Zum'rah stays friendly: every grave
  is reached outside 962 (section 6 point 6 gives the nine positions).
- "Nine graves": for each grave: `walk_to` it, `.gm off`, `click` (the opening's cast, mark `oN`), loot read at oN+6, close; any raised
  unit is killed (gated, FALLBACK) before the next. Checks: GV1, GV2 (mn 3 of 9), GV3; FERR.

**zf-tablet** (TK1-TK3), timeout 160
- Setup: new instance, lab proof at Bly (setup moves), `.go xyz 1797.5 857.6 8.7 209` (3 yd from the tablet), Theka's area clear
  (FALLBACK, Theka included, so his path never crosses).
- "No quest": `.quest remove 2936` if present, the quest Lua (mark `q0`); no click: the tablet takes none without the quest (9.2). Check: TK3.
- "Quest": `.quest add 2936` (FALLBACK), click (mark `t1`), `gossip_read`, the quest Lua at t1+3. Checks: TK1, TK2.

**zf-arena** (AZ1-AZ14, AZ16, AZ17, AZ19, AZ23), timeout 720
- Setup: new instance, `.go xyz 1480.0 1011.0 12.2 209` (3 yd from Razjal), lab proof at Razjal (premise E
  `npc_champion_razjal_the_quickAI|CreatureEventAI`), `gossip_read` (AZ1).
- "Challenge": choose the option (mark `ch`), a second click at ch+2 (AZ2); hold in melee on whoever attacks; `hp_to` Kath'zen 48 % at
  ch+20 (AZ9), hold to ch+78. Checks: AZ2-AZ5, AZ8-AZ10.
- "Reset": `.gm on` at ch+80 (mark `rs`), hold 15 s, `gossip_read` at Razjal, `.npc info` at Kath'zen. Check: AZ19.
- "Pause": hold to rs+80 (D8: the old timers run out), `.gm off`.
- "Challenge again": choose (mark `ch2`); Kath'zen gated kill at ch2+16 (mark `kz`); Juthza gated kill (mark `jz`). Checks: AZ6, AZ7.
- "Sands": `pick('Champion Razjal the Quick')`, `hp_to` 48 % (mark `h48`), the yell marks `s`; `.list auras` at s+3, One's swing from s+5
  (`.damage 1` starts it, mark `hd` when it runs, held 4 s; AZ12), shot `sands` at s+12, `.combatstop One` never (the scorpids hit One), `.list auras` at
  s+29. Checks: AZ11-AZ14, AZ16.
- "Final": `hp_to` 8 % (mark `h8`), hold 6 s, gated kill. Check: AZ17; FERR from Setup.

**zf-razjal-death** (AZ11, AZ18), timeout 300 (ar24d's steps, both worlds)
- Setup as zf-arena. "Challenge": choose, gated kills of Kath'zen and Juthza as they come. "Sands": `hp_to` 48 % (the yell marks `s`).
  "Death": `.die` at s+6 (FALLBACK: he is immune), "Respawn": `.respawn` (mark `r`), `.modify faction 14`, One's melee a press a second
  (ar24d). Checks: AZ11; E One's hit in r..r+8 (AZ18).

**zf-velratha** (VE1, VE2), timeout 200: Setup at her path's point 1698.2 1210.7 (`.go xyz` 3 yd off), pull (mark `p`), `wait_for` wire
`seen 7785` (timeout 30, mark `wd`), lab proof at the ward (premise E `ward_zumrahAI|TotemAI`), hold 16 s, gated kill (4794 HP).

**zf-antusul**, **zf-theka**, **zf-executioner**, **zf-zeljeb** (`plain_boss`): Setup at the spawn (`.go xyz` 3 yd off, the pack dies,
FALLBACK), pull (mark `p`), the `hp_to` steps each row names (74 / 59 / 29 / 24; 29; none; 49), hold windows, gated kill (`health_max`
from 1.1). Zel'jeb's death line by mark `k` at the kill.

**zf-ukorz** (UK1-UK4, UK6, UK8): Setup as zf-reload's (phase 8 by GM, Weegli's option, the yell), then `walk_to` up through the broken
door to 1735.0 1022.0 54.9 (a `reached` read); pull both (mark `p`), Ruuzlu gated kill first, Ukorz `hp_to` 59 and 29, gated kill;
"Flame": `walk_to` the Flame (1724.1 1029.1), `gossip_read`, choose, `GetItemCount(41685)`.

**zf-sezzziz** (SN1, SN2, NK1): `.npc summon 7275` and `.npc summon 7796` (FALLBACK: both come only with wave 3; quoted), each pulled,
held 20 s, Sezz'ziz `hp_to` 14 % (mark `h14`), gated kills.

**zf-rares** (RA1-RA3): `.npc summon 10080`, `10082`, `10081` in turn (FALLBACK: pooled 25 % / 30 % and no local spawn of 10081),
`hp_to` 14 % each (mark `h14`), gated kills.

## 6. Open SELECTs (the lab, read-only)

The questions are in the port notes; the answers go to
the port notes and then to a section 6.1 here. Points, in short:

1. `creature_template` 7604, 7607, 7788, 7796, 62496-62498, 7785, 7271, 7273 on each world: which carry the package.
2. `instance_data_slot` WHERE `map` = 209 (the flags 4 / 0 the L rows rest on).
3. `gameobject_spawn_state` WHERE `guid` = 27086, and `gameobject` 27086's `state`.
4. `conditions` the package uses (`INSERT IGNORE` entries another package may have written first).
5. `creature_ai_events` 2090101 and the rows on 7273, 7271, 7286, 7276 (GZ3, ZM5, ZM6).
6. The cages' and graves' `gameobject_scripts`, `gossip_scripts` 760401 / 760701 / 6249801, `areatrigger_generic_script` 962; the nine
   graves' positions (zf-graves stays out of 962).
7. `event_scripts` 2488 / 2489, `gameobject` 27140 / 209001, `gameobject_template` 141832 / 20901, `lock` 459 (the mallet; can the gong
   ring twice).
8. `lock` 420 (the cage key) and `gameobject_template` 146084 / 144065.
9. `npc_text` / `broadcast_text` of 1511, 1513-1517, 1653 and the menu 62498 (the menu reads).
10. `creature_spells` 72710 / 77950 / 72730, `creature_spells_scripts` 2091502, `gossip_menu` 1053 / 1653, `gossip_menu_option` 1053.
11. `health_max` of every boss of 1.1 on the worlds (the gated kills).
12. The rares: `creature` / `pool_creature` 1501 / 1502 and any 10081 spawn.
13. `areatrigger_*` / `scripted_areatrigger` 1447.
14. `map_template` 209 `script_name` per world, and `spell_template` 10731, 11086, 11087, 11088, 33007 (what 10731 raises; the ward's
    aura period).

`Instance.UnloadDelay` is known (20000 on i2 / i3, 1800000 on i1 / w1 / w2): no SELECT.

## 7. Notes for the first runs (guesses, said)

- PY4: Weegli walks ~34 yd from the cages to point 1; the 45 s `wait_for` is generous. ar24's -232110 saw his door run near instant in the
  lab (Ukorz 0.2 s after "Ok, here I go!"): CR3-CR7 windows open at `wo`, not at a walking time.
- PY6 / PY7: with the `.god on` One taking hits, the crew may engage first; the clauses take any `attack start` by the five wave entries
  and by any crew member.
- PY9 / PY10: wave 3 must not die inside 5 s of wave 2 (on a rows world 2090015 would skip phase 7: 2090014's +5 gate reads 6). Hence one
  sweep for wave 2 and a 12 s hold.
- CR5 / L2 (D11): the clause expects `GO State: 2` on both worlds. C++ gives 2 (alternative door use, `DoUseDoorOrButton(door, 0, true)`
  from state 1; the instance repeats it on load, `inst:203-204`); rows follow. ar24's C++ runs of 4-6 Oct read 1 -> 2 live. The old
  reading "C++ 0" was wrong. On a rows world a click on the door after the event closes it, while the C++ ignores it: no card clicks
  the End Door after the event.
- GZ4 (D12): whether a `DisappearAndDie`d creature reaches the client as `seen` is a guess; if the C++ run shows `seen 7273` twice, the
  clause becomes F `attack start by 7273` after g2 (the second never fights). If the gong is gone after the first ring (event 2488's
  guid 209001 is a twin for an hour), the step is "nelze posoudit" and section 6 point 7 says why.
- ZM5 / ZM6: what 10731 does (raise from 128403, or a self-buff) is not known here (section 6 point 14); ZM6 is a guess.
- ZM9 (D14): a45's `seen 7786` mn 3 within 22 s held on both worlds; mn 2 in 16 s is inside it.
- AZ9 / AZ11 / AZ17: the client's percent rounds up (i3-20261024-132016): push to 48 / 8, and let the yell end the push (ar24d).
- AZ18: the kill clears One's target (i3-20261025-015623); pick the corpse by name a frame later; a press a second for the melee
  (i3-20261025-020939).
- AZ19: the C++ reset despawns the scorpids after 8 s; with none alive (AZ19 comes before the sands) only the three's reset is read.
- The 17 cards make 17 new instances: at most 5 an hour per account, so the lab spaces them.
- A `creature_ai_*` change on a lab world needs a world restart before the next run (trt `type5-skip-missing` README, 4966d01e).

## 8. Coverage check (Opus, 2026-11-01)

Board task ZF1 box 1. An independent inventory of map 209 from the base SQL and the updates: every `creature` entry with a script name,
an EventAI, a spell list, a path, a group or a pool; every `gameobject` with a script, lock, event or spawn state; `areatrigger_template`,
`areatrigger_teleport`, `areatrigger_involvedrelation`, the generic areatrigger script, `event_scripts` 2488 / 2489, `instance_data_slot`;
against the module C++ (11 names) and the d6 as_rows and tablet/ward packages at 69ebb79f8.

### 8.1 Every row to its card

| Rows | Card |
|---|---|
| PY1-PY12, CR1 (8), CR3-CR8, CR16 | zf-pyramid |
| CR1, CR2, CR5-CR7, CR9-CR15, CR19 | zf-bly |
| PY13, PY14, CR18 | none (U) |
| PY15, CR17 | none (M: the same on both / D3 no clause) |
| GZ1-GZ5, GZ7 | zf-gahzrilla |
| GZ6 | none (U) |
| ZM1-ZM12, ZM15 | zf-zumrah |
| ZM13, ZM14 | none (U) |
| GV1-GV3 | zf-graves |
| GV4, GV5 | none (U) |
| GV6 | none (M, a 9.9 % draw) |
| TK1-TK3 | zf-tablet |
| AZ1-AZ14, AZ16, AZ17, AZ19, AZ23 | zf-arena |
| AZ11, AZ18 | zf-razjal-death |
| AZ15, AZ20-AZ22 | none (U) |
| AS1-AS7 / TH1, TH2 / UK1-UK4, UK6, UK8 / EX1, EX2 / SN1, SN2, NK1 / ZJ1-ZJ4 / VE1, VE2 / RA1-RA3 | zf-antusul / zf-theka / zf-ukorz / zf-executioner / zf-sezzziz / zf-zeljeb / zf-velratha / zf-rares |
| AS8, UK5, UK7, EX3 | none (U) |
| L1-L3, L6, X1 | zf-reload |
| L4 | none (M, nothing a reload adds) |
| L5 | none (U) |
| T1, T3-T7 | none (M: trash, objects; the same rows on both worlds) |
| T2, T8, X2 | none (U) |

### 8.2 Verdict per card

| Card | Verdict |
|---|---|
| a37, a37i3 | remove: a two-mode card and its world twin; the gong and Gahz'rilla move to zf-gahzrilla, the scorpid count to zf-arena |
| ar24 | remove (rewrite): two mechanics in one card; Bly to zf-bly, Weegli's door to zf-pyramid (played), the arena to zf-arena |
| ar24d, ar24dc | remove (merge): a rows / C++ pair; one card zf-razjal-death keeps their reads |
| a45, a45c | remove (rewrite): a rows / C++ pair; the tablet to zf-tablet, the ward to zf-zumrah with a premise naming either class |
| a37k3, a37k3b | remove (rewrite): a module unload and a server restart; the waves to zf-pyramid, the load to zf-reload (the instance's own unload) |
| zf-pyramid, zf-bly, zf-gahzrilla, zf-zumrah, zf-tablet, zf-arena, zf-razjal-death, zf-reload | new (rewrites of the nine under the one-card rule) |
| zf-graves, zf-velratha, zf-antusul, zf-theka, zf-ukorz, zf-executioner, zf-sezzziz, zf-zeljeb, zf-rares | new (no old card covered them) |

### 8.3 Facts the check corrected

- The as_rows header (`rows:10`) says "Map 209 keeps the Ward of Zum'rah and the Tablet of Theka (the core)": stale since AM2 (`tw:1-3`:
  both moved into mod-zulfarrak; their rows are the separate `zulfarrak_tablet_ward_as_rows.sql`).
- ar24's note that `.debug instancedata 3` reads 0 on a C++ world is stale: the fork's `GetData` answers slot 3 now (`inst:216`).
- The C++ arena keeps no slot: `.debug instancedata 5` reads 0 on a C++ world whatever the arena does; slot 2 likewise. Only the rows
  write them. No card reads them.
- The pyramid's wave trolls have no base spawn on map 209: the rows' 150 yd "none alive" test (D2) cannot be held up by standing trash.
- Gahz'rilla's C++ guard is a member: it works inside one instance life and is not saved (nor are the rows' slot 2, flags 4): equal.
- a45 / a45c's world line forbade `ward_zumrahAI` on rows; under the premise names either class.
- The old cards' outside point (Dustwallow, -4708 -3727 54) is not Zul'Farrak's door; 1.3 uses 922's target.

### 8.4 Rows defects and open questions

- **D11** (settled): the End Door reads `GO State: 2` on both worlds. C++ gives 2 (alternative door use); rows follow; the real defect
  was the spawn-state row 27086 acting on C++ worlds, fixed in zf-rows 6e9dc122 with condition 10531017. On a rows world a click on the
  door after the event closes it, while the C++ ignores the click: a card must not click the End Door after the event.
- **D13** (rows, a maintainer note): the package gives 7788 and 7796 `ai_name` EventAI on every world that carries it, a C++ world included
  (no script name protects them). Harmless in behaviour (their only added rows never pass there), but it changes the C++ world's data.
- **PY15** (both, a note): a second cage clicked during the waves sets slot 1 back to 1 on both worlds (`zf:240` on every use; 2090001 p0
  on every cage) and the event stalls until Weegli's next point-1 arrival. Not a parity defect; a module and rows question for later.
- Module defects (C++, not cards):
  - `zf:328-345`: Weegli's phase-8 heal dereferences Oro, Murta, Bly and Raven (`GetCreature(...)->IsAlive()`) without a null check;
    a crew member whose creature is gone (despawned, not just dead) crashes the world thread.
  - `zf:353-366`: the same in the crew assist (`pOro->SelectHostileTarget()`, ...) on every update while Weegli fights before phase 8.
  - `arena:117-133`: `CastZeroCostHellfire` allocates a new `SpellEntry` per cast and never frees it (a leak per Razjal fight).
  - `zf:577-578`: `SAY_ZUMRAH_YELL` / `SAY_ZUMRAH_KILLED` are declared and unused (the base EventAI says them): dead code.
  - `inst:188-193` with base `creature_ai_events` 2090101 (round 1, 9.2): on a C++ world the second gong ring's Gahz'rilla runs her
    SPAWNED rule 2090101 (33007 -> event 2489, six MOVE_TOs) in `Unit::AddToWorld`, before `OnCreatureCreate` kills her with
    `DisappearAndDie`; each queued MOVE_TO then logs `SCRIPT_COMMAND_MOVE_TO (script id 2489) call for a nullptr or non-creature source`
    (6 lines, 1 s apart, from ring 2 + 2.5 s). The rows world gates 2090101 on slot 2 = 0 (209053, B198); the module's `GetData` has no
    case 2 and reads 0, so the gate cannot hold there. Fix (module): `GetData(2)` answers 1 once `GahzRillaEncounter` is IN_PROGRESS,
    with the 2090101 gate 209053 on the C++ world too. The C++ world's GZ3 FERR stays red until then; the walk itself (`move 7273`) is green.
- D1-D10, D12, D14-D16 are known differences with no failing read (the windows and the `hp_to` steps hold both; D5, D9, D16 are U).

### 8.5 Rules carried in from the BFD, RFK, WC, SFK, RFD and Uldaman reviews

| Lesson (source) | In this spec |
|---|---|
| a card tests only its own mechanic (BFD 9.1, RFK review) | the door in zf-reload and zf-ukorz is a premise; the waves are only zf-pyramid's |
| a world premise accepting either line (RFK 9.1) | every "both" card; the ward `ward_zumrahAI\|TotemAI` (a45's forbid dropped) |
| the lone level 60 warrior One (SFK 9) | `.god on`; ZM13, UK5, UK7, EX3, AZ22 U |
| NPC auras by `.list auras`, the form `id: S eff: 0 type: ` (RFK 9.1) | AZ11, AZ16 |
| walk into reach before a click (RFK round 2) | the cages, the gong, the graves, the tablet, the menus, the Flame |
| `.combatstop One` after sweeps (RFK round 2) | the waves, every pack kill |
| spell-form GM hits `.damage N 1 585`, small steps | every gated kill and `hp_to` |
| windows bounded by marks inside their step; chat-only lines take anchor_log chat (SFK 9) | `cg`, `oh`, `s1`-`s3`, `wo`, `d1`, `bo`, `at`, `zp`, `wd`, `ch`, `s`, `h8` |
| triggered spells read as `X by Y`, not `start` (WC) | 10731, 11089, 11895, 15716, 52695, 11684 |
| `pick_alive` past corpses; `until` on `UnitName('target')` (a44, WC 9.1) | the waves, the arena's three |
| the lint's lab proof opens every Setup (SFK 8.5) | every card |
| at most 5 new instances an hour (BFD round 2) | section 7: 17 instances |
| a load inside a card through the unload delay, a marker and a control step (bfd-, sfk-, rfd-, uld-reload) | zf-reload |
| only slots the C++ `GetData` answers (this sheet) | 1, 3, 4; never 2, 5, 6 |
| no `.go` past a door the card has not opened (feedback "card plays like a player") | zf-ukorz and zf-reload open the End Door by Weegli first |
| the old cards' reads kept where they measure the C++ (RFD 2) | ar24's menus, timings and door read; ar24d's death read; a45's tablet and ward reads |

### 8.6 The gaps checklist (`agent-wiki/gaps-checklist.md`), the ten questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | every M row names a read a wrong world or a broken script changes (a slot value, a line, a `seen`, an attack start); the F clauses (PY1, GZ1, AZ2, AZ13, ZM12) fall on a script that fires too eagerly |
| 2. GM-set vs played | played: the cage, the waves, Weegli's option and the door (zf-pyramid), the sanctum, the gong, the graves, the tablet, the challenge. GM-set: the phase in zf-bly / zf-reload / zf-ukorz (ar24's FALLBACK), the key and the mallet, the rare and wave-3 summons, Razjal's `.die` |
| 3. places a player cannot reach | the menus through the cage bars (ar24 read them); every `.go` is outside a door or at a spawn; zf-ukorz walks through the broken door |
| 4. which world | the lab proof premise in every "both" card |
| 5. shortcut kills | the waves by `.aoedamage` (the phases are read, not the fights); every boss to its thresholds by `hp_to`, then a gated kill |
| 6. anchored windows | every window hangs on a mark set by `wait_for` or the act itself (`oh`, `d1`, `wd`, `s`), not on counted seconds from Setup |
| 7. scaled | nothing scaled |
| 8. what the card does not see | the five E shots (stairs, betrayal, gahzrilla, ward, sands) |
| 9. console errors | FERR from Setup in every card; zf-gahzrilla forbids a37's MOVE_TO error |
| 10. staleness | `depends` = the module, `rows:ZulFarrak`, `trt:crates/trt/` |

## 9. Review

### 9.1 Opus review (ZF1 box 2, 2026-11-01)

The builder's `zf_cards.py` (5fc964934; the old folders were removed in edbdf2a63) was read against these sources:
- sections 1.1-1.15, 5.1, 6 (the lab’s answers in the port notes), 7 and 8;
- the gaps checklist;
- mod-zulfarrak (fork/1181dev);
- the base dumps, the updates and the d6 rows (c25b4364f).

The fixes are in the generator, and the cards were regenerated from it:
- lint-cards: 0 errors;
- `play --dry`: ok on all 17;
- `cases list --index`: INDEX unchanged.

**Findings fixed**

1. **zf-zeljeb could not pick its boss.** Entry 62495 is "Zel'jeb the Ancient" in the base and in update 20260510092659.
   `TargetByName('Zel\'jeb', true)` is an exact match, so `pull`, `hp_to` and `kill` would never have selected him. The card would
   have stopped at "nelze posoudit" on every world. The fix: the pick name is now the template's.
   The other pick names were checked against `creature_template` (base and updates) and are right. The headers no longer call
   them guesses. The names checked: Antu'sul, Theka the Martyr, Sandfury Executioner, Shadowpriest Sezz'ziz, Nekrum Gutchewer,
   Chief Ukorz Sandscalp, Ruuzlu, Sandarr Dunereaver, Dustwraith, Zerillis, Hydromancer Velratha, Witch Doctor Zum'rah,
   Gahz'rilla, Kath'zen the Brutal, Juthza the Cunning, Champion Razjal the Quick, Sergeant Bly, Weegli Blastfuse, Ward of Zum'rah.
2. **`near_lua` read the target in the same chunk as its `TargetByName`, then cleared it.** This hit zf-pyramid's Weegli and
   zf-ukorz's Ruuzlu.
   - `CheckInteractDistance` in that chunk reads the previous frame's target (b306k).
   - Each pass ended with `ClearTarget()`, so the next pass started with no target.
   - So the `until` could stay false and say its FALLBACK hop on every pass.
   - zf-ukorz's `near=` premise ran the same body in one chunk, so it could only be "nelze posoudit".

   The fix:
   - A pass that finds another target selects the unit and returns false.
   - The next pass reads `CheckInteractDistance(...) ~= nil`. The call gives 1 / nil, not true / false.
   - The selection stays.
   - Weegli is picked before his `until`, so a walk that arrived is read on the first pass, with no hop.
   - The `near=` premise reads the selection the `until` left.
3. **zf-ukorz's climb was a 314 yd `walk_to`.** It ran from Bly's cage (1882.9 1299.3) to 1735 1022. That is over walk_to's 150 yd
   cap, so the client refused the walk and walked nothing. The GM hop always fired, yet the card said the player walked up. 5.1's
   "walk_to up through the broken door ... a `reached` read" cannot be played as one leg.
   The fix: three legs a player walks, then the marked FALLBACK hop past the door. The legs end at the top of the stairs, at
   Weegli's place and at the broken End Door (1856 1146). The platform is 169 yd past the door. No clause reads the legs, because the
   floor past BELOW_AT is not proven (see the first-run notes). The card's estimate grows by 30 s.
4. **ZM4 opened its window after the walk up to Zum'rah.** The yell is now read for 16 s from mark `zw`, which comes before the walk.
   The builder feared an aggro at the trigger. It does not happen:
   - his template carries IMMUNE_TO_PLAYER (`unit_flags` 33088);
   - 727101 lifts that flag only at his aggro;
   - the sanctum's C++ and rows set the faction only.

   So the GM hit is the pull. The wider window holds in either case.
5. **NK1 read "any cast by 7796".** List 77960 has one spell, Fevered Plague 8600. Its first cast comes after 6-16 s, then every
   16-21 s. The base and update 20260510092659 agree. NK1 is now `EC(8600, 7796)` in np..np+24, so a wrong world that casts something
   else no longer passes.
6. **CR15 read the cast start only.** Power Word: Shield 11974 is instant. The clause now takes `start|spell 11974 by 7608`, as `EC`
   does for every other cast.

**Per card**

| Card | Verdict |
|---|---|
| zf-zeljeb | fixed: 1 |
| zf-pyramid | fixed: 2 (Weegli's `until`) |
| zf-ukorz | fixed: 2, 3; header names confirmed |
| zf-zumrah | fixed: 4 |
| zf-sezzziz | fixed: 5 |
| zf-bly | fixed: 6 |
| zf-antusul, zf-theka, zf-executioner, zf-rares | header only: the names are confirmed |
| zf-gahzrilla | no change. GZ1 is weak (below). GZ4 stays a first-run guess |
| zf-reload, zf-graves, zf-tablet, zf-arena, zf-razjal-death, zf-velratha | no finding |

**The builder's departures and guesses, judged**

| Departure or guess | Verdict |
|---|---|
| `.go creature <guid>` hops: Bly 81555, Velratha 81570, Theka 81463, Executioner 81552, Zel'jeb 2589561, the arena's 81611 | Right. Each is a quoted setup hop into a new instance, to the unit's live spot, past no closed door. 81611 is a Sandfury Blood Drinker (5649), 102 yd from Razjal, outside the arena |
| Aggro-yell windows of 16 s from the step mark | Right. After the mark come `.gm off` (2 s), a pick (8 s at most), 0.5 s, then the hit. The aggro falls before s+11, inside the step |
| AZ2 read as `npcFlags: 0` | Right, and a stronger read than a click. C++ `DoAction(ACTION_ARENA_START)` removes UNIT_NPC_FLAG_GOSSIP (`arena:492`). Rows 6249801 p3 is cmd 4, field 147, value 1, mode 2. Both leave 0. `.npc info` (string 539) prints the live UNIT_NPC_FLAGS, and its line does not collide with "Faction Template:" (542) |
| GM summons in zf-sezzziz and zf-rares | Right as a quoted FALLBACK. Sezz'ziz and Nekrum come only with wave 3, which is zf-pyramid's. The rares are pooled (25 % / 30 %), and 10081 has no spawn |
| Pick names | Right, except Zel'jeb (finding 1) |
| GZ4: `seen 7273` max 1, and F `attack start by 7273` in g2..g2+10 | Kept as a first-run guess. C++ `DisappearAndDie` runs inside `AddToWorld`, before the map's visibility pass, so the unit is dead with no corpse when it would be sent: likely never `seen`. Rows 727311 (event 11, cmd 18) despawns her at her first update, so she is likely seen for a tick. If the C++ world reads 1 and the rows world 2, that is D12 showing. By the parity rule (A16) it is a rows defect: file it, do not loosen the clause. The forbid holds: the first Gahz'rilla ends her walk 73 yd from the gong and goes for One only after the hop (a37, i1-20261014-070549), which comes after g2+10 |
| GZ: the second ring as a `use` | Right. With customAnim the gong stays READY (no `go~`), so nothing on the wire proves a ring. A second click the client refused would leave GZ4 green on nothing. The server-side `use` checks no lock for a GOOBER, so it surely reaches event 2488. The first ring is the player's own click with the mallet |
| GZ1 / PY1: the click without a key | Kept, weak. The cages (flags 32) and the gong (flags 0) carry no GO_FLAG_LOCKED, so the cursor lights up. The client then refuses locally, for want of the key item of lock 420 / 459, and sends no packet. Both forbids are held by the client, as Uldaman's IR4 is, and alike on both worlds |
| ZM4 | Fixed (finding 4) |
| ZM6: what 10731 raises | Kept as a guess (section 7; the lab’s point 14). Map 209 has no static 7286 / 7276 spawn, so a `seen` can come only from 10731 or from a grave |
| ZM9: at least 2 in 16 s | Right. It is inside a45's proven 3 in 22 s on both worlds (D14) |
| GV2: at least 3 of 9 in 250 s | Right. The "other zombie" guess is settled: map 209 has no static 7286 / 7276, and Zum'rah stays friendly outside 962. A chance red is 0.2 % |
| CR15 | Fixed (finding 6). The anchor on Murta's first attack start stays a first-run read: his aggro cast and his attack start share a tick |
| NK1 | Fixed (finding 5) |
| `walk_to` reach to Weegli, Ukorz and the Flame | Weegli: right. TOP_AT to BELOW_AT is 69 yd, and finding 2 fixed the `until`. Ukorz: fixed (finding 3). The Flame: right. The point 1726 1029 is 1.9 yd from GO 5025115 and about 10 yd from where Ukorz dies |
| `CheckInteractDistance` index 3 / 4 | Right. In 1.12, index 3 is the duel distance (about 10 yd) and index 4 the follow distance (28 yd). The reads were broken by the chunk (finding 2), not by the index |

**First-run notes for the lab**

- zf-zeljeb: the pick is now "Zel'jeb the Ancient". A red pick now means the unit is not there, not a wrong name.
- zf-ukorz: One walks the three legs as GM. They may stop at the stairs or at the door ("blocked at" in trt.log). That is no red,
  because the marked hop follows. Report how far the legs got: a door leg that is reached proves the broken door is passable.
- zf-pyramid: after the walk to BELOW_AT, Weegli's `until` should pass on its first try, with no `.go xyz` said. A hop said there
  means the walk stopped short.
- GZ4: report the count of `seen 7273` on each world. C++ 1 with rows 2 is D12: file it. C++ 2 turns the clause into the forbid alone.
- CR15: if Murta's `spell 11974` comes a tick before his attack start, the anchored window misses it. Report both timestamps.
- The 17 cards open 17 new instances, and an account gets at most 5 an hour. zf-reload runs on i2 / i3 only.
- This review made no DB read. Its facts come from the base dumps, the updates, the d6 rows, the C++ and the lab’s answers.

### 9.2 Round 1 (ZF1 box 5, 2026-11-01)

the lab’s round 1 under `tortoise-runs/`: rows i3-20261101-221354 and i3-20261101-223158; C++ w2-20261101-221330, w2-20261101-223136
and w2-20261101-223824; zf-reload i2-20261101-222159; zf-gahzrilla after the dll swap w2-20261101-224545. Green on both worlds and
left alone: zf-executioner, zf-rares, zf-theka, zf-velratha, zf-reload. "Rejudged" means `rejudge_a_new` on the old run with the new
card (window moved or widened only); "round 2" means the actions changed, so only a new run can judge it. Wire lines are in the card's
`wire.log`, the run folder named first.

| Card / check | Evidence | Cause | Fix | Status |
|---|---|---|---|---|
| zf-pyramid PY2 (`go~` of the cage) | i3-221354 wire 515: the cage opens 22:16:29.995, mark `cg` 22:16:24.940; w2-223136 wire 1194 | Wilfred's key is Unlocking 10738, a 5 s cast; the 5 s window closed with the cast | `go~` within 8 of `cg` | rejudged green, both worlds |
| zf-pyramid PY2 (`idat` 1) | i3-221354 trt.log 2844 `Instance data 1 = 0`, read at `cg`+3 | the read came before the cast ended | `w(7)` after the click, before mark `i1` | round 2 |
| zf-pyramid PY5 | i3-221354 wire 568: the wave is seen 22:16:43.939, mark `oh` 22:16:44.056 | the wave lands 0.1 s before the mark it was anchored on | `wave_seen` after `cg`, within 50, mn 10 | rejudged green, both worlds |
| zf-pyramid PY6 / PY7 | i3-221354 wire 661 `attack start by 7787 on 7606`, 666 `attack start by 7604 on 7787` | the trolls go for the crew and the crew for the trolls; the clauses read only `on player` | `WAVE_ANY` / `CREW_ANY`: an attack start by the unit on anyone | rejudged green, both worlds |
| zf-pyramid CR16 | 0 casts of 8858 on both worlds | Bomb 8858 has range index 54 (5-30 yd) and Weegli holds in melee; no world can cast it there | clause dropped; the row is U | U |
| zf-bly CR14 | i3-221354 wire 504 Bly's attack start 22:25:31.046, wire 530 attack stop .164; w2-223136 wire 1195 -> 1211 | Bly turns hostile and drops his attack at once: no threat from One, so no Shield Bash. Both worlds, so no D | One swings at the hostile Bly (`until` hostile, `.damage 1` starts the swing, `until trtSwing`) before the read | round 2 (rejudge still red, as expected) |
| zf-zumrah ZM5 | i3-221354: the first risen dead seen 4 s after `zp`; w2: 5 s | 10731 Awaken Zul'Farrak Zombie is hidden (attributes 0x80, effect 86 on GOs), so no `start 10731` line; the 30 % line is START_SCRIPT 10747, not a chat line the card reads | E `seen 7286 hp` or `seen 7276 hp` within 8 of `zp` | rejudged green, both worlds (the Fight step is U only for the eyes clause ZM15) |
| zf-graves GV3 | i3-221354 wire 793 `target 7286 -> player`; 35 melee lines, 7 target lines, no `attack start` | the raised come up already fighting: no attack start packet | E melee by or target from 7286 / 7276 on the player (the attack starts kept) within 250 of `o1` | rejudged green, i3 and w2-223824 |
| zf-graves forbid_err (w2-223824 only) | the console's `SCRIPT_COMMAND_MOVE_TO (script id 2489)` at 22:39:42 | the shared w2 world logged zf-gahzrilla's 2489 errors (below) inside this card's window | none on the card | not a card defect |
| zf-ukorz UK8 | i3-221354 trt.log 7169 ``attempt to call global `GetItemCount'``; w2 trt.log 2785 | benilla's 1.12 Lua has no `GetItemCount` | `BAG_COUNT`: bags 0-4, count of `item:41685:` links | round 2 |
| zf-razjal-death k1 | i3-221354 lua.log 6 `k1 Champion Razjal the Quick dead=1` | `UnitIsDead` returns 1 / nil, not true / false | read `dead=1` | rejudged green, both worlds |
| zf-arena AZ12 | i3-221354 wire 1238 / 1239 22:19:21.215: `.damage 500 1 585` hits for 500 and 13236 falls; w2-221330 wire 1895 / 1896 22:17:42.054 | the GM `.damage` spell form goes through `SpellNonMeleeDamageLog` (Commands.cpp:3080), which has no immunity check; melee checks it | One swings (`.damage 1` starts it, mark `hd`, held 4 s); E combat `Champion Razjal the Quick is immune` within 5 of `hd` | round 2 |
| zf-arena AZ13 / AZ16 | i3-221354 wire 1308; w2-221330 wire 1970: the release attack start 21.5 s after mark `s` on rows, 22.8 s on C++ | the core's script schedule runs in whole seconds (Map.cpp:2552 / 2570) and mark `s` lags the gate by up to a second; both worlds land in 21-23 s | AZ13 F s+1..s+20; AZ16 E s+20..s+28 | rejudged green, both worlds |
| zf-antusul AS6 | i3-221354 wire 1247 `start 11895 by 8127` 22:22:27.370; the run's timeline has `b29` 22:21:28.392 and `b24` 22:22:48.902 but no `h29` | the heal lifts him over 29 %, so the `h29` anchor may never come | E `11895 by 8127` between `b29` and `b24` | rejudged green, both worlds |
| zf-zeljeb (kill) | i3-221354 wire 399 `seen 62495 ... auras: 52694`; `.damage 500 1 585` at 22:22:01.421 lands as wire 571 `(-50)`, wire 580 `(-2830)` likewise; trt.log 5117 aborted, `wait_for` line 96 | Ancient Embalming 52694 cuts physical damage to a tenth; the GM hits are physical | `GM_FIRE` = `.damage %d 2 133` for the push and the kill | round 2 |
| zf-tablet | i3-221354 trt.log 3049, w2-223136 trt.log 2942: aborted, no service on gameobject 27094 | the tablet has flags 4 (INTERACT_COND) and no quest activation: with no quest the cursor stays a plain pointer and the click has nothing to do | "No quest": `.quest remove` and the quest Lua only (TK3). "Quest": click, `gossip_read` (TK1), quest Lua (TK2) | round 2 |
| zf-sezzziz SN2 | i3-221354 wire 537-540: 2884 -> 2634 -> +271; the lowest 2634 / 9654 (27 %); w2-221330 wire 1206-1209 | Renew's HoT (+271) outpaced 250 every 2 s, so he never reached 15 % | the push hits for 450 | round 2 |

**zf-gahzrilla and the 2489 console error** (w2-20261101-224545, coordinator's question). The console logs six
`SCRIPT_COMMAND_MOVE_TO (script id 2489) call for a nullptr or non-creature source` from 22:46:59.083 (console.log 87-89), 2.5 s
after the second ring `g2` (22:46:56.563). The first ring's Gahz'rilla walks out (wire 1370 `move 7273 walk to 1672.7 1195.9` at
22:46:52.064), so GZ3's move clause is green; only its console forbid and FERR are red. Cause: the second ring summons a second
Gahz'rilla; her SPAWNED rule 2090101 casts 33007 and queues event 2489 in `Unit::AddToWorld`, before the module's `OnCreatureCreate`
kills her with `DisappearAndDie`, so each queued MOVE_TO finds no source. It is a C++-world defect (the module plus the base row), not
a card defect, and it does not cause GZ3's walk to fail. The rows world is covered by the 2090101 gate 209053 (B198). Fix (8.4, not
made here): the module's `GetData(2)` returns 1 once the GahzRilla encounter is IN_PROGRESS, so the gate 209053 holds on the C++
world too. The card stays as it is.

**Arena rows verdict (AZ13 / AZ16 red on rows only).** Not a D, and no rows defect. Rows release the champion 21.5 s after mark `s`,
C++ 22.8 s; both schedules run on the core's whole-second script clock and the mark itself lags. The old window s+22..s+28 cut
between the two. With the windows at s+1..s+20 (F) and s+20..s+28 (E), both worlds are green on the same runs.

**Defects found** (none in the rows package):

- the 2489 errors above: C++ world, module plus base row 2090101 (8.4).
- the GM `.damage` spell form passes immunity (Commands.cpp:3080): core behaviour; cards that test immunity must swing.
- Bly's attack start without threat, dropped at once, on both worlds: no Shield Bash unless the player has threat. It is shared, so
  no D; the card now builds threat first.

### 9.3 Round 2 (ZF1 box 5, 2026-11-01)

the lab’s round 2: C++ w2-20261101-231722, rows i3-20261101-231745; zf-bly again on C++ w2-20261101-233956 (cards 4ab005cd3, ZF3 dll).
Green on both worlds and left alone: zf-pyramid, zf-ukorz, zf-zeljeb, zf-tablet, zf-sezzziz, zf-zumrah, zf-graves, zf-razjal-death,
zf-antusul. trt.log times are UTC, an hour behind wire.log and console.log.

| Card / check | Evidence | Cause | Fix | Status |
|---|---|---|---|---|
| zf-arena AZ12 (mark `hd`, both worlds) | w2-231722 trt.log 3208 `face target ... (35.6 yd)` at melee on, 3211 `say .damage 1`, 3228 One in reach (3.5 yd) only at 22:21:38.770, 3232 `One was not auto-attacking`; wire 1897 `move 62498 run to 1512.2 1016.1`, 1910-1913 `start 6603 by player`, `no targets`, the GM hit, no `attack start by player`; i3-231852 trt.log 7708 (35.6 yd), wire 1211-1215 the same | the sands teleport Razjal to the middle (`StartSandsIntermission`, farraki_arena.cpp:354-373, `NearTeleportTo(RazjalChannelPosition)` at :365; rows 2090023 cmd 6), 35.6 yd from One; Attack and `.damage 1` were pressed there, so no swing began; the `trtSwing` read only polls, and its 4 reads ran out while the hold was still walking in | One walks in first (`CheckInteractDistance('target', 3)`, every 0.5 s, up to 12 s), then Attack, `.damage 1`, mark `hd`; the shot moves before the hit, since the GM hit ends the channel aura (w2 wire 1914, i3 wire 1215 `aura- 62498 13236`); `n2` stays after the release | needs a lab run (actions changed; the rejudge of both runs leaves AZ12 unjudged as before, every other step unchanged) |
| zf-bly CR14 (C++ only; the swing check with it) | w2-231722 wire 1211-1219, `.damage 1` at 23:27:56.630: the crew and Weegli (`attack start by 7607`) aggro again, One's swing starts; console.log 150 23:27:56.723 `creature_respawn ... '81553'` (Weegli despawns); wire 1238-1248 23:27:56.729: Bly, Raven, Oro, Murta `attack stop`, `aura- 7608 11974`, every target `none`, `attack stop by player on 7604`. w2-233956 the same: wire 1214 / 1228, console 155 23:41:29.334, wire 1237-1245 23:41:29.358. Rows i3-232341 wire 539-546: no 7607 at the re-aggro, the crew fight on, 606 `start 11972 by 7604` | module defect, not the card: Weegli (guid 81553) is in Bly's creature group (`creature_groups` leader 81555, flags 6 = AGGRO_TOGETHER + EVADE_TOGETHER; w2 and d6 alike). One's hit pulls him back by `MemberAssist` (CreatureGroups.cpp:212-234, no faction check; `npc_weegli_blastfuseAI::AttackStart`, zulfarrak.cpp:310), which stops his point-2 run, so `disappear` despawns him (zulfarrak.cpp:436) and he leaves combat; `CreatureGroup::OnLeaveCombat` (CreatureGroups.cpp:115-134) evades every member, Bly too, before One's first real swing lands; with no victim Bly never reaches Shield Bash (zulfarrak.cpp:132). `swing refused: range` is One's first swing at 2.7 yd and comes on rows too (i3 wire 547): not the cause. Neither position nor timing | none on the card: CR14 red on C++ is the right verdict. Module fix (not made): in `npc_sergeant_blyAI` step 3 (zulfarrak.cpp:116-120) `weegli->LeaveCreatureGroup()` before `DoAction()`; or `npc_weegli_blastfuseAI` ignores `AttackedBy` / `AttackStart` while `destroyingDoor`, `runAway` or `disappear` is set | module defect (C++); rows green |
| zf-arena AZ12 round 3 (mark `hd`, both worlds; C++ w2-20261101-235056, rows i3-20261102-000055) | the walk-in worked on both: w2 trt.log 2948 `35.8 yd ... walks in`, 2963 `walked in ... to X 1508.7 Y 1014.7` at 22:55:09.397 (UTC), 2965 the shot, 2971 `say .damage 1` at 22:55:10.464; i3 trt.log 7884 (35.6 yd), 8048 `walked in ... to X 1509.7 Y 1014.1` at 23:06:23.287, 8065 the shot, 8084 `say .damage 1`. The swing still never started: w2 wire 1944-1948 `start 6603 by player`, `spell 6603 by player no targets`, the GM hit `melee by player on 62498 1 state 1`, `hp- 62498 (-1)`, `aura- 62498 13236`, no `attack start by player`; i3 wire 1294-1302 the same; w2 trt.log 2981 and i3 8318 `One was not auto-attacking`. The distance loop succeeded (in reach after 6 s on w2, 6 s on i3); the swing's 4 reads (`trtSwing`) ran out, so mark `hd` (set only by that read) never came. No immune line anywhere in either run (combat log only `You hit ... for 1`) | One's own swing does not start on the channelling Razjal in the sands on either world, even in reach and after a hit tick that starts it elsewhere (zf-razjal-death, zf-bly); the cause is not found offline (client or server refuses the swing; not a range or position issue). Since the card read AZ12 only through that swing, the mark never came | the card no longer needs the swing: `hd` is a plain mark after the walk-in, and the probe is a GM holy hit `.cast 585 triggered` (wc-ectoplasm's form; triggered has no range check, so it also works if the walk-in fails). Both immunity forms give the spell result `Immune` (`SpellHitResult`, Object.cpp:3748-3771; `IMMUNITY_DAMAGE` all schools from `arena:100-110`, rows cmd 101). AZ12: premise E `spell 585 by player ` (the probe reached him), E `spell 585 by player Immune on 62498`, F `hp- 62498`, all in hd..hd+3. The `.damage 1` is gone (it took 1 HP past the immunity and ended the channel 11 s early); n2 waits for s+26 on the client's clock | rejudged offline: both real runs leave AZ12 unjudged (no `hd` there, every other step unchanged); a copy of w2-235056 with `hd` and an `Immune` line reads AZ12 green, a copy with `hit on 62498` and `hp-` reads it red. Needs a lab run for the real probe |
| zf-bly Menus forbid_err (w2-233956 only) | console 23:41:10 `SCRIPT_COMMAND_MOVE_TO (script id 2489)` | a concurrent zf-gahzrilla on the shared w2 world (9.2) | none | not a card defect |

## Mechanic count

137 rows: M 111 (101 read by a card, the world proof ZM8 among them; 10 with no card: PY15, CR17, GV6, L4, T1, T3, T4, T5, T6, T7),
E 5 (PY12, CR19, GZ7, ZM15, AZ23), U 21 (PY13, PY14, CR16, CR18, GZ6, ZM13, ZM14, GV4, GV5, AZ15, AZ20, AZ21, AZ22, AS8, UK5, UK7, EX3, L5,
T2, T8, X2). The nine old cards read 34 of the 137 (GZ2-GZ4; CR1-CR3, CR5-CR11, CR13, CR14; AZ3-AZ5, AZ8, AZ11, AZ14, AZ16-AZ19;
TK1, TK2, ZM7-ZM9; PY5, PY8, PY9, PY11), two of them (CR5, ZM8) in a form does not take. 17 cards (zf-pyramid, zf-bly, zf-reload,
zf-gahzrilla, zf-zumrah, zf-graves, zf-tablet, zf-arena, zf-razjal-death, zf-velratha, zf-antusul, zf-theka, zf-ukorz, zf-executioner,
zf-sezzziz, zf-zeljeb, zf-rares); the 9 old cards removed, none kept. D1-D16: D11 settled (`GO State: 2` on both worlds), D13 a maintainer note; the rest known differences with no failing read (D5, D9, D16 U).
