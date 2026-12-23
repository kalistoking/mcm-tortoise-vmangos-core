# Darkshore (map 1, zone 148): the audit sheet

Opus 5.5, 2026-11-15 (the coverage check of the zone module). Same structure as `test-cases/Westfall/SHEET.md` and
`test-cases/Loch-Modan/SHEET.md`; the escort model is Westfall's Daphne and Loch Modan's Miran (an `npc_escortAI` started at a
quest accept), the follower model is the Ashenvale and Wetlands sheets. the owner’s rule of 2026-11-02: a zone is done like a
dungeon, by its module and not by the flat cards; measure the C++ first, then make the rows identical (rows that differ from the
C++ are a rows defect unless the C++ is proven wrong, A16). Row ids (KE4, MU5 ...) are cited in the quotes of the cards to be
generated; D-numbers are the parity differences of section 1.7.

It covers the whole module `modules/mod-zone-darkshore` (one source file, `ds:1-1615`, and its loader). **Twelve registered
names**, all legacy named scripts registered in `AddSC_darkshore` (`ds:1540-1613`); every struct in the file is registered and
named by the world (no dead code):

- `npc_kerlonian` (Kerlonian Evershade 11218, quest 5321 "The Sleeper Has Awakened"): a `FollowerAI` started at the accept. He
  follows the player from Darkshore to Maestra's Post in Ashenvale, falls asleep every 25-90 s and is woken by the Horn of
  Awakening (spell 17536); at Liladris Moonriver 11219 the quest is done and he vanishes (`ds:37-293`).
- `npc_triggerQuest5321` (the invisible "Area Trigger for quest 5321" 112180, three spawns): watches for Kerlonian within 35 yd and
  reads the player's area: 2077 sends the first furbolg wave, 331 the last one (Dark Strand), 413 the walk to the end
  (`ds:299-368`). It is missing from the brief's name list but registered (`ds:1549-1553`).
- `npc_prospector_remtravel` (Prospector Remtravel 2917, quest 731 "The Absent Minded Prospector"): an `npc_escortAI`, 49 points,
  ten lines and three Gravelflint ambushes (`ds:370-506`).
- `npc_threshwackonator` (The Threshwackonator 4100 6669, quest 2078 "Gyromast's Revenge"): a gossip option "[PH] Insert key"
  starts a `FollowerAI`; at Gelkak Gyromast 6667 it turns hostile and attacks (`ds:508-588`).
- `npc_therylune` (Therylune 3584, quest 945 "Therylune's Escape"): an `npc_escortAI`, 21 points (`ds:590-655`).
- `npc_volcor` (Volcor 3692, quests 994 "Escape Through Force" and 995 "Escape Through Stealth"): an `npc_escortAI` with two
  starts, the force walk with three furbolg waves and the Grimclaw farewell, or the stealth walk (`ds:656-972`).
- `npc_rabid_thistle_bear` (Rabid Thistle Bear 2164 and Captured Rabid Thistle Bear 11836, quest 2118 "Plagued Lands"): a
  `FollowerAI` with a Rabies timer and the spell 9439 dummy hook that turns the bear into the captured one (`ds:973-1063`).
- `npc_tharnariun_treetender` (Tharnariun Treetender 3701): the 2118 turn-in show, the captured bear healed and gone
  (`ds:1065-1189`).
- `npc_terenthis` (Terenthis 3693): the 994 / 995 turn-in summons Sentinel Selarin 3694; the 985 turn-in is blocked while a
  Grimclaw stands near (`ds:1191-1231`).
- `go_beached_quest` (nine Beached Sea Creature / Turtle quest givers): the quest accept hook gives an item (`ds:1233-1260`).
- `npc_murkdeep` (Murkdeep 10323) and `at_murloc_camp` (area trigger 1966, quest 4740 "WANTED: Murkdeep!"): the trigger summons
  an invisible Murkdeep who sends three murloc waves 30 s apart and then fights (`ds:1266-1538`).

With them, the base data those hooks lean on: the templates and spawns, the three `script_waypoint` paths, the texts, the
quest chains, the Horn of Awakening and its chest, the bear trap (spell 9437, objects 111148 / 109515), the end scripts of 985 and
994, and the core bases `ScriptedEscortAI.cpp` and `ScriptedFollowerAI.cpp`.

**Count:** 81 mechanic rows: M 46, E 12, U 23. **Cards: 11** new (`ds-` prefix, none exist), all led by One. One existing card
measures a row of this module (`_general/_world/zone-quest-dummy-spells`, Krok 1, the trapped bear): keep. **Rows today**
(fork/1181dev **529f4e076**, the base world and every dated update): every scripted NPC here has `ai_name` '' (so `AggressorAI`;
112180 `NullAI`), no subject has `creature_ai_events`, `creature_movement_template` or a script row, `sql/d6` and
`sql/wip_updates` name none of them. The only rows are the trapped bear's (update 20261020190500, spell_scripts 9439 ->
generic_scripts 9420010) and the old end scripts of 985 and 994, which run on both modes. On a rows world the accepts are silent
and **seven quests can never be completed**: 5321, 731, 945, 994, 995 (event quests, `SpecialFlags` 2), 2078 (the Threshwackonator
stays friendly) and 4740 (no Murkdeep is ever spawned); the 2118 show and Sentinel Selarin are missing. **A rows wip package is
needed** (R1, section 8.2; free ids **5500501-5500599**, the block for Darkshore; quest start scripts 731, 945, 5321, 994 and 995;
quest end scripts 2118 and 994).

Sources and citation keys (fork/1181dev 529f4e076 unless named):
- `ds:` `modules/mod-zone-darkshore/src/darkshore.cpp` (module last commit bfc12d0a1, 2026-11-10); `ldr:`
  `modules/mod-zone-darkshore/src/mod_zone_darkshore_loader.cpp`; the conf `mod-zone-darkshore.Enable` (default 1); the README
  ("Taken from src/scripts/world/darkshore.cpp").
- `esc:` `src/game/AI/ScriptedEscortAI.cpp`: first point 2500 ms after the start (`:30`), `AssistPlayerInCombat` 40 yd
  (`:95-134`), `JustDied` (`:168-180`), `JustRespawned` (`:182-197`), `EnterEvadeMode` -> `ReturnToCombatStartPosition`
  (`:199-214`, `:564-598`), `IsPlayerOrGroupDeadOrAway` (`:216-247`, a member is lost when dead, beyond 100 yd or
  `!IsCurrentQuest`, `:235-236`, core commits 95b2bf9c4, e80644c09, 0dba43358, fbd771513), `UpdateAI` (`:249-334`; the lost check
  every 5 s out of combat and without the quest giver flag, `:312-331`), `ResetEscort` (`:336-353`, the Z fix 04b0c6e94),
  `MovementInform` (`:375-437`), `Start` (`:472-534`), `SetEscortPaused` (`:545`), `GetAIInformation` (`:557-562`, "EscortAI.
  Player %u [maxDist=%f]. State=0x%x" and "CurrentWaypoint: %u/%u. ReturnStart:%u InstantRespawn:%u").
- `fol:` `src/game/AI/ScriptedFollowerAI.cpp`: `MAX_PLAYER_DISTANCE` 100; the follow check every 300 ms out of combat aborts
  (`OnEscortFailed(false)`, `DisappearAndDie`, **no quest fail**) when the leader and every group member are beyond 100 yd or the
  given quest is no longer INCOMPLETE; `SetFollowComplete` without a post event -> `DisappearAndDie` at the next tick;
  `JustDied` fails the quest for the members who hold it INCOMPLETE; `StartFollow` refuses in combat or when following, sets npc
  flags 0, the faction if given, `MoveFollow`; `GetLeaderForFollower` hands the lead to a living member within 100 yd;
  `GetAIInformation` "FollowerAI. Player %u [followDistance=%f]. State=0x%x".
- `pl:` `src/game/Objects/Player.cpp`: the accept hook (`:15003-15013`), then the quest's `StartScript` (`:15016-15019`, the hook's
  return value is not read), then `GiveQuestSourceItemIfNeed` (`:15045`, nothing when the player already holds `SrcItemCount`,
  `:15765`); the reward hook and the `CompleteScript` only when the hook returns false (`:15330-15338`).
- `cmd:` `src/game/Commands/Commands.cpp:4276` `.quest status` ("Quest ID: N - [STATUS] - Rewarded: ..."); `go:`
  `src/game/Objects/GameObject.cpp:1278-1284` (a GM is sent unspawned objects); `Object.h:1099` `SummonCreature`;
  `Creature.cpp` `DespawnOrUnsummon` `:2310`, `ForcedDespawn` `:2320`, `SetFactionTemporary` `:3410`, `DisappearAndDie` `:3439`;
  `ScriptMgr.h:2512`, `:2520` (factions 10 and 290).
- `w0510:` `sql/database_updates/world/20260510092659_world.sql` (creature_template, replaces every row); `w0507:`
  `20260507165648` (quest_template); `w0516:` `20260516210743` (the chain updates); `w0508:` `20260508192404` (gameobject_template
  and their script names); `qd6:` `20261020190500` (the zone quest dummies, 9439); `base:` `sql/base/tw_world_*.sql`; `bt:`
  broadcast_text; `swp:` script_waypoint; `qss:` / `qes:` quest_start_scripts / quest_end_scripts; `cmt:`
  creature_movement_template; `aie:` creature_ai_events.

## 1. Inventory

### 1.1 Units, texts, quests (map 1)

| Unit | Entry | Template | Spawn | Script |
|---|---|---|---|---|
| Kerlonian Evershade | 11218 | lvl 20, faction 80 (`w0510`; base 79), npc flags 2, unit flags 37376, aura 18309, flags_extra 1572864 | 39059 at (4995.83, 33.56, 51.59), 60 s | `npc_kerlonian` |
| Area Trigger for quest 5321 | 112180 | `NullAI`, faction 35, flags_extra 32898 | 2574532 (4516.38, 283.70) area 2077; 2574531 (3563.84, 218.26) area 331; 2574530 (3237.42, 147.35) Maestra's Post 413; 120 s | `npc_triggerQuest5321` |
| Liladris Moonriver | 11219 | faction 80, npc flags 2 (ends 5321) | 34183 at (3305.22, 127.89, 16.20), 300 s | none |
| Kerlonian's Chest | GO 176634 | type 3, loot 13964 = Horn of Awakening 13536 (100 %) | 48510 at (5001.34, 34.44, 50.71), 10 s | none |
| Prospector Remtravel | 2917 | lvl 16, faction 55 (`w0510`; base 57), npc flags 2, walk 0.94 | 37085 at (4678.63, 601.61, 18.50), 60 s | `npc_prospector_remtravel` |
| Gravelflint Scout / Bonesnapper / Geomancer | 2158 / 2159 / 2160 | EventAI (flee 15 %, Head Crack, Frost Armor) | summoned | none |
| The Threshwackonator 4100 | 6669 | lvl 20 elite, faction 35, npc flags 1, gossip menu 0 (npc_gossip 36626 -> text 718) | 36626 at (7534.70, -713.64, 3.36), 275 s | `npc_threshwackonator` |
| Gelkak Gyromast | 6667 | faction 55, npc flags 2 (gives and ends 2078) | 36625 at (7744.51, -769.24, 5.44), about 220 yd away | none |
| Therylune | 3584 | lvl 17, faction 124 (`w0510`; base 80), npc flags 2 | 36533 at (4519.74, 410.48, 33.86), 60 s | `npc_therylune` |
| Therysil | 3585 | EventAI, ends 945 | 32318 at (2677.34, 394.21) | none |
| Volcor | 3692 | lvl 19, faction 10, npc flags 3, gossip 3692 | 37096 at (4608.44, -6.33, 69.75), 60 s | `npc_volcor` |
| Grimclaw | 3695 | faction 80, EventAI (wave emotes) | 37101 at (4773.25, 207.81, 50.99), 413 s, about 21 yd from Volcor's last point | none |
| Blackwood Totemic / Ursa / Shaman | 2169 / 2170 / 2171 | EventAI (flee 15 %, Rejuvenation) | 14 / 12 / 6 static spawns, plus summons | none |
| Dark Strand Excavator / Witchwing Slayer | 3730 / 3278 | EventAI | summoned (no 3730 spawn) | none |
| Rabid Thistle Bear | 2164 | lvl 13-14, faction 44, spell 3150, EventAI 216401 (Rabies) | 101 spawns | `npc_rabid_thistle_bear` |
| Captured Rabid Thistle Bear | 11836 | lvl 14, faction 35, walk 0.84 | none (an `UpdateEntry` of a 2164) | `npc_rabid_thistle_bear` |
| Tharnariun Treetender | 3701 | faction 80, npc flags 3, gossip 10482 (the lost trap option), trainer | 37294 at (6437.48, 397.48, 11.79) | `npc_tharnariun_treetender` |
| Terenthis | 3693 | lvl 15, faction 80, npc flags 3 | 37097 at (6434.59, 362.81, 14.02) | `npc_terenthis` |
| Sentinel Selarin | 3694 | faction 80; `cmt` 3694 five points, the last waits 120 s (script 15) | none | none |
| Beached Sea Creature / Turtle | GO 175226, 175227, 175230, 175233, 176190, 176191, 176196, 176197, 176198 | type 2, each one quest (below) | one spawn each along the coast | `go_beached_quest` (`w0508`) |
| Murkdeep | 10323 | lvl 19, faction 18, equipment 10323 | none (summoned by the trigger) | `npc_murkdeep` |
| Greymist Coastrunner / Warrior / Hunter | 2202 / 2205 / 2206 | EventAI (flee 15 %) | summoned; **8 static Greymist Warriors stand within 40 yd of the trigger** | none |
| Bonfire | GO 61927 | type 8 spell focus | 48515 at (4988.28, 547.69, 5.11) | none |
| Area trigger 1966 | `areatrigger_template` | (4988.97, 547.00, 5.38), radius 11 (at the bonfire) | | `at_murloc_camp` (`base` scripted_areatrigger:39) |

Texts (`bt`): Kerlonian 6540 start, 6811 / 6542 / 6541 sleep emotes, 6813 / 6543 / 6544 / 6545 sleep says, 6612 awake emote,
6867 / 6868 alerts, 6643 end (language 0); Remtravel 925-937, 941 (Common); Threshwackonator 3012 (emote), Gelkak 2704; Therylune
1189 start, 1188 run (**female, language 2 Darnassian**: a Human hears it garbled, 7.4); Volcor 1237, 1250, 1251-1253, 1243, 1244,
1236, Grimclaw 1241 (emote); Tharnariun 5937; Selarin 1302-1304, Terenthis 1305; the 985 show 1245, 1226-1233, 1246, 1384.

Quests (all `RequiredRaces` 589, Alliance only; `w0507`, `w0516`):

| Quest | Giver -> ender | Chain / gate | Objective | Scripts |
|---|---|---|---|---|
| 5321 | Kerlonian -> Liladris | lvl 17+, `LimitTime` 1500 s | event (`SpecialFlags` 2) + the Horn 13536 x1 in the bag | none |
| 731 | Remtravel -> Archaeologist Hollee 2913 | prev 729, next in chain 741 | event | `StartScript` **731** (no `qss` row has id 731) |
| 945 | Therylune -> Therysil | none | event | `StartScript` 0; **24 orphan `qss` rows with id 945** (a scripted walk nothing starts) |
| 2078 | Gelkak -> Gelkak | prev 2098; source item 7442 Gyromast's Key | kill 6669 x1 | none |
| 994 / 995 | Volcor -> Terenthis | prev 993, next 990, exclusive group 994 | event | `CompleteScript` **994** for both |
| 985 | Terenthis -> Terenthis | prev 984 | kills | `CompleteScript` **985** (the Grimclaw show) |
| 2118 | Tharnariun -> Tharnariun | source item 7586 Tharnariun's Hope | 11836 x1 (credit) | none |
| 4722, 4723, 4725, 4727, 4728, 4730, 4731, 4732, 4733 | the nine GOs -> Gwennyth Bly'Leggonde 10219 | prev 4681 | the quest's own item | none |
| 4740 | GO 175320 "WANTED: Murkdeep!" (Auberdine) -> Sentinel Glynda Nal'Shea 2930 | lvl 15+ | kill 10323 x1 | none |

The beached quests' source item is the item they ask for: 4722 12289, 4723 12242, 4725 12292, and Turtle's own copies with the
same names for the rest: 4727 31833, 4728 31830, 4730 31831, 4731 31835, 4732 31834, 4733 31832.

### 1.2 The way in and the way

- **Kerlonian** sleeps beside his chest in Darkshore. The way to Liladris runs south about 1770 yd: Kerlonian -> the trigger in area
  2077 (541 yd) -> the trigger in area 331 (955 yd) -> Liladris (274 yd). Each trigger fires only while Kerlonian is within 35 yd
  of that trigger spawn **and** the player stands in its area (`ds:309-321`). The last trigger (Maestra's Post, 413) stands 70 yd
  past Liladris, so on the plain way the Liladris check (25 yd, `ds:155-176`) ends the quest first.
- **Remtravel's** path is 509 yd with 44 s of waits; it starts and ends at his spawn.
- **Therylune's** path is 261 yd up to (4551.03, 293.33, 57.15); waits 8 s.
- **Volcor's** force path is 266 yd (points 1-15), the last point about 21 yd from Grimclaw's spawn; the stealth walk is six points
  over about 45 yd.
- **Threshwackonator to Gelkak**: about 220 yd along the shore, open ground.
- **Bear**: Tharnariun and Terenthis stand together by the Auberdine road; the bears roam the hills around.
- **Murkdeep**: the camp south of Auberdine, the bonfire in the middle, 8 static Greymist Warriors within 40 yd; Murkdeep appears
  50 yd north of the bonfire.

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the loader | "[mod-zone-darkshore] Darkshore's scripts registered from the module" at start (`ldr`) | "[mod-zone-darkshore] disabled by mod-zone-darkshore.Enable -- no script registered" or the module absent | the world's start log (the lab, 6.1) | M | n/a | none (log read) |
| W2 | the subject's AI | the script's AI lines (`EscortAI.` / `FollowerAI.` / the ScriptedAI lines) | `AggressorAI` today (`ai_name` ''); `CreatureEventAI` after R1 | `.npc aiinfo` with the subject selected, asserted as a premise and recorded against the run's world | M | per world | every card with a module creature in reach (ds-beached and ds-murkdeep: Murkdeep at the end; ds-beached: the run's world name only) |
| W3 | the conf switch `Enable = 0` on a world that loads the module | no script registered, the rows run | | | U | n/a | none: no world runs it |

### 1.4 Kerlonian's sleeper escort, "KE" (quest 5321)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| KE1 | the accept | he stands, loses `IMMUNE_TO_NPC`, says 6540, drops aura 18309, follows at faction 290, npc flags 0 (`ds:278-292`, `fol` StartFollow) | nothing (`AggressorAI`, no `qss` 5321) | monster-say 6540 within 3 s of the accept; `.npc info` "Faction: 290." and npc flags 0; he follows (distance to One shrinks while One walks) | M | D1 | ds-sleeper |
| KE2 | falling asleep | first after 10-45 s (`ds:140-145`), then every 25-90 s while following out of combat (`ds:231-247`): follow paused, one of 3 emotes (6811 / 6542 / 6541) and one of 4 says (6813 / 6543-6545), sleep stand state, casts 25148 (`ds:184-219`) | nothing | one of the 3 emotes and one of the 4 says (an any-of set), aura 25148 on him (`.list auras` FALLBACK read), he stops following | M | D1 | ds-sleeper |
| KE3 | the horn | the Horn 13536 (looted from Kerlonian's Chest 176634 beside him) casts 17536 on 11218 (`spell_script_target`); the hit while following or paused: 25148 gone, he stands, emote 6612, follows again (`ds:178-183`, `ds:221-229`) | the spell hits, nothing happens (17536 is a plain dummy) | emote 6612 within 3 s of the use; he follows again | M | D1 | ds-sleeper |
| KE4 | the first wave | One in area 2077 and Kerlonian within 35 yd of trigger 2574532: he says 6867; One summons Blackwood Totemic 2169 x2 and Ursa 2170 x1 at fixed spots (5 min timed or dead), they attack One (`ds:323-335`) | nothing | monster-say 6867; three "dies." lines (2 Blackwood Totemic, 1 Blackwood Ursa) in the step's window; FALLBACK `.aoedamage` with count 3 | M | D1 | ds-sleeper |
| KE5 | the last wave | area 331 near trigger 2574531: 6868; Dark Strand Excavator 3730 x2 and Witchwing Slayer 3278 x1 (`ds:336-348`) | nothing | monster-say 6868; three "dies." lines (2 Dark Strand Excavator, 1 Witchwing Slayer); FALLBACK `.aoedamage` count 3 | M | D1 | ds-sleeper |
| KE6 | the end at Liladris | within 25 yd of Liladris, no victim: 5321 complete for the group, he says 6643, follow complete -> he vanishes, back at his spawn after 60 s (`ds:155-176`, `fol`) | nothing | `.quest status 5321` "[COMPLETE]"; monster-say 6643; wire `gone` for him within 3 s | M | D1 | ds-sleeper |
| KE7 | the trigger end | area 413 and Kerlonian within 35 yd of 2574530: 6643, walk to (3238.60, 145.42, 9.91), the point -> credit and follow complete (`ds:349-358`, `ds:255-271`) | nothing | | U | D1 | none: the plain way passes Liladris first (1.2); a card would have to steer around her |
| KE8 | lost | leader and group all beyond 100 yd, or 5321 no longer INCOMPLETE: he vanishes, **no quest fail** (`fol`) | nothing | | E | D1 | none: the shared follower base, the same on both after R1 |
| KE9 | his death | 5321 fails for the group (`fol` JustDied) | nothing | | U | D1 | none: the cards play in god mode and nothing should kill him; a forced kill is a shortcut |
| KE10 | the time limit | the core fails 5321 at 1500 s (`LimitTime`), the horn lasts 1500 s | the same | | E | equal | none |
| KE11 | the turn-in | Liladris takes 5321 with the horn in the bag | the same once complete | the reward dialog; `.quest status 5321` "Rewarded: Yes" | M | D1 (premise) | ds-sleeper |
| KE12 | the trigger NPC's AI | `npc_triggerQuest5321AI` (every update) | `NullAI` | | E | D1 | none: invisible; KE4 / KE5 read its effect |
| KE13 | the assist | he fights what fights One within 100 yd (`fol` AssistPlayerInCombat) | nothing | | U | D1 | none: recorded if seen (combat log lines with him as source) |

### 1.5 Remtravel's escort, "RT" (quest 731)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| RT1 | the accept | faction 10 **set, not temporary**, says 925 with an emote, `IMMUNE_TO_NPC` off, walk start with instant respawn, npc flags 0 (`ds:490-505`, `esc:472-534`) | nothing (`qss` 731 is empty) | monster-say 925; `.npc info` "Faction: 10." and npc flags 0; he moves within 5 s | M | D2 | ds-remtravel |
| RT2 | the talk points | 926 (5), 927 (9), 928 (13), 929 (18), 930 (19), 931 + emote 932 (30), 933 (31), 935 (36), 936 (47), 937 (48) (`ds:410-468`) | nothing | the says in order, each in a clock window (no `wait_for`); 932 and 937 as text emotes | M | D2 | ds-remtravel |
| RT3 | ambush 1 | point 10: one Gravelflint Scout 2158 at (4639.86, 631.96, 7.48), out-of-combat despawn 30 s, attacks him (`ds:426-428`, `ds:478-482`) | nothing | wire `seen 2158`; one "Gravelflint Scout dies." | M | D2 | ds-remtravel |
| RT4 | ambush 2 | point 20: two 2158 beside him (offsets -10/5 and -10/7) | nothing | two "Gravelflint Scout dies." | M | D2 | ds-remtravel |
| RT5 | ambush 3 | point 37: Bonesnapper 2159 at (4564.11, 553.67) and Geomancer 2160 at (4569.33, 549.43) | nothing | "Gravelflint Bonesnapper dies." and "Gravelflint Geomancer dies."; FALLBACK `.aoedamage` with count 2 (they flee at 15 %) | M | D2 | ds-remtravel |
| RT6 | his aggro line | 941 at 50 % (`ds:472-476`) | nothing | recorded | U | D2 | none: random |
| RT7 | the credit | point 48: 731 complete for the group (`ds:463-466`) | nothing | `.quest status 731` "[COMPLETE]" | M | D2 | ds-remtravel |
| RT8 | the path end | he vanishes and is back at his spawn at once, quest giver flag and faction 55 back (`esc:249-334`) | nothing | a place read: he stands at (4678.6, 601.6) within 10 s of the last point; `.npc info` "Faction: 55." | M | D2 | ds-remtravel |
| RT9 | lost / group | the 5 s lost check (`esc:312-331`): 731 fails for the group, `JustDied(nullptr)`, `ResetEscort` | nothing | | E | D2 | none: the same base as TY5 (measured there) |
| RT10 | his death | 731 fails (`esc:168-180`) | nothing | | U | D2 | none: god mode |
| RT11 | the summons' 30 s out-of-combat despawn | a scout left out of combat vanishes alive | nothing | | U | D2 | none: the card fights every summon |
| RT12 | `StartScript` 731 with no rows | | the start finds no script | | E | n/a | none: R1 fills it |

### 1.6 The Threshwackonator, "TH" (quest 2078)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| TH1 | the gossip | with 2078 INCOMPLETE the option "[PH] Insert key" on text 718 (npc_gossip 36626); without it the text alone (`ds:565-572`) | the text alone (menu 0, npc_gossip 718), no option | the gossip shows the option (benilla, unverified) | M | D3 | ds-thresh |
| TH2 | the select | the menu closes, emote 3012, it follows One (no quest, no faction change) (`ds:574-588`) | nothing | text emote 3012; it follows | M | D3 | ds-thresh |
| TH3 | at Gelkak | within 10 yd of Gelkak: Gelkak says 2704; it turns faction 14 and attacks the leader; follow complete (`ds:535-558`) | nothing | monster-say 2704 (speaker Gelkak); it attacks One (combat log) | M | D3 | ds-thresh |
| TH4 | the kill | 2078 objective 6669 x1 | it stays faction 35, cannot be attacked | "The Threshwackonator 4100 dies."; `.quest status 2078` "[COMPLETE]" | M | D3 | ds-thresh |
| TH5 | lost | everyone beyond 100 yd: it vanishes (`fol`; no quest is given, so the quest test is skipped) | nothing | | E | D3 | none |
| TH6 | after an escape | out of combat after follow complete: it vanishes (`fol`) | nothing | | U | D3 | none: the card kills it |

### 1.7 Therylune's escort, "TY" (quest 945)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| TY1 | the accept | walk start, says 1189, faction 79 temporary (back at respawn), `IMMUNE_TO_NPC` off (`ds:641-654`) | nothing (`StartScript` 0) | monster-say 1189 (Darnassian: the line's speaker and chat type, not its words, 7.4); `.npc info` "Faction: 79." | M | D4 | ds-therylune, ds-therylune-lost |
| TY2 | the credit | point 17: 945 complete for the group (`ds:623-626`) | nothing | `.quest status 945` "[COMPLETE]" | M | D4 | ds-therylune |
| TY3 | the run | point 19: says 1188, runs (`ds:627-631`) | nothing | monster-say 1188 | M | D4 | ds-therylune |
| TY4 | the path end | point 20: she vanishes (no instant respawn), back after 60 s | nothing | wire `gone` for her within 5 s of 1188 + the last leg; `seen` again within 75 s | M | D4 | ds-therylune |
| TY5 | lost / group | One beyond 100 yd for 5 s, out of combat: 945 FAILED, she is reset home (`esc:216-247`, `:312-331`) | nothing | `.quest status 945` "[FAILED]"; a place read: she stands at her spawn | M | D4 | ds-therylune-lost |
| TY6 | her death | 945 fails | nothing | | U | D4 | none: god mode |
| TY7 | the orphan `qss` 945 | never started (`StartScript` 0) | never started | | E | n/a | none: R1 replaces them (8.2) |
| TY8 | the language | 1188 / 1189 in Darnassian | the same | | U | equal | none: 7.4 asks the lab |

### 1.8 Volcor, "VO" (quests 994 and 995)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| VO1 | the 994 accept | walk start, `IMMUNE_TO_NPC` off, npc flags 0 (`ds:797-819`) | nothing | he moves within 5 s; npc flags 0 | M | D5 | ds-volcor-force |
| VO2 | point 2 | says 1237 | nothing | monster-say 1237 | M | D5 | ds-volcor-force |
| VO3 | wave 1 | point 5: Blackwood Shaman 2171 and Ursa 2170 (out-of-combat despawn 20 s) attack him; point 6 says 1250 (`ds:831-837`) | nothing | monster-say 1250; "Blackwood Shaman dies." and "Blackwood Ursa dies." | M | D5 | ds-volcor-force |
| VO4 | waves 2 and 3 | point 11: Shaman + Ursa at spots 2 / 3 **and**, by the commented fall-through, Ursa x2 at spots 4 / 5; point 13: Ursa x2 at spots 4 / 5 again (`ds:838-845`): 4 + 2 | nothing | 1 "Blackwood Shaman dies." and 3 "Blackwood Ursa dies." after point 11, 2 more Ursa after point 13; FALLBACK `.aoedamage` with count 6 | M | D5 | ds-volcor-force |
| VO5 | his aggro lines | one of 1251 / 1252 / 1253, 3 times in 5 (`ds:735-750`) | nothing | recorded | U | D5 | none: random |
| VO6 | the end | point 15: 994 complete for the group, paused; 3 s later says 1243; Grimclaw within 40 yd turns to him, runs to him, emotes 1241, says 1244; both despawn (Volcor back in 60 s, Grimclaw in 413 s) (`ds:846-955`) | nothing | `.quest status 994` "[COMPLETE]"; monster-say 1243, text emote 1241, monster-say 1244; wire `gone` for both | M | D5 | ds-volcor-force |
| VO7 | no Grimclaw | none within 40 yd: Volcor despawns after 1243 | nothing | | U | D5 | none: Grimclaw's spawn is 21 yd away |
| VO8 | the 995 accept | faction 35 temporary, run start, paused; bow, 1 s later 1236, 4 s later casts 10849, 4 s later walks points 0-5 (`ds:774-796`, `ds:856-895`); point 5: 995 complete for the group and he vanishes | nothing | monster-say 1236; aura 10849 on him; `.quest status 995` "[COMPLETE]"; wire `gone` | M | D6 | ds-volcor-stealth |
| VO9 | reset / respawn | quest cleared when not escorting; respawn: `IMMUNE_TO_NPC`, quest giver + gossip flags, home (`ds:719-760`) | the template's flags | | E | equal after R1 | none |
| VO10 | lost / group | the base lost check, for 995 too (it runs while paused) | nothing | | E | D5, D6 | none: measured by TY5 on the same base |
| VO11 | the stealth walk ignores hostiles | `MoveInLineOfSight` returns for 995 (`ds:761-768`) | n/a | | U | D6 | none: nothing hostile on the six points |
| VO12 | his gossip | menu 3692 (3213; 3214 when 993 is rewarded) | the same | | E | equal | none: not the module's |

### 1.9 Terenthis, "TE" (quests 994 / 995 and 985)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| TE1 | the 994 / 995 turn-in | no Selarin within 40 yd: Selarin summoned at (6409.01, 381.60, 13.80) for 120 s, Terenthis loses the quest giver flag for 1 s, Selarin runs (`ds:1209-1219`); then `qes` 994: Selarin starts her path (`cmt` 3694), 1302 (9 s), walks (12 s), Terenthis 1305 (14 s), Selarin 1303 (20 s), 1304 (25 s) | no Selarin: `qes` 994 runs, only Terenthis says 1305 | wire `seen 3694` within 3 s; monster-say 1302, 1305, 1303, 1304 in clock windows | M | D7 | ds-terenthis |
| TE2 | a second turn-in while Selarin stands | Selarin within 40 yd: the hook returns true, no new Selarin and no end script (`ds:1211-1212`) | `qes` 994 runs again: 1305 again | no second `seen 3694`; no second 1305 in the window (with a `gps_probe`) | M | D8 | ds-terenthis |
| TE3 | the 985 turn-in | `qes` 985: Grimclaw summoned at (6409.01, 381.60) for 41 s, runs to Terenthis, the dialogue 1245 ... 1384 | the same | wire `seen 3695`; monster-say 1245 and 1384 | M | equal | ds-terenthis |
| TE4 | a second 985 turn-in within 41 s | Grimclaw within 40 yd: blocked (`ds:1221-1226`) | a second Grimclaw and a second show | one `seen 3695` only; one 1245 only | M | D9 | ds-terenthis |
| TE5 | the 1 s flag lambda | captures the raw `pQuestGiver` (`ds:1216`) | n/a | | U | n/a | none: module defect 2 |

### 1.10 The bear, "BR" (quest 2118)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| BR1 | the trap | Tharnariun's Hope 7586 casts 9437: object 111148 (spell focus) with the linked trap 109515, which casts 9439 on a 2164 near (`spell_script_target` 9439 -> 2164) | the same (core and data) | wire `seen 111148`; the bear changes (BR2) within 10 s of a bear entering the trap | M | equal | ds-bear |
| BR2 | 9439 on the bear | `UpdateEntry(11836)`, credit 11836, evade, follow the caster for 180 s (`ds:1041-1062`) | `qd6`: spell_scripts 9439 -> generic_scripts 9420010 (entry 11836, credit, evade, follow 2 yd at pi/2, despawn at 180 s), behind 9420001 (module not loaded) | lua name "Captured Rabid Thistle Bear"; the quest log 1/1; it follows | M | equal by `qd6` | ds-bear; zone-quest-dummy-spells Krok 1 |
| BR3 | the 180 s vanish | `Captured_Timer` -> `DisappearAndDie` (`ds:998-1012`) | 9420010's despawn at 180 s | | U | equal by reading | none: a 3 min wait for one line; the turn-in ends it sooner |
| BR4 | Rabies | the C++ casts 3150 every 60 s in combat, first at 5 s (`ds:1013-1022`); EventAI 216401 is not used | `aie` 216401 (its timer, 6.3) | | M | D10 (closed) | ds-bear Rabies: `start 3150 by 2164` 4-7 s after the aggro and 59-62 s after the first, both modes |
| BR5 | the 2118 turn-in | Tharnariun says 5937, exclamation, the captured bear within **10 yd of the player** casts 9457 on itself, 3.5 s later vanishes (`ds:1097-1150`) | nothing (no `qes` 2118): the bear follows on until 180 s | monster-say 5937; spell 9457 in the combat log; wire `gone` for the bear within 6 s | M | D11 | ds-bear |
| BR6 | no bear within 10 yd | the show ends after the exclamation | n/a | | U | D11 | none |
| BR7 | the raw pointers | `pPlaguedLandsPlayer`, `pPlaguedLandsBear` kept across the timer (`ds:1086-1087`) | n/a | | U | n/a | none: module defect 1 |
| BR8 | the lost trap gossip | menu 10482 option under condition 1094 | the same | | E | equal | none: not the module's |

### 1.11 The beached quest givers, "BE"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| BE1 | accept 4722 / 4723 / 4725 | the hook gives 12289 / 12242 / 12292 (`ds:1233-1260`), which is the quest's source item, so the core gives none (`pl:15765`) | the core gives the source item | one item of the asked kind in the bag | M | equal | ds-beached |
| BE2 | accept 4727 / 4728 / 4730 / 4731 / 4732 / 4733 | the hook gives the **old** item (12289 / 12242 / 12292) and the core gives Turtle's copy (31830-31835): two items | the core's copy only | the copy present (judged on both); the stray old item **recorded only** (module defect 3) | M | D12 (module wrong) | ds-beached |
| BE3 | the hook returns true | no other accept script runs (there is none) | n/a | | E | equal | none |

### 1.12 Murkdeep, "MU" (quest 4740)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| MU1 | the trigger | area trigger 1966 (radius 11 at the bonfire), 4740 INCOMPLETE, no living Murkdeep within visibility: One summons Murkdeep, invisible and `IMMUNE_TO_NPC`, at (4984.77, 596.98, -1.17) for 30 min; the event starts in 1 s (`ds:1508-1537`, `ds:1321-1330`) | nothing (no Murkdeep anywhere) | the waves (MU3) | M | D13 | ds-murkdeep |
| MU2 | GM or dead | the trigger does nothing | n/a | | U | D13 | none: the card enters as a player |
| MU3 | wave 1 | 3 Greymist Coastrunners 2202 at the three spots, 10 min timed or dead, attack One when One is alive within 50 yd of the bonfire (`ds:1349-1362`, `ds:1381-1410`) | nothing | wire `seen 2202` x3 within 3 s of the trigger mark; 3 "Greymist Coastrunner dies." | M | D13 | ds-murkdeep |
| MU4 | wave 2 | 30 s later: 2 Greymist Warriors 2205 at spots 0 / 1 | nothing | 2 "Greymist Warrior dies." after the wave mark (the statics are dead before it) | M | D13 | ds-murkdeep |
| MU5 | wave 3 and Murkdeep | 30 s later: 1 Greymist Hunter 2206 at spot 1; Murkdeep visible, `IMMUNE_TO_NPC` off, attacks One | nothing | wire `seen 10323`; "Greymist Hunter dies."; Murkdeep attacks One (combat log) | M | D13 | ds-murkdeep |
| MU6 | his spells | Sunder 11971 while under 5 stacks (5-9 s), Net 6533 (9-15 s); the first of each at once (module defect 5) | nothing | recorded | U | D13 | none: timing only, recorded |
| MU7 | the kill | 4740 objective 10323 x1 | nothing | "Murkdeep dies."; `.quest status 4740` "[COMPLETE]" | M | D13 | ds-murkdeep |
| MU8 | no second Murkdeep | a living Murkdeep (even invisible) within visibility blocks the trigger | n/a | One leaves the trigger and enters it again during wave 1: no second set of 3 Coastrunners | M | D13 | ds-murkdeep |
| MU9 | One gone at a wave | a wave whose One is dead or beyond 50 yd despawns, the event ends (`ds:1349-1362`) | n/a | | U | D13 | none |
| MU10 | Murkdeep evades | he despawns at once (`DespawnOrUnsummon(1)`) | n/a | | U | D13 | none |
| MU11 | the leftover | out of combat, phase 0 and still invisible, or a phase without the event: he despawns | n/a | | U | D13 | none |

### 1.13 Parity differences (D)

| D | Subject | C++ | Rows today | Class |
|---|---|---|---|---|
| D1 | Kerlonian (KE1-KE13) | the whole follower, sleep, horn, two waves, end | nothing: 5321 cannot complete | rows wrong (R1) |
| D2 | Remtravel (RT1-RT11) | the escort, ten lines, three ambushes | nothing: 731 cannot complete; 741 and the rest of the chain are shut | rows wrong (R1) |
| D3 | Threshwackonator (TH1-TH6) | option, follow, hostile at Gelkak | no option, never hostile: 2078 cannot complete | rows wrong (R1) |
| D4 | Therylune (TY1-TY6) | the escort | nothing (the orphan `qss` 945 is never started): 945 cannot complete | rows wrong (R1) |
| D5 | Volcor force (VO1-VO7, VO10) | escort, 8 summons, Grimclaw farewell | nothing: 994 cannot complete | rows wrong (R1) |
| D6 | Volcor stealth (VO8, VO10, VO11) | the stealth walk | nothing: 995 cannot complete | rows wrong (R1) |
| D7 | Selarin at the turn-in (TE1) | summoned, runs, three lines | missing; Terenthis says 1305 to nobody | rows wrong (R1) |
| D8 | the second 994 / 995 turn-in (TE2) | blocked | the end script runs again | rows wrong (R1) |
| D9 | the second 985 turn-in (TE4) | blocked | a second Grimclaw and show | rows wrong (R1) |
| D10 | Rabies on the wild bear (BR4) | C++ timer, 60 s | EventAI 216401 | equal on both (the rows package 20261118280000 writes the C++ cadence) |
| D11 | the 2118 show (BR5, BR6) | heal and vanish | nothing | rows wrong (R1) |
| D12 | the beached stray item (BE2) | a stray old item on 6 quests | the core's copy only | module wrong (defect 3) |
| D13 | Murkdeep (MU1-MU11) | trigger, three waves, Murkdeep | nothing: 4740 cannot complete | rows wrong (R1) |
| D14 | the trapped bear (BR2, BR3) | the C++ hook | `qd6` 9420010 | equal on both (by `qd6` and Krok 1) |
| D15 | the 985 show itself (TE3) | `qes` 985 | `qes` 985 | equal on both |

### 1.14 Under the loaded module (what the rows do on a C++ world)

| Rows | Runs on a C++ world? | Why |
|---|---|---|
| `qd6` spell_scripts 9439 -> 9420010 | no | every row behind 9420001 (SCRIPT_LOADED reversed on the hit creature) |
| `qes` 985 and 994 (old) | **yes, by design** | the C++ hook returns false and hands over (`pl:15330-15338`), true when it blocks |
| the orphan `qss` 945 | no | `StartScript` 0 |
| R1's quest start scripts 731, 945, 5321, 994, 995 | **yes, unless gated** | `pl:15016-15019` runs the `StartScript` after the C++ accept hook whatever it returned: every row needs the module-not-loaded condition (8.2) |
| R1's end script rows (2118, the Selarin summon and the blocks in 994, the block in 985) | **yes, unless gated** | the C++ hook already did it; a block row left ungated would end the C++ world's own 994 / 985 show |
| R1's `creature_ai_events`, `ai_name` 'EventAI' | no | the script's `GetAI` comes first (`CreatureAISelector.cpp:44-46`) |
| R1's gossip menu on 6669 | no | `GossipHello` of the module sends its own menu |
| R1's spell_scripts 17536 (effect 2 = 77) | **yes, unless gated** | the `qd6` pattern: effect 1 stays DUMMY for the C++ hook, effect 2 starts the rows; gate on 9420001's test |
| R1's area trigger row for 1966 | depends (6.4) | the `scripted_areatrigger` name runs first when loaded |

## 2. Existing cards (read)

Searched the flat cards `<wow>/source/tortoise-restoration-tool/Claude outputs/karty/test/*.toml` for Darkshore, Auberdine,
Kerlonian, Remtravel, Threshwackonator, Therylune, Volcor, Thistle Bear, Tharnariun, Terenthis, Murkdeep, beached, murloc camp,
`npc_triggerQuest5321` and the entries 11218, 6669, 11836, 10323, 112180: **no hit**. Searched `test-cases/**` on
fork/tc/cards-new-way 064575a37:

| Card | What it reads | Verdict | Why |
|---|---|---|---|
| `_general/_world/zone-quest-dummy-spells` Krok 1 | 9439 on a Rabid Thistle Bear: entry 11836, credit 1/1, follow, on both modes (`.cast 9439 triggered` FALLBACK) | **keep** | it measures BR2 on both modes; its NOT CHECKED list (the 180 s vanish, Rage) stays U here (BR3, BR4). ds-bear plays the trap instead of the cast and adds the turn-in |
| `Ashenvale/Supplies-to-Auberdine/av-feero`, `av-feero-lost` | Feero Ironhand's escort (mod-zone-ashenvale) | keep, not this module | named by "Auberdine" only |
| `LEAD-FACTION-REVIEW.md` item 2 | review prose on the dummy card's z6c run | n/a | not a card |

## 3. Gap classes (every E and U line)

| Class | Rows | Why not a card |
|---|---|---|
| shared base, measured elsewhere | KE8, TH5, RT9, VO10 | the follower and escort lost checks of the core base; TY5 measures the escort one here, Westfall's wf-tome-lost and wf-tome-group the group rule |
| random | RT6, VO5 | 50 % and 60 % lines; recorded when seen |
| god mode keeps it away | KE9, RT10, TY6 | an escort's death needs a forced kill: a shortcut |
| path the plain play never takes | KE7, VO7, BR6, MU9, MU10, MU11, VO11, TH6, RT11 | the play takes the other branch; a card steering into them costs more than the line |
| equal by data | KE10, KE12, TY7, VO9, VO12, BR8, BE3, RT12 | the same rows on both modes, or read by another row |
| timing only | MU6, BR3, BR4 | recorded; BR4 compared by 6.3 |
| config / defect | W3, TE5, BR7, TY8 | no world runs `Enable = 0`; the pointer defects are not observable; the language is a lab read (7.4) |

## 4. Party

One alone in every card. No group card: the group rule (`esc:235-236`, `IsCurrentQuest`) is the core base's and is measured by
Westfall's wf-tome-group; R1's map events copy it (8.2).

### 4.1 Character and faction

Every quest here is Alliance only (`RequiredRaces` 589) and every quest giver is Alliance or neutral (factions 55, 80, 124, 10).
**Lead faction: One (Alliance)** for all 11 cards. Pali is the same plan. No Horde character can take any quest here, and trt
refuses a second Horde character anyway. One is level 60: every summon is grey to him, so the fights are short, but a level 60
pulls from about 23 yd (about 5 yd near the end of a walk leg): the walk legs keep to open ground and avoid static camps (7.2).

## 5. Card plan (11 cards)

| Card | Folder | Lead | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|---|
| ds-sleeper | `The-Sleeper-Has-Awakened` | One | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Horn; Sleep; Wave1; Wave2; End; Turn-in | W2, KE1-KE6, KE11 | about 15 min |
| ds-remtravel | `The-Absent-Minded-Prospector` | One | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Walk; Ambush1; Ambush2; Ambush3; End; Home | W2, RT1-RT5, RT7, RT8 | about 6 min |
| ds-thresh | `Gyromasts-Revenge` | One | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Gossip; Lead; Gelkak; Kill | W2, TH1-TH4 | about 4 min |
| ds-therylune | `Therylunes-Escape` | One | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Walk; Credit; Run; Gone | W2, TY1-TY4 | about 3 min |
| ds-therylune-lost | `Therylunes-Escape` | One | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Away; Back | W2, TY1, TY5 | about 2 min |
| ds-volcor-force | `Escape-Through-Force` | One | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Wave1; Wave2; Wave3; End | W2, VO1-VO4, VO6 | about 4 min |
| ds-volcor-stealth | `Escape-Through-Stealth` | One | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Walk; End | W2, VO8 | about 1.5 min |
| ds-terenthis | `Terenthis` | One | i1 / i2 / w2 | i3 / w1 | Setup; Selarin; Again; Grimclaw; Grimclaw-again | W2, TE1-TE4 | about 3 min |
| ds-bear | `Plagued-Lands` | One | i1 / i2 / w2 | i3 / w1 | Setup; Trap; Lead; Turn-in | W2, BR1, BR2, BR5 | about 4 min |
| ds-beached | `Beached` | One | i1 / i2 / w2 | i3 / w1 | Setup; Same-item; Copy-item | BE1, BE2 | about 2 min |
| ds-murkdeep | `WANTED-Murkdeep` | One | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Trigger; Wave1; Again; Wave2; Wave3; Kill | W2, MU1, MU3-MU5, MU7, MU8 | about 3 min |

One card per subject for both modes: no `-cpp` twin. How each card tells the modes apart: W2 in Setup (`.npc aiinfo` with the
subject selected, asserted as a premise and recorded against the run's world; ds-beached by the run's world name, ds-murkdeep by
Murkdeep at the end). Every check the rows do not meet today carries a per-world `expect_fail` on i3 / w1 naming R1 (lifted when
R1 is applied and its run is green). No check reads a module defect of 8.2: BE2's stray item and MU6's timers are recorded, not
expect-failed.

Expected:
- All 11: green on C++ (ds-beached records the stray items). Red on rows today at the first module act (the accept, the gossip,
  the turn-in show or the trigger), expect-failed on i3 / w1 by R1; the later steps "nelze posoudit" by their premise (the quest
  not complete, nothing seen). ds-bear's Trap step (BR1, BR2) and ds-terenthis's Grimclaw step (TE3) are green on both today.
  Green after R1.

**Split across worlds:** yes, each card is one file run on a C++ world and on a rows world; map 1 is per world. **Within one
world:** the cards use different NPCs except ds-therylune / ds-therylune-lost (run lost first: it ends with her home and 945
abandoned) and ds-volcor-force / ds-volcor-stealth / ds-terenthis (Volcor's despawn and respawn take 60 s, Grimclaw's 413 s:
run stealth first, then force at least 7 min after any earlier force run, then ds-terenthis). **No cut into sub-cards:** an
escort cannot start at a later point and the waves come only from the path; Kerlonian's waves come only from the area triggers on
his way.

### 5.1 Card spec

Build them with a generator `test-cases/Darkshore/ds_cards.py` that copies the helpers of `test-cases/Westfall/wf_cards.py` (or
`test-cases/Loch-Modan/lm_cards.py`) as they stand: the `.npc aiinfo` read waited for, `trtwatch` for the monster-say record, the
quest accept `trtaccept`, the quest log read, the follow, the assist, the marks, the clock `until`s, the combat-log death reads;
and the `gps_probe` of `test-cases/Blackrock-Spire/bs_cards.py` (`TargetUnit('player')` first, then `.gps`, then a plain wait).

Each card's `[card]`:
- `dungeon = "Darkshore"`, `family = "ds"`, `suites = ["Darkshore"]`, `covers = ["modules/mod-zone-darkshore/"]`;
- `depends` = `core:modules/mod-zone-darkshore/`, the rows update `rows:<stamp of ds-rows>` (once R1 has its dated update), and
  `trt:crates/trt/`; ds-bear also `rows:20261020190500`;
- `[setup]` `quests_rewarded` / `quests_absent` per card (below);
- a header comment naming the C++ run (i1 / i2 / w2), the rows run (i3 / w1), the world proof (W2), the `expect_fail`s (R1 on
  i3 / w1) and the lead faction line;
- `trash = "none"` with the reason per card (below).

Quotes cite the row ids. English text. No task ids in code comments.

Rules every card keeps:
- **Setup = the shortest legal way to the subject**: `.gm on`, `.god on`, one `.go creature <guid>` to the subject, wait 8 s;
  `TargetByName('<subject>')` (a frame late, then re-read); premises: alive, within 15 yd, |dz| < 3, not in combat; `.npc info`
  npc flags and faction; `.npc aiinfo` (W2); `ClearTarget()`; `.gm off`, then **2 s before any `seen` / `gone` check** (a GM is
  sent units and objects a player is not, `go:1278-1284`).
- **Server-side quest premises by `.quest status <id>`** with One selected (`TargetUnit('player')`): "Quest ID: N - [COMPLETE]",
  "[INCOMPLETE]" or "[FAILED]" (`cmd:4276`); never `.quest complete` as a premise of a measured step (it leaves counters at 0). A
  quest with no objective reads "[COMPLETE] - Rewarded: No" right after the accept: none of this module's quests is such, but
  ds-beached's quests are item quests: read the bag, not the status.
- **benilla is the client**: the gossip, objective and speaker texts are "benilla, unverified" until a first run records them.
- **A chat forbid needs a chat line in its window**: every step with a chat forbid ends with `gps_probe` before its last mark.
  Windows close on the end mark.
- **No `wait_for` on a line one mode may never produce**: every module line is absent on a rows world today, so the steps after
  a module line use clock windows from the act's mark and fall to "nelze posoudit" by their premise.
- **Kill counts by "X dies." lines only**, counted in the step's window, each with a named FALLBACK `.aoedamage` and its count
  when the flee at 15 % stalls the count (Gravelflint, Blackwood, Greymist and Dark Strand all flee).
- **A fight holds melee**: `{ melee = true }` before every long wait in a fight step; `AttackTarget()` repeated until a
  combat-log blow names the target (a one-shot is unreliable); a swing from `CheckInteractDistance` 3 (9.9 yd) is out of reach:
  close in first.
- **While a summon still runs in, defend without a swing** (no pull of anything else).
- **Keep the escort's path clear** (an escort's waypoint clock and a follower's follow run only out of combat, `esc:249-334`):
  One fights only what attacks the escort and never pulls a static.
- **The client refuses `FollowUnit` on a hostile**; One walks beside a follower by trt walk.
- **A respawn or reset of a living creature shows only as a new place**: read it as a place, not as `gone` / `seen`. A real
  despawn sends `gone`.
- **Played where a player can**: the accepts and turn-ins by the dialogs, the gossip by its option, the horn and the trap by
  the bag (`UseContainerItem`), the walks by trt walk.

Per card:

- **ds-sleeper** (Kerlonian 39059, triggers 2574532 / 2574531, Liladris 34183). Lead faction: One (Alliance): 5321 is Alliance
  only and Kerlonian an Alliance NPC. `[setup]` `quests_absent = [5321]`; One holds no Horn (the core's chest gives one only when
  absent; the Setup deletes a leftover with `.delitem 13536`, FALLBACK). `trash = "none"`: the walk legs keep 25 yd off every
  static camp (7.2), and what attacks is fought as escort defence.
  - Setup: as the rules (`.go creature 39059`), W2 on Kerlonian ("FollowerAI." on C++). `forbid_err` from Setup.
  - Accept: the quest dialog (`trtaccept 5321`); KE1: monster-say 6540 within 3 s; `.npc info` "Faction: 290."; he follows (his
    distance stays under 10 yd while One walks 20 yd). Expect_fail i3 / w1 (R1).
  - Horn: after the accept (the chest's 13536 is quest loot, `gameobject_loot_template` 13964 at -100: the chest opens only for
    a player with 5321 incomplete), walk back to Kerlonian's Chest (GO 176634), open it by click, loot; the bag holds 13536.
  - Sleep: One stands still out of combat for up to 50 s (10-45 s first timer); KE2: one of the three emotes and one of the four
    says within the window, he stops (distance grows when One walks 15 yd); KE3: the Horn from the bag with him selected; emote
    6612 within 3 s; he follows again. Repeat the horn whenever a sleep emote comes during later legs (the card's helper).
  - Wave1: walk the legs to trigger 2574532 (area 2077); KE4: monster-say 6867 within the window, 3 "dies." lines (2 Blackwood
    Totemic, 1 Blackwood Ursa), FALLBACK `.aoedamage` count 3. A `gps_probe` closes the window.
  - Wave2: walk to trigger 2574531 (area 331); KE5: 6868, 3 "dies." lines (2 Dark Strand Excavator, 1 Witchwing Slayer),
    FALLBACK `.aoedamage` count 3.
  - End: walk to Liladris; KE6: `.quest status 5321` "[COMPLETE]"; monster-say 6643; wire `gone 11218` within 3 s.
  - Turn-in: Liladris's dialog; KE11: "Rewarded: Yes".
- **ds-remtravel** (Remtravel 37085). Lead faction: One (Alliance): 731 is Alliance only. `[setup]` `quests_rewarded = [729]`,
  `quests_absent = [731]`. `trash = "none"`: his path is his; One fights only the ambushes.
  - Setup: as the rules; W2 ("EscortAI." on C++); `.npc info` "Faction: 55.". Accept: RT1 (925, "Faction: 10.", npc flags 0, he
    moves within 5 s). Expect_fail i3 / w1.
  - Walk: One follows 5 yd behind by trt walk (he is friendly: `FollowUnit` works); RT2 lines in clock windows from the accept
    mark (widened from the first C++ run, 7.1).
  - Ambush1 / Ambush2 / Ambush3: RT3 (1 scout), RT4 (2 scouts), RT5 (Bonesnapper and Geomancer), each a "dies." count with its
    FALLBACK `.aoedamage` (counts 1, 2, 2), 3 s into his fight: two scouts kill him in about 11 s (392 hp).
  - End: RT7 `.quest status 731` "[COMPLETE]" after 937. Home: RT8 the place read and "Faction: 55." within 10 s.
- **ds-thresh** (Gelkak 36625, the Threshwackonator 36626). Lead faction: One (Alliance). `[setup]` `quests_rewarded = [2098]`,
  `quests_absent = [2078]`. `trash = "none"`: the shore between them is open.
  - Setup: `.go creature 36625`; Accept 2078 at Gelkak (the key 7442 in the bag). Walk to the Threshwackonator (about 220 yd).
    W2 on it ("FollowerAI." on C++).
  - Gossip: TH1 the option (benilla, unverified text "[PH] Insert key"); select it; TH2 text emote 3012; it follows.
    Expect_fail i3 / w1.
  - Lead: walk back to Gelkak, stop 8 yd from him. Gelkak: TH3 monster-say 2704 (speaker Gelkak Gyromast), it attacks One.
  - Kill: TH4 "The Threshwackonator 4100 dies." (FALLBACK `.aoedamage` count 1), `.quest status 2078` "[COMPLETE]".
- **ds-therylune** (Therylune 36533). Lead faction: One (Alliance). `[setup]` `quests_absent = [945]`. `trash = "none"`: three
  Twilight Disciples and Firecaller Radison stand within 40 yd of her spawn; One keeps behind her and fights only what attacks.
  - Setup, W2 ("EscortAI."), Accept: TY1 (1189, "Faction: 79.").  Expect_fail i3 / w1.
  - Walk: follow her. Credit: TY2 "[COMPLETE]". Run: TY3 1188. Gone: TY4 `gone` then `seen` again within 75 s (a place read at
    her spawn).
- **ds-therylune-lost** (the same; the Setup also clears along her path to point 17 by GM hops with the 30 yd `.aoedamage`:
  the lost check needs her out of combat). Accept: TY1. Away: walk 120 yd back the way she came, wait 10 s out of combat. Back: TY5
  `.quest status 945` "[FAILED]"; the place read at her spawn within 10 s. Then `.quest remove 945` (cleanup).
- **ds-volcor-force** (Volcor 37096, Grimclaw 37101). Lead faction: One (Alliance). `[setup]` `quests_rewarded = [993]`,
  `quests_absent = [994, 995]`; premise: Grimclaw seen within 25 yd of (4773, 208) at the start (else "nelze posoudit" for VO6:
  his 413 s respawn after an earlier run). `trash = "none"`: the summons are subjects; the one Ursa near his spawn is
  killed in Setup if it stands within 25 yd of the path (FALLBACK, 7.2).
  - Setup, W2 ("EscortAI."), Accept: VO1. Wave1: VO2 1237, VO3 1250 and 2 "dies." (FALLBACK count 2). Wave2: 4 "dies."
    (FALLBACK count 4). Wave3: 2 "dies." (FALLBACK count 2). End: VO6 "[COMPLETE]", 1243, 1241, 1244, `gone` for both.
- **ds-volcor-stealth** (Volcor 37096). `[setup]` `quests_rewarded = [993]`, `quests_absent = [994, 995]`. Accept 995: VO8 1236
  within 3 s, aura 10849 within 10 s, `gone` within 20 s of the walk mark, `.quest status 995` "[COMPLETE]".
- **ds-terenthis** (Terenthis 37097). Lead faction: One (Alliance). `[setup]` `quests_rewarded = [993, 984]`, `quests_absent =
  [994, 995, 985, 990]`. Premises are set by FALLBACK `.quest add 995` + `.quest complete 995` and `.quest add 985` + `.quest
  complete 985` (the escort is measured by ds-volcor-stealth; the kills of 985 are not this module's). `trash = "none"`.
  - Selarin: turn in 995; TE1 `seen 3694` within 3 s, 1302, 1305, 1303, 1304 in clock windows. Expect_fail i3 / w1 (D7).
  - Again: within 60 s, `.quest remove 995`, `.quest add 995`, `.quest complete 995` (FALLBACK, 7.3), turn in again; TE2: no
    second `seen 3694`, no second 1305 (a `gps_probe` before the window's end). Expect_fail i3 / w1 (D8).
  - Grimclaw: turn in 985; TE3 `seen 3695`, 1245 and 1384 (green on both today).
  - Grimclaw-again: within 30 s, the same remove / add / complete for 985, turn in; TE4: one `seen 3695` only, no second 1245.
    Expect_fail i3 / w1 (D9).
- **ds-bear** (Tharnariun 37294, the nearest Rabid Thistle Bear spawn to him, 6.5). Lead faction: One (Alliance). `[setup]`
  `quests_absent = [2118]`. Setup kills and respawns that bear (`.die`, `.respawn`, the dummy card's lesson) so it is a 2164, and
  reads "AI-Information for Npc Entry 2164". `trash = "none"`.
  - Accept 2118 at Tharnariun (the trap 7586 in the bag). Trap: hop beside the bear (`.go creature`), `.gm off`, place the trap
    from the bag in its path, pull it with one hit so it walks into the trap; BR1 `seen 111148`; BR2 lua name "Captured Rabid
    Thistle Bear" within 10 s, quest log 1/1, it follows. FALLBACK: `.cast 9439 triggered` on it when it does not enter the trap
    in 30 s (the dummy card's cast).
  - Lead: walk to Tharnariun with the bear within 10 yd (well inside 180 s).
  - Turn-in: BR5 5937, 9457 in the combat log, `gone` for the bear within 6 s. Expect_fail i3 / w1 (D11).
- **ds-beached** (GOs 176190 for 4722 and 176191 for 4732). Lead faction: One (Alliance). `[setup]` `quests_rewarded = [4681]`,
  `quests_absent = [4722, 4732]`; no 12289 or 31834 in the bag (`.delitem`, FALLBACK). `trash = "none"`.
  - Same-item: `.go object 48551`, `.gm off`, 2 s, click, accept 4722: BE1 one 12289 in the bag (`GetItemCount(12289)` = 1),
    green on both.
  - Copy-item: `.go object 48521`, accept 4732: BE2 one 31834 (judged, both modes); `GetItemCount(12289)` recorded (2 on C++ by
    defect 3, 1 on rows): not judged.
- **ds-murkdeep** (GO 175320, the camp). Lead faction: One (Alliance). `[setup]` `quests_absent = [4740]`. Setup: `.go object
  48627`, accept 4740 at the poster by click; hop to (5015, 547) east of the camp; kill the 8 static Greymist Warriors within 40
  yd of the bonfire (SETUP FALLBACK `.aoedamage` with count 8: they would aggro and their name is wave 2's); wait for 8 "dies."
  lines; `.gm off`, 2 s. `trash`: the 8 statics, named and cleared in Setup.
  - Trigger: walk into the trigger (the bonfire). MU1 / MU3: `seen 2202` x3 within 3 s; 3 "Greymist Coastrunner dies."
    (FALLBACK count 3). Expect_fail i3 / w1.
  - Again: during wave 1, walk 15 yd out and back in; MU8: no fourth `seen 2202`.
  - Wave2: MU4 2 "Greymist Warrior dies." in the window from 25 s after the trigger mark (FALLBACK count 2).
  - Wave3: MU5 `seen 10323`, "Greymist Hunter dies.", Murkdeep attacks One. W2 on Murkdeep (C++ ScriptedAI lines).
  - Kill: MU7 "Murkdeep dies." (FALLBACK count 1), `.quest status 4740` "[COMPLETE]".

## 6. Open checks (the lab, read-only)

1. The start log of each C++ world has "[mod-zone-darkshore] Darkshore's scripts registered from the module" (W1); a rows world
   the disabled line or none.
2. The R1 ids are free on every world:
   `SELECT 'gs', COUNT(*) FROM generic_scripts WHERE id BETWEEN 5500501 AND 5500599 UNION ALL SELECT 'co', COUNT(*) FROM conditions
   WHERE condition_entry BETWEEN 5500501 AND 5500599 UNION ALL SELECT 'ae', COUNT(*) FROM creature_ai_events WHERE id BETWEEN
   5500501 AND 5500599 UNION ALL SELECT 'gm', COUNT(*) FROM gossip_menu WHERE entry BETWEEN 5500501 AND 5500599;` all 0.
   `SELECT id, COUNT(*) FROM quest_start_scripts WHERE id IN (731, 945, 5321, 994, 995) GROUP BY id;` only 945 (24 rows).
   `SELECT id, COUNT(*) FROM quest_end_scripts WHERE id IN (2118, 994, 985) GROUP BY id;` 994 and 985 only.
3. The wild bear's Rabies (BR4, D10): `SELECT * FROM creature_ai_events WHERE id = 216401;` and its script: timer and repeat
   against the C++ 5 s / 60 s.
4. Area trigger 1966's rows: `SELECT * FROM scripted_areatrigger WHERE entry = 1966; SELECT * FROM areatrigger_generic_script WHERE
   ...` (the table's key) and the core's order of the two (a log read of a rows world entering it).
5. The nearest Rabid Thistle Bear spawn to Tharnariun: `SELECT guid, position_x, position_y, position_z FROM creature WHERE id =
   2164 ORDER BY POW(position_x - 6437.5, 2) + POW(position_y - 397.5, 2) LIMIT 3;`
6. The Threshwackonator's text: `SELECT * FROM npc_gossip WHERE npc_guid = 36626; SELECT ID FROM npc_text WHERE ID = 718;`
7. The live spawns of the subjects (guids above) and their `spawntimesecs`, and that no 10323, 11836 or 3694 is spawned.
8. The rows world's start log: any "script not found" line for the twelve names (expected with the module absent; the cards'
   `forbid_err` starts after it).

## 7. Notes for the first runs, lab questions

1. The first C++ run of each escort records the timeline (the says, the ambush marks, the end) and the windows are widened from
   it; until then every window is a FALLBACK window.
2. The walk legs of ds-sleeper: from Kerlonian south along the Darkshore road to the Ashenvale border, then to Maestra's Post.
   Plan them from the C++ run's track; keep 25 yd off every camp, stop legs on open ground (a level 60 pulls from about 5 yd at a
   leg's end). Kerlonian must stay within 100 yd: never hop during the card.
3. `.quest remove` on a rewarded quest (ds-terenthis, Again and Grimclaw-again): confirm it clears the rewarded state so the
   quest can be added again; if not, the step needs a second character (a DECISION).
4. Therylune's 1188 / 1189 are Darnassian: confirm what benilla shows a Human (the line arrives as a monster-say; the card judges
   the speaker and chat type only).
5. The horn's range (spell 17536, range index 12): confirm One wakes him from 5 yd.
6. Do not run Murkdeep's card while another player stands at the camp: a living Murkdeep blocks the trigger (MU8).

## 8. Coverage check (Opus, 2026-11-15)

### 8.1 Every row to its card

| Card | Rows |
|---|---|
| ds-sleeper | W2, KE1, KE2, KE3, KE4, KE5, KE6, KE11 |
| ds-remtravel | W2, RT1, RT2, RT3, RT4, RT5, RT7, RT8 |
| ds-thresh | W2, TH1, TH2, TH3, TH4 |
| ds-therylune | W2, TY1, TY2, TY3, TY4 |
| ds-therylune-lost | W2, TY1, TY5 |
| ds-volcor-force | W2, VO1, VO2, VO3, VO4, VO6 |
| ds-volcor-stealth | W2, VO8 |
| ds-terenthis | W2, TE1, TE2, TE3, TE4 |
| ds-bear | W2, BR1, BR2, BR5 (BR2 also by zone-quest-dummy-spells Krok 1) |
| ds-beached | BE1, BE2 |
| ds-murkdeep | W2, MU1, MU3, MU4, MU5, MU7, MU8 |
| none (230 log read) | W1 |

### 8.2 Module defects and rows defects

The module defects are a fix on a branch off fork/1181dev (`fix/ds-module`); none changes what a card judges.

1. **Medium.** `ds:1086-1087`, `ds:1097-1150`: Tharnariun keeps raw `Player*` and `Creature*` pointers across a 3.7 s timer. A
   player who logs out, or a bear that vanishes (its 180 s timer) inside the show, leaves a dangling pointer that step 3 or 4
   dereferences. Fix: keep the guids and look them up each step. The rows copy the show as an end script whose source and target
   are resolved by the script engine at each row, so they carry no pointer.
2. **Medium.** `ds:1216`: Terenthis's 1 s lambda captures the raw `pQuestGiver`. If he is removed from the map inside that second
   (a grid unload), the lambda writes to freed memory. Fix: capture the guid and the map, or use `SetFactionTemporary`-style
   timed flags. The rows copy a row at delay 1 on Terenthis himself (the script's source), which the engine drops when he is gone.
3. **Low.** `ds:1233-1260`: the beached hook gives the old item ids on six quests whose source items are Turtle's copies 31830-31835
   (D12): a stray item each time. On 4722 / 4723 / 4725 the hook only duplicates what the core gives. Fix: drop the hook (return
   false) and let the core give the quest's source item; or give the quest's own `SrcItemId`. R1 does not copy the stray.
4. **Low.** `ds:155-176`, `ds:349-358`: Kerlonian's end line 6643 can come twice (the area 413 walk, then the Liladris check, which
   ignores `m_reached`). Rare on the plain way (1.2). Fix: test `m_reached` in the Liladris check.
5. **Low.** `ds:1312-1319` (Murkdeep's `Reset`): the Sunder and Net timers start at `urand(0, 5)` and `urand(0, 20)` ms, so both
   come at his first update. Fix: seconds (`urand(0, 5000)`, `urand(0, 20000)`) if that was the intent; the first C++ run records
   it (MU6).
6. **Low.** `ds:494`: Remtravel's faction 10 is set, not temporary. The end of the path respawns him (faction back), but the lost
   check's `ResetEscort` puts him home without a respawn (`esc:336-353`): he may stay faction 10 until his next respawn. Fix:
   `SetFactionTemporary(10, TEMPFACTION_RESTORE_RESPAWN | TEMPFACTION_RESTORE_REACH_HOME)`. To be confirmed in the lab (a lost
   Remtravel's `.npc info`).
7. **Trivial.** `ds:1127-1150`: Tharnariun's case 3 falls through into case 4 when no bear is near; case 4 tests the pointer, so
   the event just ends. Fix: a `break`.
8. **Trivial.** `ds:913-944`: Volcor sets npc flags on himself right after `ForcedDespawn`; his respawn sets them anyway
   (`ds:752-760`). Fix: drop the calls.
9. **Trivial.** `ds:1513`: `at_murloc_camp` reads `IsGameMaster()` before the null check of the player.
10. **Note, kept.** `ds:838-845`: Volcor's point 11 falls through into point 13 ("no break" by comment): 8 summons in all (2, 4,
    2). R1 copies it.
11. **Doc.** `ds:17-29`: the header's `ContentData` lists `npc_chasseur_grisebrume`, which does not exist, and omits
    `npc_triggerQuest5321`; `NPC_THERYSIL` 3585 and Volcor's `WAYPOINT` 16 are unused.

Rows defects:

- **R1 (high).** No rows for any subject: seven quests cannot be completed on a rows world (5321, 731, 945, 994, 995, 2078, 4740),
  the 2118 show and Selarin are missing, and the 994 / 985 turn-ins are not blocked (D1-D9, D11, D13).
- **R2 (low).** Quest 731 has `StartScript` 731 with no rows, and quest 945 has 24 orphan start-script rows nothing starts. R1
  fills the first and replaces the second.
- **R3 (closed).** The wild bear's Rabies cadence (D10), 6.3: the rows package 20261118280000 writes it; ds-bear judges BR4 on both modes.

**R1, the rows package `ds-rows`.** The free block **5500501-5500599** for Darkshore: no `55005xx` id in `sql`, `modules` or `src`
on fork/1181dev 529f4e076 (the `550xxxx` ids there are 55000xx-55003xx and one 55050xx); no SHEET on fork/tc/cards-new-way
064575a37 claims a `55005xx` id (Tanaris 5500001-5500099, Alah'thalas 5500101-5500199, 5500201-5500299, 5500301-5500399 and
5500401-5500499 are claimed); every id is under 16777215. Quest script ids are the quests' own: `qss` 731, 5321, 994, 995 are free;
`qss` 945 holds the 24 orphan rows (R1 deletes and replaces them, the restore puts them back); `qes` 2118 is free; `qes` 994 and
985 exist (R1 adds rows to them). The stamp comes after 20261118130000.

Layout:
- conditions 5500501-5500529: each R1 row carries the module-not-loaded test (the shared reversed SCRIPT_LOADED condition the
  other packages use, as 9420001 / 230121) combined with its own test: 5321 INCOMPLETE on the leader; the player in area 2077 /
  331; 2078 INCOMPLETE (the gossip option); no Sentinel Selarin 3694 within 40 yd; no Grimclaw 3695 within 40 yd; 4740 INCOMPLETE,
  the player alive and not a GM; no living Murkdeep 10323 near; the captured bear within 10 yd of the player.
- generic_scripts 5500530-5500574: the accepts (Kerlonian's follow at faction 290; Remtravel faction 10 with a restore at respawn;
  Therylune 79; Volcor's two starts), the sleep and the wake, the waves (the same summons, spots, despawn types and counts:
  Kerlonian 3 + 3 summoned **by the player**, Remtravel 1 / 2 / 2, Volcor 2 / 4 / 2, Murkdeep 3 / 2 / 1), the end shows (Volcor
  and Grimclaw, Tharnariun's heal and vanish), the Threshwackonator's follow and its turn to faction 14 at Gelkak.
- map events 5500575-5500579 (one per escort: Remtravel, Therylune, Volcor force, Volcor stealth, and Kerlonian's follower): the
  lost check every 5 s out of combat, a member lost when dead, beyond 100 yd or no longer holding the quest (the 1181dev
  `IsCurrentQuest` rule, `esc:235-236`), the fail for the group, the reset home (`START_MAP_EVENT` `datalong4` 6 =
  `ReturnToCombatStartPosition`); Kerlonian's vanishes without a fail (`fol`).
- gossip menu 5500580 on 6669 (`gossip_menu_id` 5500580): **its page row is npc_text 718**, which exists (npc_gossip 36626 today),
  so the menu is not dropped; one option "[PH] Insert key" under the 2078 condition, its action the follow script.
- creature_ai_events 5500581-5500599 with `ai_name` 'EventAI' on 11218, 112180, 2917, 3584, 3692, 6669, 3701 and 10323: Kerlonian's
  sleep timer and Liladris check, the triggers' Kerlonian-within-35-yd checks, the Threshwackonator's Gelkak-within-10-yd check,
  Murkdeep's phases and spells (with the timers of defect 5 copied as they stand).
- paths: the three `script_waypoint` paths copied to `creature_movement_template` of 2917, 3584 and 3692 (none exist today),
  started only by the accept scripts, the point actions as movement scripts.
- quest start scripts 731, 945, 5321, 994, 995 (`StartScript` of 945, 5321, 994 and 995 set to their own id), every row gated.
- quest end scripts: 2118 new (`CompleteScript` 2118); 994 gets, gated, a first row that ends the script when a Selarin stands
  within 40 yd and a summon of Selarin with the 1 s quest giver flag drop; 985 gets the gated block row for a Grimclaw within 40
  yd.
- spell_template 17536 effect 2 = SCRIPT_EFFECT 77 (the `qd6` pattern) and spell_scripts 17536 -> the wake script, gated.
- the area trigger 1966 row (6.4), gated, for Murkdeep's summon.
- the restore deletes every R1 row, puts back the 24 `qss` 945 rows and the old `StartScript` / `CompleteScript` / `ai_name` /
  `gossip_menu_id` values.

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

| Question | Answer |
|---|---|
| 1. can each check fall? | KE1 on no 6540 or "Faction: 80."; RT1 on no 925; TH1 on no option; TY1 on no 1189; VO1 on npc flags 3; TE1 on no `seen 3694`; TE2 / TE4 on a second Selarin / Grimclaw; BR5 on no 5937; BE2 on no 31834; MU3 on no Coastrunner; every death count on a missing "dies." line |
| 2. GM-set vs played | played: the chest, the horn, the accepts, the gossip, the trap, the walks, the fights, the turn-ins. GM-set: the hops, the reads, the marked FALLBACKs (`.aoedamage` counts, `.quest add/complete/remove` in ds-terenthis, `.cast 9439` in ds-bear, `.delitem`) |
| 3. places a player cannot reach | none: the road, the shore, the camps and Maestra's Post are open ground |
| 4. which world | `.npc aiinfo` of the subject (W2) in Setup; ds-beached by the world name; ds-murkdeep on Murkdeep at the end |
| 5. shortcut kills | only the marked FALLBACK `.aoedamage` with counts, and Setup's kill of the 8 static murlocs (not subjects) |
| 6. anchored windows | every window hangs on its act's mark (accept, point, wave, trigger, turn-in) and ends inside its step; chat forbids end with a `gps_probe` |
| 7. scaled | none (full paths, full waits, full waves) |
| 8. what the card does not see | the E and U rows (section 3); the emotes as text only; the gait |
| 9. console errors | `forbid_err` from Setup; none expected on C++ ("script not found" on a rows world is the start's, before the run, 6.8) |
| 10. staleness | `depends` = `core:modules/mod-zone-darkshore/`, `rows:<stamp of ds-rows>`, `trt:crates/trt/` (ds-bear also `rows:20261020190500`) |
| 11. Setup does only its subject | one hop to the subject, the premises, W2; ds-murkdeep clears the camp's 8 statics (named); ds-bear resets one bear |
| 12. the lead's faction | One (Alliance) everywhere: every quest is Alliance only (4.1) |

## DECISIONS (for the reviewer; the default first)

1. The lead faction.
   - Default: **One** (Alliance) for all 11 cards.
   - Alternative: Pali, the same plan; no Horde lead can take any quest here.
2. The beached stray item (defect 3, D12).
   - Default: the C++ is proven wrong (old ids against Turtle's per-quest copies): fix the module on `fix/ds-module` (return
     false, the core gives the source item); R1 does not copy the stray; ds-beached records the count meanwhile.
   - Alternative: keep the C++ as the reference (A16) and R1 copies the stray items.
3. Kerlonian's long escort.
   - Default: one card for the whole way (about 15 min), played; no scaling.
   - Alternative: cut it after Wave1 into a second card that starts by a fresh accept at Kerlonian and a run to the second trigger
     (the same length in sum; only useful if a run keeps failing late).
4. ds-terenthis's second turn-ins.
   - Default: `.quest remove` / `.quest add` / `.quest complete` FALLBACKs on One (7.3 confirms `.quest remove` clears the reward).
   - Alternative: a second Alliance character (Pali) turns in while Selarin stands; needs a grouped login.
5. The dangling pointers (defects 1 and 2).
   - Default: fix with guids on `fix/ds-module`; no card judges them; R1 has none by construction.
   - Alternative: leave them (rare windows) and note them only.
6. The bear's 180 s vanish (BR3) and Rabies (BR4).
   - Default: U (BR3 equal by `qd6`, BR4 by 6.3). Closed: BR4 is M (the ds-bear step Rabies); BR3 stays U.
   - Alternative: a 4 min ds-bear-vanish card that captures and waits.
7. Volcor's 8 summons (note 10).
   - Default: keep (the comment says the fall-through is meant); R1 copies 2 / 4 / 2.
   - Alternative: add the `break` (2 / 2 / 2) on `fix/ds-module` and in R1.
8. Murkdeep's first-spell timers (defect 5).
   - Default: the first C++ run records them; R1 copies them as they stand; a fix to seconds only with a decision.
   - Alternative: fix now to seconds in both.

## Counts

81 mechanic rows: M 47, E 12, U 22. 46 of the 47 M are read by a new card; W1 has none (a log read, 6.1). BR2 is also read by
the existing zone-quest-dummy-spells Krok 1.

| Class | Rows |
|---|---|
| M (47) | W1, W2, KE1, KE2, KE3, KE4, KE5, KE6, KE11, RT1, RT2, RT3, RT4, RT5, RT7, RT8, TH1, TH2, TH3, TH4, TY1, TY2, TY3, TY4, TY5, VO1, VO2, VO3, VO4, VO6, VO8, TE1, TE2, TE3, TE4, BR1, BR2, BR4, BR5, BE1, BE2, MU1, MU3, MU4, MU5, MU7, MU8 |
| E (12) | KE8, KE10, KE12, RT9, RT12, TH5, TY7, VO9, VO10, VO12, BR8, BE3 |
| U (22) | W3, KE7, KE9, KE13, RT6, RT10, RT11, TH6, TY6, TY8, VO5, VO7, VO11, TE5, BR3, BR6, BR7, MU2, MU6, MU9, MU10, MU11 |

D: 15:

| Class | Count | D |
|---|---|---|
| module wrong | 1 | D12 |
| rows wrong | 11 | D1, D2, D3, D4, D5, D6, D7, D8, D9, D11, D13 |
| equal on both | 3 | D10, D14, D15 |

Module defects: 11 items: medium 2 (items 1, 2), low 4 (items 3-6), trivial 3 (items 7-9), note 1 (item 10), doc 1 (item 11).
Rows defects: 3 (R1 high, R2 low, R3 open). Rows wip: **needed** (R1, one package `ds-rows`, ids 5500501-5500599, quest start
scripts 731, 945, 5321, 994, 995, quest end scripts 2118 and 994 / 985 rows).

Old cards: none in the flat set; `_general/_world/zone-quest-dummy-spells` Krok 1 keep (BR2); the Ashenvale Feero cards keep, not
this module (section 2).

Open checks: 8 (6.1-6.8).

New cards: 11, all led by One (Alliance):

| Folder | Cards |
|---|---|
| `The-Sleeper-Has-Awakened` | ds-sleeper |
| `The-Absent-Minded-Prospector` | ds-remtravel |
| `Gyromasts-Revenge` | ds-thresh |
| `Therylunes-Escape` | ds-therylune, ds-therylune-lost |
| `Escape-Through-Force` | ds-volcor-force |
| `Escape-Through-Stealth` | ds-volcor-stealth |
| `Terenthis` | ds-terenthis |
| `Plagued-Lands` | ds-bear |
| `Beached` | ds-beached |
| `WANTED-Murkdeep` | ds-murkdeep |
