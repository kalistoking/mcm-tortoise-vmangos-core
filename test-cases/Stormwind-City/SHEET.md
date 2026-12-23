# Stormwind City (map 0, zone 1519): the audit sheet

Opus 5.5, 2026-11-16 (the coverage check of the zone module). Same structure as `test-cases/Loch-Modan/SHEET.md`,
`test-cases/Ironforge/SHEET.md` and `test-cases/Westfall/SHEET.md`; the escort model is Westfall's Daphne and Loch Modan's Miran
(an `npc_escortAI` started at a quest accept) with the lessons of `test-cases/Searing-Gorge/` and the reviews
`test-cases/Thunder-Bluff/REVIEW-cards.md` and `test-cases/Loch-Modan/REVIEW-cards.md`. the owner’s rule of 2026-11-02: a zone is
done like a dungeon, by its module and not by the flat cards; measure the C++ first, then make the rows identical (rows that differ
from the C++ are a rows defect unless the C++ is proven wrong). Row ids (BA3, GL8 ...) are cited in the quotes of the cards to be
generated; D-numbers are the parity differences of section 1.10.

It covers the whole module `modules/mod-zone-stormwind-city`: **seven registered names**, legacy named scripts (`sc:1282-1326`),
no dead struct (every struct and function in the file is reached by one of the seven):
- `npc_bartleby` (Bartleby 6090): an AI and a quest accept hook. Accepting 1640 "Beat Bartleby" turns him hostile and he attacks;
  he cannot die, and a player's blow that would take him under 15 % ends the fight with the quest's event done (`sc:41-104`).
- `npc_dashel_stonefist` (Dashel Stonefist 4961): an AI and a quest accept hook. Accepting 1447 "The Missing Diplomat" makes him
  say 1961, turn hostile and fight beside two summoned Old Town Thugs 4969; at 20 % he gives up (1712), and after a short scene
  (1713, 1716, 1715, the thugs walk off) the player's group has 1447 complete (`sc:110-482`).
- `npc_lady_katrana_prestor` (Lady Katrana Prestor 1749): a gossip hello and select. With 4185 "The True Masters" in the log, an
  option opens a chain of three pages (2694, 2695, 2696); the last option closes it and gives 4185's event (`sc:484-528`).
- `npc_tyrion` (Tyrion 7766): an AI, a gossip hello and a quest accept hook; `npc_tyrion_spybot` (Tyrion's Spybot 8856) and
  `npc_lord_gregor_lescovar` (Lord Gregor Lescovar 1754): two `npc_escortAI`s. Together they are "The Attack!" (434): the Spybot,
  disguised as Priestess Tyriana, walks into the keep's garden and fetches Lescovar; Lescovar sends his guards away, meets Marzon
  the Silent Blade 1755 (a summon), and after the talk Tyrion yells "KILL THEM!": both turn hostile, and 434 needs Lescovar dead
  (`sc:533-1206`).
- `npc_master_wood` (Master Wood 8383): an AI. An Alliance player's /rude four times gets three lines and a fifth makes him charge
  the player; /wave, /bow, /salute and /flex get an animation (`sc:1212-1280`).

With them, the base data those hooks lean on: the eleven templates, the spawns, the two escort paths in `script_waypoint`, the 27
texts, the four quests and their chains, the gossip pages 2393/2394/2693-2696 and the factions 11, 12, 14, 17, 35, 64, 84, 122,
168, 189.

**Count:** 86 mechanic rows: M 54, E 20, U 12 (W1 is a log read for the lab). **Cards: 7** new (`sc-` prefix, none exist):
sc-bartleby, sc-dashel, sc-katrana, sc-the-attack, sc-the-attack-idle, sc-the-attack-lost, sc-master-wood. No old card covers the
module. **Rows today** (fork/1181dev **a19509941**, the base world and every dated update): all seven units have `ai_name` ''
and `gossip_menu_id` 0, none of the four quests has a `StartScript`, and nothing names 6090, 4961, 4969, 1749, 1754, 1755, 7766,
8856 or 8383 in `creature_ai_events`, any script table, `conditions`, `gossip_menu`, `sql/d6` or `sql/wip_updates`. On a rows
world **every quest of the module is uncompletable**: 1640 (Bartleby stays friendly), 1447 (Dashel stays friendly, no thugs),
4185 (no option at Lady Prestor: the Alliance Onyxia attunement chain stops at its second step) and 434 (the Spybot never moves,
Lescovar stays friendly and unkillable for the Alliance); Master Wood ignores every emote. **A rows wip package is needed**
(R1, section 8.2; free ids **5501101-5501199**, the block reserved for Stormwind City; quest start scripts 434, 1447 and 1640).
**D: 18** (module wrong 2, rows wrong 10 of which one cosmetic, open 3, accepted 0, equal on both 3). **Module defects: 13 items** (medium 3, low 5,
trivial 3, doc 2). **Rows defects: 1** (R1 high: no rows at all). **Lead faction (4.1):** every card plays **One**, the level 60
Human Paladin (Alliance, alone): every quest is Alliance only (`RequiredRaces` 589), every NPC is a Stormwind or Ironforge
citizen, Master Wood answers only the Alliance, and a Horde lead would be attacked by the city guards.

Research only: no run, no MySQL, no lab, no trt.exe. Live-only facts are open checks in section 6; lab questions in section 7.
Sources:

- **C++** = `modules/mod-zone-stormwind-city/` on fork/1181dev **a19509941** (the module's last commit **bfc12d0a1**, 2026-11-10),
  read by `git show`. This worktree is tc/sc-sheet off fork tc/cards-new-way cfe6d914e. 1328 + 22 lines of C++, the README and
  the conf:
  - `sc` = `src/stormwind_city.cpp` (1328):
    - the header `sc:17-28`: the SDComment names "Quest support: 1640, 1447, 4185, 11223 (DB support required for spell 42711)";
      neither 11223 nor 42711 is in the file (defect 12).
    - **Bartleby** `sc:41-104`: `FACTION_ENEMY` 168, `QUEST_BEAT` 1640. The constructor keeps his normal faction, `Reset` puts it
      back. `AttackedBy` `sc:63-69`: attacks an attacker that is not friendly if he has no victim. `DamageTaken` `sc:71-85`: if the
      blow is lethal or leaves him under 15 %, the damage becomes 0; if the dealer is a player, `AreaExploredOrEventHappens(1640)`;
      then `EnterEvadeMode` (always). `QuestAccept` `sc:88-99`: for 1640, faction 168 and `AttackStart(player)` through a C-style
      cast of his AI; returns true.
    - **Dashel** `sc:110-482`: texts 1961 (`SAY_PROGRESS_1`), 1712, 1713, thug 1716, thug 1715; quest 1447; Old Town Thug 4969;
      factions 189 (fight), 122 (normal), 35 (stand-down). Phases NONE 0, SAY1 1, SAY2 2, SAY3 4, WALK_AWAY_1 5, WALK_AWAY_2 6,
      QUEST_COMPLETE 7. The thugs' walk-away points `sc:143-146`: (-8669.34 448.36 99.74) and (-8686.40 447.60 99.99).
      - `Reset` `sc:183-216`: if the quest fight was on, `GroupEventFailHappens(1447)` and the living thugs `UnSummon`; then
        the guids and flags cleared, delay 3000, `UNIT_NPC_FLAG_QUESTGIVER` set, faction 122, the player guid cleared.
      - `DamageTaken` `sc:218-263`, during the quest fight: lethal or **already** under 20 % (the current health, before the
        blow) -> damage 0, text 1712, `RemoveAllAuras`, faction 35, `DeleteThreatList`, `CombatStop`, `MoveTargetedHome`; each
        living thug the same (faction 35, home) and `thugsAlive`; the fight flag off, the dialog flag on.
      - `UpdateAI` `sc:265-363`: SAY1 after 3 s -> 1713; SAY2 after 3 s -> thug 1 says 1716; SAY3 after 1.5 s -> thug 2 says
        1715; WALK_AWAY_1 after 1 s -> `ResetThug(0)`; WALK_AWAY_2 after 1.5 s -> `ResetThug(1)`; QUEST_COMPLETE after 1 s ->
        `GroupEventHappens(1447, Dashel)`, `Reset`. `ResetThug` `sc:365-378`: walk to its point, `DespawnOrUnsummon(3000)`.
      - `JustReachedHome` `sc:381-391`: with the dialog on, SAY1 if a thug lives, else QUEST_COMPLETE. `JustDied` `sc:393-406`:
        the thugs unsummoned. `SummonedCreatureJustDied` / `SummonedCreatureDespawn`: the thug's guid cleared. All units are kept
        as `ObjectGuid`s: no pointer outlives its unit.
      - `QuestAccept` `sc:430-477`: text 1961 to the player, `SetPvP(false)`, faction 189, `UNIT_NPC_FLAG_QUESTGIVER` removed, the
        player kept; thug 1 at (-8676.08 443.74 99.63 o 3.98), thug 2 at (-8685.42 443.13 99.53 o 5.76), both
        `TEMPSUMMON_TIMED_OR_DEAD_DESPAWN` 30000, `AttackStart(player)`, `UNIT_FLAG_IMMUNE_TO_NPC` removed; **thug 1's failure
        returns false after the faction and flag changes** (defect 6); the fight flag on; Dashel's `AttackStart(player)`.
    - **Lady Katrana Prestor** `sc:484-528`: hello: the quest menu if she is a quest giver; with 4185 INCOMPLETE the option
      "Pardon the intrusion, Lady Prestor, but Highlord Bolvar suggested that I seek your advice."; page 2693. Select: INFO_DEF ->
      "My apologies, Lady Prestor." on 2694; +1 -> "Begging your pardon, Lady Prestor. That was not my intent." on 2695; +2 ->
      "Thank you for your time, Lady Prestor." on 2696; +3 -> close, `AreaExploredOrEventHappens(4185)`. The select does not read
      the quest again (defect 11).
    - **The Attack!** `sc:533-575`: quests 2746 and 434; factions 14 (enemy), 12 (Lescovar), 84 (Marzon); Lescovar 1754, Marzon
      1755, Royal Guard 1756, the priestess 7779, Tyrion 7766, Spybot 8856; displays Tyriana 6703, Spybot 1159; pages 2393
      (default) and 2394 (event running); texts 4593 (Spybot), 3761 (Tyrion), 3781 / 3782 / 3762 / 3791 (as Tyriana), 3783 /
      3690 (guards), 3784 / 322 / 3721 / 323 / 326 / 3934 (Lescovar), 324 / 325 / 3936 (Marzon), 4613 (Tyrion); stealth 8874.
    - `npc_tyrionAI` `sc:582-610`: `Reset` sets `UNIT_NPC_FLAG_QUESTGIVER` and the event flag off; `GetAIInformation` prints
      "TYRION: Event running: [YES/NO]"; ready when a living Spybot is within 166 yd (`VISIBLE_RANGE`, `ScriptMgr.h:2294`).
    - `npc_lord_gregor_lescovarAI : npc_escortAI` `sc:615-908`:
      - `Reset` returns early while escorting, else the timer and phase to 0. `RespawnInvolvedCreatures` `sc:639-653`: each kept
        guard `ForcedDespawn(0)` then `Respawn()`; the priestess `Respawn()`.
      - `JustDied` `sc:655-672`: faction 14 -> 12; with Marzon missing or dead: the involved respawned, Tyrion
        `UNIT_NPC_FLAG_QUESTGIVER` and a full `Reset`. It does not call `npc_escortAI::JustDied` (defect 4).
      - `SummonedCreatureJustDied` `sc:674-690`: Marzon dead while Lescovar is dead -> the involved respawned, Tyrion quest giver,
        the event flag off. `SummonedCreatureDespawn` `sc:703-717`: Marzon despawned -> the same, always.
      - `Aggro` `sc:692-701`: with Marzon: Marzon yells 3936, Lescovar yells 3934, Marzon attacks the attacker; phase 13.
      - `WaypointReached` `sc:719-767`, **nothing without the escort's player**: 13 -> the guards face him, text 322, phase 1 in
        3.5 s, pause; 17 -> phase 4 in 1.5 s, pause; 20 -> faction 12, Marzon stealth and `ForcedDespawn(0)`; 21 -> the involved
        respawned, Tyrion reset, Marzon despawned if not in combat.
      - `UpdateAI` `sc:769-902`: 1 -> each living guard with no victim says 3690 and walks to (-8364.07 406.775 122.274) /
        (-8353.91 415.318 122.274), 3 s; 2 -> unpause; 4 -> Marzon summoned at (-8407.71 482.117 123.76 o 4.79),
        `TEMPSUMMON_TIMED_OR_DEAD_DESPAWN` 60 s, stealthed, walks to (-8406 470 123.76), 10 s, pause; 5 -> emote 3721, 5 s; 6 ->
        Marzon's stealth off, 323, 5 s; 7 -> Marzon 324, 5 s; 8 -> 326, 4 s; 9 -> Marzon 325, 3 s; 10 ->
        `GroupEventHappens(434)` for the escort's player, Tyrion yells 4613, both `SetPvP(false)` and faction 14, 5 s; 11 -> out
        of combat Marzon walks to (-8419 486.26 123.75), in combat he attacks Lescovar's victim, unpause, **no new timer**; 12 ->
        Lescovar joins Marzon's fight (every update from now on); 13 (from `Aggro`) -> **every update**: a dead escort player ->
        unpause, faction 12, Marzon 84, `RespawnInvolvedCreatures` (defect 3); out of combat -> unpause. After the switch: a dead
        Marzon on 14 goes back to 84; `npc_escortAI::UpdateAI`; melee.
    - `npc_tyrion_spybotAI : npc_escortAI` `sc:914-1155`: `Reset`: display 1159, scale 0.3; early return while escorting; else
      the phase to 0 and the closest living Tyrion within 166 yd quest giver with the event flag off. `Aggro` empty.
      `AreCreaturesRequiredForQuestPresent` `sc:956-1025`: true at once when the guids are kept; else the priestess, Tyrion and
      Lescovar within 166 yd (a dead Lescovar respawned), the Royal Guards within 40 yd (a dead one respawned), the first two kept;
      its null checks are dead code, it never returns false (defect 10). `WaypointReached` `sc:1027-1100`: 1 -> Tyrion faces it
      with `EMOTE_STATE_USESTANDING`, display 6703, scale 1, pause, phase 1 in 5 s; 2 -> the priestess `ForcedDespawn(0)`, Tyrion
      says 3761 to the player; 6 -> 3781, the guards face it, phase 2 in 5 s, pause; 18 -> 3762, Lescovar faces it, phase 5 in 5 s,
      pause. `UpdateAI`: 1 -> Tyrion's emote off, unpause; 2 -> guard 1 says 3783, 5 s; 3 -> 3782, both guards kneel, unpause; 5 ->
      Lescovar says 3784, 5 s; 6 -> 3791, 5 s; 7 -> Lescovar's escort `SetMaxPlayerDistance(200)`, `Start(false, player)` (no
      quest), the guards', Tyrion's and the priestess's guids handed over, 1 s; 8 -> unpause.
    - `GossipHello_npc_tyrion` `sc:1161-1182`: ready (event off and a Spybot near) -> the quest menu if quest giver, page 2393;
      else page 2394 and no quest. `QuestAccept_npc_tyrion` `sc:1184-1206`: event on -> returns false (the core has already
      added the quest, defect 9); for 434: the closest Spybot says 4593, `SetMaxPlayerDistance(200)`, `Start(false, player,
      nullptr, false, false)`; Tyrion's `UNIT_NPC_FLAG_QUESTGIVER` removed, the event flag on.
    - **Master Wood** `sc:1212-1280`: texts 1403, 1404, 1402. `ReceiveEmote`: only an Alliance player, out of combat, in line of
      sight. RUDE: count 1 -> 1403, 2 -> 1404, 3 -> 1402, **4 -> nothing**, 5 -> `MoveCharge(player, 1000, true)` and the count
      to 0; WAVE -> `EMOTE_ONESHOT_WAVE`; BOW -> `EMOTE_ONESHOT_FLEX`; SALUTE -> `EMOTE_ONESHOT_SALUTE`; FLEX ->
      `EMOTE_ONESHOT_LAUGH`. The count is the creature's, for every player, and only `Reset` clears it (defect 8).
    - `AddSC_stormwind_city` `sc:1282-1326`: npc_bartleby (AI, accept), npc_dashel_stonefist (AI, accept),
      npc_lady_katrana_prestor (hello, select), npc_lord_gregor_lescovar (AI), npc_tyrion_spybot (AI), npc_tyrion (AI, accept,
      hello), npc_master_wood (AI).
  - `ldr` = `src/mod_zone_stormwind_city_loader.cpp` (22): `ldr:15` reads `mod-zone-stormwind-city.Enable` (default true);
    `ldr:17` "[mod-zone-stormwind-city] disabled by mod-zone-stormwind-city.Enable -- no script registered"; `ldr:21`
    "[mod-zone-stormwind-city] Stormwind City's scripts registered from the module".
  - `conf` = `conf/mod-zone-stormwind-city.conf.dist` (12): `conf:12` `Enable = 1`. `readme` = `README.md` (17): `readme:15` says
    the core gives the creatures their `ai_name` when the module is off; every `ai_name` is '' (defect 13).
- **Core** at fork/1181dev, read by `git show`:
  - `ScriptedEscortAI.cpp`: `JustDied` 168-180 (the escorting mark cleared, the escort quest failed if any); `JustRespawned`
    182-196 (state to none, faction to the template's); `IsPlayerOrGroupDeadOrAway` 216-247 (grouped: lost when every online
    member is dead, beyond the max distance, or without the escort quest; alone: dead or beyond; no player found -> never lost);
    the lost check 311-331 (every 5 s, escorting and not returning, no quest giver flag, out of combat); `Start` 474-501 (refused
    in combat or while escorting; "EscortAI Start with 0 waypoints").
  - `Player.cpp`: `AddQuest` 14990-15020 (the C++ accept hook, its return value ignored, then the quest's `StartScript`);
    `CanCompleteQuest` 14729; `FailQuest` 15415; `AreaExploredOrEventHappens` 15969; `GroupEventHappens` 15994;
    `GroupEventFailHappens` 16011.
  - `ScriptMgr.cpp`: `OnQuestAccept` 4996-5020; `LoadQuestEndScripts` 3754-3764; `LoadQuestStartScripts` 3766-3776 (an id that is
    not a quest logs an error). `ScriptMgr.h`: the script commands (7 `QUEST_EXPLORED`, 52 `INVINCIBILITY`, 60
    `START_WAYPOINTS`, 84 `SET_GOSSIP_MENU` ...).
  - `CreatureEventAI.cpp:1916-1931` (`ReceiveEmote` for `EVENT_T_RECEIVE_EMOTE` 22); `Conditions.h:279` (`CONDITION_SCRIPT_LOADED`
    62, reversed by flag 0x1 at `:522`); `ObjectMgr.cpp:8539-8564` (`LoadGossipMenu` drops a page with no `npc_text`);
    `MotionMaster.cpp:878-884` (`MoveCharge(target, delay, triggerAutoAttack)`); `Commands.cpp:2954` (`.aoedamage`), `:4228-4276`
    (`.quest status`, "Quest ID: %u - [%s] - Rewarded: %s"), `:10715` (`.npc aiinfo`); `GameObject.cpp:1278-1284`;
    `SharedDefines.h:412-496` (`TEXTEMOTE_BOW` 17, `FLEX` 41, `RUDE` 77, `SALUTE` 78, `WAVE` 101).
- **Rows** on fork/1181dev, read as files:
  - `w0510` = `sql/database_updates/world/20260510092659_world.sql` (`creature_template`): `w0510:3518` 1749 (lvl 62, faction 12,
    npc_flags 3, menu 0, ai '', `npc_lady_katrana_prestor`), `:3523` 1754 (lvl 31, 1217 hp, faction 12, npc_flags 0,
    `npc_lord_gregor_lescovar`), `:3524` 1755 (lvl 30, 1102 hp, faction 12, npc_flags 2, no script), `:3525` 1756 (lvl 60, faction
    11, spell list 17560, `EventAI`), `:6084` 4961 (lvl 26, 866 hp, faction 122, npc_flags 3, unit_flags 4608 = PvP + 0x200,
    `npc_dashel_stonefist`), `:6092` 4969 (lvl 25-26, 936 hp, faction 17, unit_flags 4608), `:6827` 6090 (lvl 10, 218 hp,
    faction 12, npc_flags 2, `npc_bartleby`), `:7544` 7766 (lvl 37, faction 64, npc_flags 3, `npc_tyrion`), `:7557` 7779 (faction
    12), `:7811` 8383 (lvl 60, faction 12, npc_flags 2, `npc_master_wood`), `:7998` 8856 (lvl 25, display 1159, faction 64,
    npc_flags 0, `npc_tyrion_spybot`). Every `ai_name` of the module's units is ''; every `gossip_menu_id` 0.
  - `w0605` = `.../20260605181338_world.sql`: `:7071` 7766 scale 1.15, `:7087` 8856 scale 0.3 (nothing else changes them later).
  - `w0507` = `.../20260507165648_world.sql` (`quest_template`): `:1410` 434 "The Attack!" (races 589, `QuestFlags` 2,
    `SpecialFlags` 2, `ReqCreatureOrGOId1` 1754 x1, next 394); `:2262` 1447 (589, `SpecialFlags` 2, prev 1246, next 1247, no
    objective); `:2356` 1640 (589, `SpecialFlags` 2, prev 1639, next 1665); `:3088` 4185 (589, `QuestFlags` 10, `SpecialFlags` 2,
    prev 4184, next 4186). `w0516` = `.../20260516210743_world.sql:396-399`: 434's prev to 2746. None has a `StartScript` or
    `CompleteScript`; `.../20260511154529_world.sql` changes only texts.
  - `rel` = `.../20260507184157_world.sql` (enders `rel:13-6159`, givers from `rel:6160`): 434 Tyrion gives `rel:8390`, Elling
    Trias 482 ends `rel:227`; 1447 Dashel gives `rel:7794` and ends `rel:1628`; 1640 Bartleby gives `rel:8088` and ends `rel:1885`;
    4185 Bolvar 1748 gives `rel:6725` and ends `rel:559`. Lady Prestor ends 396 and 41768 (`rel:566-567`).
  - `cre` = `sql/base/tw_world_creature.sql`: Bolvar 10495 (-8439.98 329.39 122.58); Lady Prestor 10497 (-8437.96 331.03 122.76,
    600 s); Lescovar 10502 (-8332.95 394.82 122.458, 120 s); Tyrion 43667 (-8409 450.793 123.76, 30 s); the priestess 43690
    (-8357.39 413.39 122.27, 555 s); Spybot 45707 (-8408 450.74 123.76, 240 s); Elling Trias 79668 (-8854.12 575.65 101.15);
    Dashel 79741 (-8681.22 432.53 99.30, 270 s); Bartleby 2555334 (-8610.57 385.29 102.93, 25 s); Master Wood 2556006 (-8706.6
    316.84 103.11, 25 s); Royal Guards 10523 (-8394.09 449.42) and 10524 (-8388.84 453.09) by Tyrion, 10525 / 10526 in the
    garden, 10511-10522 and 51984 in the throne room (430 s). Every spawn named here has `movement_type` 0; no dated update moves
    or adds one.
  - `swp` = `sql/base/tw_world_script_waypoint.sql`: 8856 points 1-19 (144 yd: Tyrion's spot -> 6 at 33 yd -> down to the garden,
    18 at (-8335.58 393.52), 19 at its end); 1754 points 1-22 (156 yd: the garden -> 13 at (-8390.25 449.25) at 107 yd -> 17 at
    (-8405.52 466.18) at 130 yd -> back over 16, 15, 14 to 22 (-8388.5 447.31)); every wait 0; no update touches them.
  - `bt` = `sql/base/tw_world_broadcast_text.sql`: the 27 texts, say unless noted: 322 "It's time for my meditation, leave me.",
    323 "There you are. What news from Westfall?", 324 "VanCleef sends word that the plans are underway...", 325 "Very well. I
    will return then.", 326 "Hmm, it could be that meddler Shaw...", 1402 "You're pushing it, $n.", 1403 "Don't make me go
    medieval on you.", 1404 "Keep it up, $n, and I'll beat some manners into you.", 1712 "Okay, okay! Enough fighting...", 1713
    "It's okay, boys. Back off...", 1715 "Yeah, okay, boss. No problem.", 1716 "All right, boss. You sure though?...", 1961 "Now
    you're gonna get it good, $n!", 3690 "Yes, sir!", 3721 "%s waits for the guards to be out of sight." (emote), 3761 "Wait here,
    $n. Spybot will make Lescovar come out...", 3762 "Milord, your guest has arrived...", 3781 "Good day to you both. I would
    speak to Lord Lescovar.", 3782 "Thank you. The Light be with you both.", 3783 "Of course. He awaits you in the library.", 3784
    "Ah, thank you kindly. I will leave you to the library...", 3791 "I shall use the time wisely, milord. Thank you.", 3934
    "What?! How dare you!" (yell), 3936 "The Defias shall succeed!..." (yell), 4593 "By your command!", 4613 "That's it! That's
    what you were waiting for! KILL THEM!" (yell); the pages 4705, 4706, 4990, 4992, 4994, 4996.
  - `nt` = `sql/base/tw_world_npc_text.sql`: 2393 -> 4705, 2394 -> 4706, 2693 -> 4990, 2694 -> 4992, 2695 -> 4994, 2696 -> 4996:
    every page the C++ sends exists. `gm` = `sql/base/tw_world_gossip_menu.sql`: (1761, 2393) exists and no `creature_template`
    names 1761.
  - `fac` = `sql/base/tw_world_faction_template.sql` with `w0513` = `.../20260513084003_world.sql:610-641` (84 now faction 189,
    masks unchanged): 11 (our 3, hostile 12: the guards are hostile to the monster mask 8), 12 (our 2, hostile 4), 14 (our 8,
    hostile 1), 17 (our 8, hostile 1), 35 (friendly to all), 64 / 84 / 122 (our 2, hostile 4), 168 (our 0, hostile 1), 189 (no
    masks).
  - `cmt` = `sql/base/tw_world_creature_movement_template.sql`: 6090 points 1-9 with scripts 609001, 609003, 609006 (emote 7) and
    609009 (emote 39), unused (his spawn has `movement_type` 0).
  - Nothing else: no `creature_ai_events`, `creature_spells`, `quest_start_scripts`, `quest_end_scripts`, `creature_linking`,
    `npc_gossip`, `gossip_menu_option`, `conditions` or `generic_scripts` row names any of the module's entries or quests.
    `areatrigger_template` 284 and 382 sit on Dashel's spot (`w0513`), with no row in any areatrigger table: nothing.
- **Old cards**: `<wow>/source/tortoise-restoration-tool/Claude outputs/karty/test/*.toml` (section 2).

## 1. Inventory

### 1.1 Units, texts, quests (map 0)

| Unit | Entry | Spawn | Faction | Script | Role |
|---|---|---|---|---|---|
| Bartleby | 6090 | 2555334 | 12 (168 in the fight) | npc_bartleby | 1640 giver, ender, the fight |
| Dashel Stonefist | 4961 | 79741 | 122 (189 fight, 35 stand-down) | npc_dashel_stonefist | 1447 giver, ender, the fight |
| Old Town Thug | 4969 | summons | 17 (35 stand-down) | none | Dashel's two helpers |
| Lady Katrana Prestor | 1749 | 10497 | 12 | npc_lady_katrana_prestor | 4185's gossip |
| Highlord Bolvar Fordragon | 1748 | 10495 | | none (not the module's) | 4185 giver and ender |
| Tyrion | 7766 | 43667 | 64 | npc_tyrion | 434 giver, the event's head |
| Tyrion's Spybot | 8856 | 45707 | 64 | npc_tyrion_spybot | escort 1, disguised as the priestess |
| Priestess Tyriana | 7779 | 43690 | 12 | none | despawned and respawned by the event |
| Lord Gregor Lescovar | 1754 | 10502 | 12 (14) | npc_lord_gregor_lescovar | escort 2, 434's kill |
| Marzon the Silent Blade | 1755 | summon | 84 (14) | none | Lescovar's contact |
| Stormwind Royal Guard | 1756 | 10523, 10524 (+10525, 10526) | 11 | none (EventAI) | sent away, respawned |
| Elling Trias | 482 | 79668 | | none | 434 ender |
| Master Wood | 8383 | 2556006 | 12 | npc_master_wood | the emotes |

### 1.2 The way in

All spots are in Stormwind City, map 0, reached by `.go creature <guid>` in the Setup (the subject is the NPC, not the walk to
it). Nothing hostile stands near any of them: no Stormwind City Guard 68, Patroller 1976 or Royal Guard spawn and no guard
patrol point (`creature_movement`) lies within 40 yd of Bartleby, Dashel or Master Wood (`cre`, base); the nearest Royal Guards
stand 15-20 yd from Tyrion and are the event's own. Every fight of the module is with a unit made hostile only for the player
(factions 168, 189, 17, 14), on the spot of the quest giver.

How the city stands to the fights (`fac`): Bartleby on 168 has an empty own mask, so the guards (hostile mask 12) never attack
him, but his hostile mask 1 makes him hostile to them (open check 6.4). The thugs on 17 and Lescovar / Marzon on 14 are in the
monster mask 8: the guards (11) are hostile to them and would join if near (none is within 40 yd of Dashel; the two Royal Guards
by Tyrion are sent to the garden before the faction flip, open check 6.5). Dashel on 189 has no masks: nobody joins.

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the boot log names the module's state | `ldr:17` / `ldr:21` | no line | the lab reads the world's boot log (6.1) | U | by world | none: a log read |
| W2 | the AI of a module unit tells the world | the seven names bound (`sc:1282-1326`); `.npc aiinfo` on Bartleby names the script | `ai_name` '' (`w0510:6827`): the core's default AI | Setup: `.npc aiinfo` with the subject selected, the class recorded against the run's world | M | by world | all seven |
| W3 | the conf `Enable = 0` registers nothing; the names find no script | `ldr:15-17` | the same as the rows world | none (a lab conf switch) | E | | |

### 1.4 Bartleby, "BA" (quest 1640)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| BA1 | the accept of 1640 makes him hostile (168) and he attacks the player | `sc:88-99` | nothing (no `StartScript`, `w0507:2356`) | Accept: `.npc info` "Faction: 168." within 2 s; a blow from him on One in the combat log within 5 s | M | D1 | sc-bartleby |
| BA2 | he answers an unfriendly attacker with no victim | `sc:63-69` | the default AI does the same for a hostile | none | E | | |
| BA3 | a lethal blow or one that leaves him under 15 % does no damage: he never dies | `sc:71-85` | he dies | Fight: no "Bartleby dies." (forbid, `gps_probe` at the end); alive after (`UnitIsDead` nil) | M | D2 | sc-bartleby |
| BA4 | that blow from a player gives 1640's event | `sc:76-80`, `Player.cpp:15969` | nothing | Fight: `.quest status 1640` "[COMPLETE]" | M | D1 | sc-bartleby |
| BA5 | then he evades: home, faction 12 again, quest giver | `sc:82-84`, `Reset` | stays as he was | End: `.npc info` "Faction: 12."; his quest dialog opens | M | D1 | sc-bartleby |
| BA6 | a pet's or another non-player's last blow evades him with no credit; 1640 then stays stuck until abandoned | `sc:76-84` | none | none: One has no pet (defect 5, recorded) | U | | |
| BA7 | nobody can kill him, a Horde player neither | `sc:71-85` | killable | none beyond BA3 | E | D2 | |
| BA8 | turn-in of 1640 at Bartleby; 1665 is offered next | `rel:1885`, `w0507:2356` | the same once BA4 can happen | Turn-in: the reward line; 1665 in his quest list | M | | sc-bartleby |
| BA9 | 1640 is Alliance only, after 1639 | `w0507:2356` | the same | Setup premise | E | | |
| BA10 | his `creature_movement_template` loop never runs (`movement_type` 0) | none | the same | none | E | D15 | |

### 1.5 Dashel Stonefist, "DS" (quest 1447)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| DS1 | the accept: text 1961 to the player | `sc:436` | nothing | Accept: "Now you're gonna get it good" (benilla, unverified) within 3 s of the mark | M | D3 | sc-dashel |
| DS2 | faction 189, quest giver flag off | `sc:437-441` | nothing | Accept: `.npc info` "Faction: 189." and "npcFlags: 0." | M | D3 | sc-dashel |
| DS3 | his PvP flag off | `sc:437` | nothing | none: `.npc info` may not print the unit flags (6.6) | U | D4 | |
| DS4 | two Old Town Thugs at their points, 30 s timed-or-dead, attacking the player, not immune to NPCs | `sc:443-470` | nothing | Accept: wire `seen 4969` twice within 3 s; a thug's blow on One in the combat log | M | D3 | sc-dashel |
| DS5 | thug 1 fails to come: false after the faction and flag changes | `sc:449-452` | none | none: cannot be provoked (defect 6) | U | | |
| DS6 | he attacks the player | `sc:474` | nothing | Accept: his blow on One | M | D3 | sc-dashel |
| DS7 | a lethal blow or one at under 20 % does no damage: text 1712, faction 35, combat stop, home; each living thug too | `sc:218-263` | he dies | Fight: "Okay, okay! Enough fighting" (benilla, unverified); no "Dashel Stonefist dies." | M | D3 | sc-dashel |
| DS8 | thugs alive: at home 1713 (3 s), thug 1716 (3 s), thug 1715 (1.5 s) | `sc:265-310`, `sc:381-391` | nothing | Round B: the three lines in order inside 15 s of 1712 | M | D3 | sc-dashel |
| DS9 | the thugs walk to their points and are unsummoned 3 s later | `sc:311-330`, `sc:365-378` | nothing | Round B: a wire move of each 4969, then `gone 4969` twice within 10 s of 1715 | M | D3 | sc-dashel |
| DS10 | 1447 to the player's group, then his `Reset` (faction 122, quest giver) | `sc:331-340`, `Player.cpp:15994` | nothing | Rounds A and B: `.quest status 1447` "[COMPLETE]"; `.npc info` "Faction: 122." | M | D3 | sc-dashel |
| DS11 | thugs dead: at home 1447 at once, no thug lines | `sc:381-391` | nothing | Round A: two "Old Town Thug dies."; after 1712, `[COMPLETE]` with no 1713 (forbid, `gps_probe`) | M | D3 | sc-dashel |
| DS12 | a thug's death or despawn clears its guid | `sc:408-428` | none | none | E | | |
| DS13 | a reset during the fight (evade, a dead player) fails 1447 for the group and unsummons the thugs | `sc:183-195`, `Player.cpp:16011` | nothing | none: an evade needs One out of reach and god mode keeps him alive | U | D3 | |
| DS14 | his death unsummons the thugs | `sc:393-406` | none | none: he cannot die (DS7) | E | | |
| DS15 | an abandon and a new accept replay the fight | `Reset` `sc:183-216` | nothing | Round A -> Round B: the abandon by the quest log, the accept again | M | | sc-dashel |
| DS16 | 1447 is Alliance only, after 1246; Dashel ends 1246 and gives 1247 | `w0507:2262`, `rel:7794`, `rel:1628` | the same | Setup premise; Turn-in: 1247 offered | M | | sc-dashel |
| DS17 | the thugs (monster mask) and the city guards are mutual foes | `fac` 11 / 17 | the same | none: no guard near (1.2, 6.5) | E | | |

### 1.6 Lady Katrana Prestor, "KP" (quest 4185)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| KP1 | hello: her quest list and page 2693 | `sc:486-496`, `nt` | the core's default page and the quest list | Hello: the gossip text "glares at you" (benilla, unverified) | M | D5 | sc-katrana |
| KP2 | the option shows only with 4185 INCOMPLETE | `sc:490-493` | never | Hello before the accept: no option; after: the option "Pardon the intrusion" | M | D5 | sc-katrana |
| KP3 | option -> page 2694 with "My apologies, Lady Prestor." | `sc:503-507` | none | Pages: text 4992 and the option | M | D5 | sc-katrana |
| KP4 | -> page 2695 with "Begging your pardon ..." | `sc:508-512` | none | Pages | M | D5 | sc-katrana |
| KP5 | -> page 2696 with "Thank you for your time ..." | `sc:513-517` | none | Pages | M | D5 | sc-katrana |
| KP6 | the last option closes the window and gives 4185's event | `sc:518-522` | none | Pages: the window closed; `.quest status 4185` "[COMPLETE]" | M | D5 | sc-katrana |
| KP7 | the select does not read the quest again | `sc:500-524` | none | none: a stale window only (defect 11) | U | | |
| KP8 | 4185 from and to Bolvar; 4186 offered next (the Alliance Onyxia attunement) | `rel:6725`, `rel:559`, `w0507:3088` | the same, once KP6 can happen | Accept at Bolvar; Turn-in; 4186 in his list | M | | sc-katrana |
| KP9 | 4185 is Alliance only, after 4184 | `w0507:3088` | the same | Setup premise | E | | |

### 1.7 The Attack!, "TY" (Tyrion), "SB" (the Spybot), "GL" (Lescovar) (quest 434)

The C++ timeline from the accept (walk 2.5 yd/s, the path lengths of `swp`): the Spybot at point 1 (0 s, 5 s stop), 2 (about 6
s: 3761), 6 (about 18 s: 3781, then 3783 and 3782 at +5 and +10 s), 18 (about 80 s: 3762, then 3784 +5, 3791 +10); Lescovar
starts about 95 s, reaches 13 (about 140 s: 322, "Yes, sir!" twice 3.5 s later), 17 (about 155 s), Marzon comes; 3721, 323, 324,
326, 325 at 5, 5, 5, 4 s; the yell 4613 at about 190 s. Every window below is a clock window from the accept's mark, widened
from the first C++ run (7.2).

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| TY1 | hello, ready (event off, a living Spybot within 166 yd): the quest list and page 2393 | `sc:1161-1180` | the default page and the list | Accept: the gossip text "tree branch" (benilla, unverified); 434 in the list | M | D6 | sc-the-attack |
| TY2 | not ready: page 2394, no quest | `sc:1167-1171` | the list always | Lost: after the accept and the lost Spybot, the text "patient with me" and no quest | M | D6 | sc-the-attack-lost |
| TY3 | the accept: the Spybot says 4593 and starts its escort (200 yd, no quest) | `sc:1189-1199` | nothing (no `StartScript`, `w0507:1410`) | Accept: "By your command!" within 3 s | M | D7 | sc-the-attack, -idle, -lost |
| TY4 | Tyrion stops being a quest giver; the event flag on | `sc:1200-1202` | nothing | Accept: `.npc info` on Tyrion "npcFlags: 1."; `.npc aiinfo` "Event running: [YES]" (C++ only, 7.4) | M | D7 | sc-the-attack |
| TY5 | an accept while the event runs: false, the quest added anyway | `sc:1186-1188`, `Player.cpp:15009-15016` | none | none: the gossip hides the quest then (defect 9) | U | | |
| TY6 | Tyrion's reset: quest giver again, the flag off | `sc:590-595` | none | End: `.npc info` "npcFlags: 3." | M | D7 | sc-the-attack, -idle, -lost |
| TY7 | 434 is Alliance only, after 2746 | `w0507:1410`, `w0516:396-399` | the same | Setup premise | E | | |
| SB1 | point 1: Tyrion turns to it, it takes the priestess's look (6703, scale 1), 5 s stop | `sc:1033-1045` | nothing | Accept: no wire move of 8856 for 4 s after its first; `.npc info` "DisplayID: 6703" (6.7) | M | D7 | sc-the-attack |
| SB2 | point 2: the priestess vanishes; Tyrion says 3761 to the player | `sc:1046-1051` | nothing | Spybot: "Wait here" (benilla, unverified) in 3-15 s; `gone 7779` | M | D7 | sc-the-attack |
| SB3 | point 6: 3781, the guards turn; 5 s; guard 1 says 3783; 5 s; 3782, the guards kneel | `sc:1052-1065`, `sc:1110-1125` | nothing | Spybot: the three lines in order in 12-45 s | M | D7 | sc-the-attack |
| SB4 | point 18: 3762; Lescovar turns; 5 s; Lescovar 3784; 5 s; 3791 | `sc:1066-1075`, `sc:1126-1140` | nothing | Spybot: the three lines in order in 60-130 s | M | D7 | sc-the-attack |
| SB5 | then Lescovar's escort starts (200 yd, no quest), handed the guards, Tyrion and the priestess | `sc:1141-1150` | nothing | Lescovar: a wire move of 1754 within 10 s of 3791 | M | D7 | sc-the-attack |
| SB6 | the path's end (19): it vanishes; back at its spawn 240 s later, Tyrion's state reset | `ScriptedEscortAI.cpp`, `cre` 240 s, `sc:925-937` | nothing | Lescovar: `gone 8856` within 20 s of 3791 | M | D7 | sc-the-attack |
| SB7 | the lost check: the player dead or beyond 200 yd, out of combat, every 5 s -> home and vanish; the quest stays INCOMPLETE (no quest given) | `ScriptedEscortAI.cpp:216-247`, `:311-331`, `sc:1196` | nothing | Lost: the Spybot absent on One's return (no `seen 8856` before the 240 s); `.quest status 434` "[INCOMPLETE]" (defect 2, recorded) | M | D7 | sc-the-attack-lost |
| SB8 | the Spybot's respawn restores Tyrion (quest giver, flag off) | `sc:925-937` | nothing | Lost: `seen 8856`, then `.npc info` on Tyrion "npcFlags: 3." | M | D7 | sc-the-attack-lost |
| SB9 | grouped: lost only when every online member is dead or beyond 200 yd (no quest to check) | `ScriptedEscortAI.cpp:216-247` | none | none: read; Westfall's grouped card measures the same code | E | | |
| SB10 | the guards within 40 yd of it, the first two kept; a dead one respawned; never false | `sc:956-1025` | none | none (defect 10) | E | | |
| SB11 | its reset: display 1159, scale 0.3 | `sc:919-925` | the template (1159, 0.3) | none | E | | |
| GL1 | point 13: the guards turn to him; 322; 3.5 s stop | `sc:727-740` | nothing | Lescovar: "time for my meditation" in 110-190 s | M | D8 | sc-the-attack |
| GL2 | then each living guard with no victim says 3690 and walks to the garden | `sc:776-793` | nothing | Lescovar: "Yes, sir!" twice within 6 s of 322; wire moves of both 1756 | M | D8 | sc-the-attack |
| GL3 | point 17: 1.5 s, then Marzon summoned stealthed by the library, walking to Lescovar; 60 s timed-or-dead | `sc:741-745`, `sc:795-810` | nothing | Meeting: `seen 1755` after the emote 3721 and before 323 (6.8) | M | D8 | sc-the-attack, -idle |
| GL4 | 3721 (emote), Marzon unstealthed, 323, Marzon 324, 326, Marzon 325 | `sc:811-845` | nothing | Meeting: the six lines in order, 3-6 s apart | M | D8 | sc-the-attack, -idle |
| GL5 | the event credit to the escort player's group; Tyrion yells 4613; both PvP off and faction 14 | `sc:846-855` | nothing | Meeting: the yell "KILL THEM!"; `.npc info` on Lescovar "Faction: 14." | M | D8 | sc-the-attack, -idle |
| GL6 | the aggro: Marzon yells 3936, Lescovar 3934, Marzon attacks | `sc:692-701` | nothing | Kill: both yells within 3 s of One's first blow | M | D8 | sc-the-attack |
| GL7 | the kill of Lescovar is 434's objective; with the event, 434 COMPLETE | `w0507:1410`, `Player.cpp:14729` | Lescovar is friendly, never killed | Kill: "Lord Gregor Lescovar dies."; `.quest status 434` "[COMPLETE]" | M | D6 | sc-the-attack |
| GL8 | both dead: the guards' real despawn and respawn, the priestess back, Tyrion quest giver and reset | `sc:655-690`, `sc:639-653` | nothing | Kill: "Marzon the Silent Blade dies."; `gone 1756` and `seen 1756` twice; `seen 7779`; TY6 | M | D8 | sc-the-attack |
| GL9 | turn-in of 434 at Elling Trias; 394 offered next | `rel:227`, `w0507:1410` | the same once GL7 can happen | Turn-in: the reward line; 394 in his list | M | | sc-the-attack |
| GL10 | not attacked: Marzon walks off, Lescovar walks on; point 20: faction 12, Marzon stealthed and despawned; 21: the involved respawned, Tyrion reset | `sc:856-866`, `sc:746-766` | nothing | Idle: no 3934; Marzon `gone 1755`; `.npc info` on Lescovar "Faction: 12."; `gone`/`seen 1756` twice; TY6 | M | D8 | sc-the-attack-idle |
| GL11 | ... and 434 keeps the event without the kill: never completable (defect 1) | `sc:746-748` | none | Idle: `.quest status 434` "[INCOMPLETE]" after point 21 (recorded) | M | | sc-the-attack-idle |
| GL12 | the path's end (22): he vanishes, back after 120 s | `ScriptedEscortAI.cpp`, `cre` 120 s | nothing | Idle: `gone 1754` | M | D8 | sc-the-attack-idle |
| GL13 | phase 12 and 13 run on every update; a dead escort player respawns the guards every update (defect 3) | `sc:867-890` | none | none: god mode keeps One alive (recorded) | U | | |
| GL14 | his death skips the base escort's `JustDied`: the player's escort mark stays | `sc:655-672`, `ScriptedEscortAI.cpp:168-180` | none | none: no read of the mark (defect 4) | U | | |
| GL15 | his own lost check (200 yd, no quest) | `sc:1141-1150`, `ScriptedEscortAI.cpp:311-331` | none | none beyond SB7 (the same code) | E | | |
| GL16 | Marzon's despawn (timed out of combat, or by `ForcedDespawn`) resets the involved and Tyrion | `sc:703-717`, `TemporarySummon.cpp` | none | none beyond GL10 | E | | |
| GL17 | a dead Marzon on 14 goes back to 84 | `sc:893-895` | none | none | E | | |
| GL18 | the Royal Guards (11) are hostile to 14 and could join | `fac` | the same | none: they are sent away first (6.5) | E | | |

### 1.8 Master Wood, "MW"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| MW1 | /rude 1 -> 1403 | `sc:1236-1240` | nothing | Rude: "go medieval on you" (benilla, unverified) within 2 s of r1 | M | D9 | sc-master-wood |
| MW2 | /rude 2 -> 1404 | `sc:1241-1243` | nothing | Rude: "beat some manners" within 2 s of r2 | M | D9 | sc-master-wood |
| MW3 | /rude 3 -> 1402 | `sc:1244-1246` | nothing | Rude: "You're pushing it" within 2 s of r3 | M | D9 | sc-master-wood |
| MW4 | /rude 4 -> nothing | `sc:1236-1252` | nothing | Rude: forbid any say of his from r4 to r5 (`gps_probe` before r5) | M | | sc-master-wood |
| MW5 | /rude 5 -> he charges the player; the count to 0 | `sc:1247-1250`, `MotionMaster.cpp:878-884` | nothing | Rude: a wire move of 8383 within 2 s of r5; `.gps` distance to him under 3 yd 3 s later | M | D10 | sc-master-wood |
| MW6 | the charge with auto-attack: does he swing at the player? | `MotionMaster.cpp:878` | none | none (6.9) | U | | |
| MW7 | /wave, /bow, /salute, /flex -> wave, flex, salute, laugh animations | `sc:1255-1266` | nothing | Emotes: a wire emote of 8383 per act if the wire carries `SMSG_EMOTE` (7.3); else the shot | U | D9 | sc-master-wood (shot) |
| MW8 | only an Alliance player, out of combat, in sight | `sc:1229` | none | none | E | | |
| MW9 | the count is his, shared by every player, cleared only by `Reset` | `sc:1222-1227` | none | none (defect 8) | U | | |

### 1.9 The docs, "DOC"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| DOC1 | the header names 11223 and spell 42711, neither in the file | `sc:17-28` | none | none (defect 12) | E | | |
| DOC2 | the README says the core gives the units their `ai_name`; every one is '' | `readme:15`, `w0510` | the core's default AI | none (defect 13) | E | | |

### 1.10 Parity differences (D)

| D | Where | C++ (module loaded) | Rows (module off) today | Class |
|---|---|---|---|---|
| D1 | Bartleby's fight (BA1, BA4, BA5) | hostile, fights, evades with 1640 done | friendly; **1640 can never be completed**; 1665 never offered | rows wrong (R1) |
| D2 | Bartleby's life (BA3, BA7) | never dies | dies to any Horde player or a GM | rows wrong (R1) |
| D3 | Dashel's fight and scene (DS1-DS13) | the fight, the thugs, the scene, 1447 done | friendly, no thugs; **1447 never completed**: 1247 and the Missing Diplomat chain beyond (Wetlands' wl-diplomat starts at 1248, after it) closed | rows wrong (R1) |
| D4 | Dashel's PvP flag (DS3) | off during the fight | the template's (on): a player who strikes him would be flagged, once R1 makes him attackable | open: R1 copies it by a flag script command (6.6) |
| D5 | Lady Prestor's gossip (KP1-KP6) | the option and three pages, 4185's event | the default page; **4185 never completed**: 4186 and the Alliance Onyxia attunement chain closed | rows wrong (R1) |
| D6 | Tyrion's gossip (TY1, TY2) and 434's kill (GL7) | gated pages; Lescovar hostile at the end | the quest list always; Lescovar friendly: **434 never completed**, 394 closed | rows wrong (R1) |
| D7 | the Spybot's escort (TY3, TY4, SB1-SB8) | the whole walk and scene | the accept is silent; nothing moves | rows wrong (R1) |
| D8 | Lescovar's escort and meeting (GL1-GL12) | the walk, the guards, Marzon, the yell | nothing | rows wrong (R1) |
| D9 | Master Wood's answers (MW1-MW4, MW7) | three lines, the animations | nothing | rows wrong (R1) |
| D10 | Master Wood's charge (MW5) | `MoveCharge` with auto-attack | no script command charges: R1's nearest is a run to the player | open: R1's form (8.2) |
| D11 | the escort lost checks (SB7, GL15) | the escort base, every 5 s, 200 yd | R1 must build them from an EventAI timer and a distance condition | open: R1's form |
| D12 | the event's timing (SB, GL) | 100 ms timers | R1's generic scripts in whole seconds and the EventAI tick (1.25-1.35 s) | rows wrong if a window falls; R1 keeps every delay of `sc` |
| D13 | Tyrion's event flag (TY4) | an AI field, printed by `.npc aiinfo` | R1 reads the quest giver flag instead | rows wrong (cosmetic): the C++-only `.npc aiinfo` line; the cards read the flag |
| D14 | the 434 kill window (GL10, GL11) | defect 1 | R1 copies it | module wrong (defect 1) |
| D15 | Bartleby's waypoint loop (BA10) | unused | unused | equal on both |
| D16 | the city guards and the thugs (DS17) | mutual foes | the same | equal on both |
| D17 | the Royal Guards' own EventAI (1756) | runs | runs | equal on both |
| D18 | the escort lost check gives no quest fail (SB7) | defect 2 | R1 copies it | module wrong (defect 2) |

Not a D: the areatriggers 284 / 382 on Dashel's spot have no row in any areatrigger table and no C++ in the module; they do
nothing on either world.

### 1.11 Under the loaded module (what the rows do on a C++ world)

R1's rows meet the C++ in three places:
- **The quest start scripts run beside the C++ accept hook** (`Player.cpp:15009-15020`: the hook's return is ignored and the
  quest's `StartScript` runs after it). Without a gate, a C++ world would get the C++ fight and R1's second one: two factions
  set, four thugs, a Spybot started twice ("EscortAI attempt to Start while already escorting"). R1 gates every quest start
  script command by `CONDITION_SCRIPT_LOADED` 62 reversed (`Conditions.h:279`, flag 0x1 at `:522`) on the quest giver: the rows act
  only where no C++ answers his name.
- **EventAI and gossip rows never run under the module**: the C++ AI is chosen before `ai_name` (`CreatureAISelector.cpp`), and
  the C++ gossip hello returns true before the menu rows are read. R1's `ai_name` 'EventAI' and `gossip_menu_id` are inert there.
- **Waypoint paths** (R1's `creature_movement_special` copies of `swp`) are started only by R1's scripts: inert under the module.

So a C++ world with R1 applied plays the C++; the cards' W2 still tells the worlds apart.

## 2. Existing cards (read)

Grep of `<wow>/source/tortoise-restoration-tool/Claude outputs/karty/test/*.toml` for Bartleby, Dashel, Stonefist, Katrana,
Prestor, Lescovar, Tyrion, Spybot, Master Wood, Marzon, "The Attack", Old Town Thug, the entries 6090, 4961, 4969, 1749, 1754,
1755, 1756, 7766, 7779, 8856, 8383, the quests 434, 1447, 1640, 4185 and the spawn guids: **no card plays this module.** The
hits are noise: `b294p5` / `b294pc5` (Temple of Ahn'Qiraj, Sartura's "Royal Guards"), `b308*` (an Ironforge banker whose spawn
guid is 1754), `b216` / `b308` (a walk to -4961 in Ironforge), `b294c1*` (a Temple coordinate). The many "Stormwind" hits are
the city as a place (start spots, the Stormwind Vaults instance), not this module. Keep them all: not this module's.

`test-cases/**` on tc/cards-new-way: no card names these units. Overlaps to note, not to touch: `test-cases/Wetlands/`
(wl-diplomat, wl-diplomat-escape) plays the Missing Diplomat chain from 1248 on, after this module's 1447; its Setup takes 1248
rewarded, so it does not depend on D3. The Stormwind Vaults cards (`sv-*`) are the instance, not the city.

## 3. Gap classes (every E and U line)

- **Cannot be provoked by a player**: DS5 (a summon that fails), TY5 (the gossip hides the quest), KP7 (a stale gossip window).
- **Needs a death or a pet the lab does not have**: BA6 (a pet's blow), DS13 (an evade by a dead or far player; god mode), GL13
  (a dead escort player).
- **Not on any log**: DS3 (the PvP flag, unless `.npc info` prints it, 6.6), GL14 (the escort mark), MW7 (the animations,
  unless the wire carries emotes, 7.3), MW6 (an open check first).
- **Needs two players**: MW9 (the shared count).
- **Read, the same code measured elsewhere or on both worlds**: W3, BA2, BA7, BA9, BA10, DS12, DS14, DS17, KP9, TY7, SB9, SB10,
  SB11, GL15-GL18, MW8, DOC1, DOC2.
- **A log read for the lab**: W1.

## 4. Party

- **One alone** (`party = ["One"]`, `group = false`, no `companion`): the level 60 Human Paladin, Alliance (4.1).
- `.god on` in each Setup (god mode is on in every card).
- GM only for the setup and the reads: `.gm on/off`, `.god on`, `.go creature`, `.npc aiinfo`, `.npc info`, `.quest status`,
  `.gps`, and the named FALLBACKs (`.damage` on a selected thug, `.aoedamage`, the `.go creature` to Elling Trias). The accepts,
  the gossip, the fights, the abandon, the emotes, the walk away and back and the turn-ins are a player's, GM off.

### 4.1 Character and faction

| Unit | Role | Faction (`fac`) | For One (Alliance) | For a Horde lead |
|---|---|---|---|---|
| Bartleby 6090 | giver, foe, ender | 12 -> 168 | friendly; hostile only after his accept | hostile city; no quest |
| Dashel 4961, thugs 4969 | giver, foes, ender | 122 -> 189; 17 | friendly; then foes | hostile city; no quest |
| Lady Prestor 1749, Bolvar 1748 | the gossip, giver and ender | 12 | friendly | hostile throne room |
| Tyrion 7766, Spybot 8856 | giver, escort | 64 | friendly | no quest, hostile |
| Lescovar 1754, Marzon 1755 | the foes at the end | 12 / 84 -> 14 | friendly, then hostile | hostile throughout |
| Elling Trias 482 | ender | | friendly | |
| Master Wood 8383 | the emotes | 12 | answers | ignores (`sc:1229`) |

Lead faction: **One** (Alliance) for every card. Stormwind City is the Alliance capital; every quest is `RequiredRaces` 589;
Master Wood answers only `ALLIANCE`; a Horde lead would be attacked by the city guards and could take no quest, so the red would
be the seat's. Pali would do the same as One; One is the default Alliance lead.

## 5. Card plan (7 cards)

| Card | Folder | Lead | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|---|
| sc-bartleby | `Beat-Bartleby` | One | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Fight; End; Turn-in | W2, BA1, BA3, BA4, BA5, BA8 | about 1.5 min |
| sc-dashel | `The-Missing-Diplomat` | One | i1 / i2 / w2 | i3 / w1 | Setup; Accept A; Thugs A; Dashel A; Abandon; Accept B; Dashel B; Scene B; Turn-in | W2, DS1, DS2, DS4, DS6-DS11, DS15, DS16 | about 4 min |
| sc-katrana | `The-True-Masters` | One | i1 / i2 / w2 | i3 / w1 | Setup; Before; Accept; Pages; Turn-in | W2, KP1-KP6, KP8 | about 2 min |
| sc-the-attack | `The-Attack` | One | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Spybot; Lescovar; Meeting; Kill; After; Turn-in | W2, TY1, TY3, TY4, TY6, SB1-SB6, GL1-GL9 | about 6 min |
| sc-the-attack-idle | `The-Attack` | One | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Wait; Meeting; Idle; End | W2, TY3, TY6, GL3-GL5, GL10-GL12 | about 5 min |
| sc-the-attack-lost | `The-Attack` | One | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Away; Back; Respawn | W2, TY2, TY3, TY6, SB7, SB8 | about 7 min |
| sc-master-wood | `Master-Wood` | One | i1 / i2 / w2 | i3 / w1 | Setup; Rude; Emotes | W2, MW1-MW5, MW7 (shot) | about 1.5 min |

One card per subject for both modes: no `-cpp` twin. How each card tells the modes apart: W2 in Setup (`.npc aiinfo` with the
subject selected, the class recorded against the run's world). The checks the rows do not meet today carry a per-world
`expect_fail` on i3 / w1 naming R1 (lifted when R1 is applied and its run is green). No check reads a module defect of 8.2 as a
fail: GL11 (defect 1) and SB7's INCOMPLETE (defect 2) are recorded as the C++ does them, and R1 copies them.

Expected `expect_fail`s (i3 and w1 each, all "R1: no rows for <name>"):

| Card | Steps expect-failed on rows today | Then |
|---|---|---|
| sc-bartleby | Accept (BA1), Fight (BA3, BA4) | End, Turn-in "nelze posoudit" by premise (1640 not complete) |
| sc-dashel | Accept A (DS1, DS2, DS4, DS6) | the rest "nelze posoudit" by premise (no thug seen; 1447 not complete) |
| sc-katrana | Accept's after-read (KP2's option), Pages (KP3-KP6) | Turn-in "nelze posoudit" by premise; Before (no option) is green on both |
| sc-the-attack | Accept (TY1's page, TY3, TY4) | the rest "nelze posoudit" by premise (no 4593) |
| sc-the-attack-idle | Accept (TY3) | the rest by premise |
| sc-the-attack-lost | Accept (TY3) | the rest by premise |
| sc-master-wood | Rude (MW1-MW3, MW5) | MW4's forbid is green on both (silence) |

**Split across worlds:** yes. Each card is one file run on a C++ world and on a rows world; map 0 is per world, so worlds share
nothing. **Within one world:** the three Attack cards share Tyrion, the Spybot and Lescovar: run sc-the-attack-lost first (it
ends with the Spybot back, 240 s), then sc-the-attack-idle (it ends with Lescovar gone 120 s: wait for his `seen` at the end),
then sc-the-attack. sc-bartleby, sc-dashel, sc-katrana and sc-master-wood share nothing and run in parallel with each other and
with the Attack chain. **No cut into sub-cards:** an escort cannot start at a later point; the lost check and the idle branch are
cut out into their own cards.

### 5.1 Card spec

Build them with a generator `test-cases/Stormwind-City/sc_cards.py` that copies the helpers of `test-cases/Westfall/wf_cards.py`
and `test-cases/Loch-Modan/lm_cards.py` as they stand (the `.npc aiinfo` read waited for, `trtwatch` for the monster-say record,
the quest accept `trtaccept`, the quest log read, the gossip read, the marks, the clock `until`s, the combat-log death reads) and
the `gps_probe` of `test-cases/Blackrock-Spire/bs_cards.py` (`TargetUnit('player')` first, then `.gps`, then a plain wait).

Each card's `[card]`:
- `dungeon = "Stormwind City"`, `family = "sc"`, `suites = ["Stormwind City"]`, `covers = ["modules/mod-zone-stormwind-city/"]`;
- `depends` = `core:modules/mod-zone-stormwind-city/`, the rows update `rows:<stamp of sc-rows>` (once R1 has its dated update),
  and `trt:crates/trt/`;
- `[setup]`: the quests rewarded and absent of each card (below);
- a header comment naming the C++ run (i1 / i2 / w2), the rows run (i3 / w1), the world proof (W2), the `expect_fail`s (R1 on
  i3 / w1) and the lead faction line (`Lead faction: One (Alliance): Stormwind City, every quest Alliance only`);
- `trash = "none"` with the reason: nothing hostile stands near the spots (1.2); every hostile the cards meet is a subject.

Quotes cite the row ids. English text. No task ids in code comments.

Rules every card keeps:
- **Setup = the shortest legal way to the subject**: `.gm on`, `.god on`, one `.go creature <guid>`, wait 8 s; `TargetByName`
  (a frame late, then re-read); premises: alive, within 15 yd and |dz| < 3, not in combat; `.npc info` (npcFlags, Faction); `.npc
  aiinfo` (W2); `ClearTarget()`; `.gm off`, then **2 s before any `seen` / `gone` check** (a GM is sent objects a player is not,
  `GameObject.cpp:1278-1284`, and they leave the client only at the next visibility pass).
- **Server-side quest premises by `.quest status <id>`** with One selected (`TargetUnit('player')`): "Quest ID: N - [COMPLETE]",
  "[INCOMPLETE]" or "[FAILED]" (`Commands.cpp:4276`); never `.quest complete` as a premise. 1447, 1640 and 4185 have no
  objective, so their status reads `[COMPLETE] - Rewarded: No` only once the event is done (the quests carry `SpecialFlags` 2,
  so the event is the objective: `CanCompleteQuest` needs it). The quest log read is the player's view beside it.
- **benilla is the client**: the gossip, objective and speaker texts it shows are assumptions until a first run records them;
  every quote says "benilla, unverified" until then.
- **A chat forbid needs a chat line in its window**: every step with a chat forbid ends with `gps_probe` before its last mark;
  windows close on the end mark.
- **No `wait_for` on a line one mode may never produce**: no line of the module comes on a rows world today, so every step uses
  clock windows from the act's mark (FALLBACK widths, widened from the first C++ run), and later steps fall to "nelze posoudit"
  by their premise.
- **A kill is counted by "X dies." only** (a player's kill also prints "You have slain X!"); a unit sent home or respawned alive
  is read as a place (a wire move near its spawn, or a `.gps` distance), never by `gone` / `seen`; a real despawn
  (`ForcedDespawn`, `DespawnOrUnsummon`, the escort's `DisappearAndDie`) sends `gone`.
- **A fight step holds melee** (`{ melee = true }` before a long wait); while a foe is still running in, defend without a
  swing; swing only in reach (never from `CheckInteractDistance` 3, 9.9 yd: "swing refused: range"); start `AttackTarget()`
  again until a combat-log blow names the target.
- **Keep the escorts' paths clear**: One never fights while the Spybot or Lescovar walks; he stands by Tyrion until the yell.
- **A level 60 pulls a hostile from about 23 yd**: the only hostiles are the subjects, made hostile on the spot.
- **Every window hangs on a mark set by the act and ends inside its step.**
- Do not run between 02:00 and 03:00 (event 152's map-0 console errors).

Per card (played by One, 4.1):

- **sc-bartleby** (Bartleby 2555334). Lead faction: One (Alliance): 1640 is Alliance only, Bartleby a Stormwind citizen.
  `[setup]` `quests_rewarded = [1639]`, `quests_absent = [1640, 1665]`.
  - Setup: as the rules (`.go creature 2555334`). `forbid_err` from Setup.
  - Accept (mark `acc`): his quest dialog, accept 1640 (`trtaccept`). Checks: `.npc info` "Faction: 168." within 3 s (BA1); a
    blow of his on One in the combat log within 6 s (BA1). Expect_fail i3 / w1 (R1).
  - Fight (mark `f`): `TargetByName('Bartleby')`, `AttackTarget()` again until a blow names him (at most 10 s). Checks: no
    "Bartleby dies." from `f` to the end mark (BA3, `gps_probe` before it); `.quest status 1640` "[COMPLETE]" within 8 s (BA4).
    Expect_fail i3 / w1. On a rows world today he dies: that is D2, the forbid fails as expected.
  - End: `UnitIsDead('target')` nil; `.npc info` "Faction: 12." within 10 s of `f` (BA5, the evade).
  - Turn-in: his quest dialog, 1640 turned in; "Quest completed" / the reward; 1665 in his list (BA8).

- **sc-dashel** (Dashel 79741, the thugs 4969). Lead faction: One (Alliance): 1447 is Alliance only, Dashel an Ironforge
  citizen. `[setup]` `quests_rewarded = [1246]`, `quests_absent = [1447, 1247]`.
  - Setup: as the rules (`.go creature 79741`). A forbid wire `seen 4969` over the Setup (`gps_probe` before its end).
  - Accept A (mark `a1`): accept 1447. Checks: "Now you're gonna get it good" within 3 s (DS1); wire `seen 4969` twice within 3
    s (DS4); `.npc info` "Faction: 189." and "npcFlags: 0." (DS2); blows from Dashel and a thug on One within 6 s (DS4, DS6).
  - Thugs A (mark `t1`): `TargetByName('Old Town Thug')`, attack until it dies, then the second (defend without a swing while
    one runs in). Checks: two "Old Town Thug dies." by 40 s (DS11). FALLBACK (marked, counted in the record): `.damage 2000`
    with a thug selected, never `.aoedamage` here (it may hit Dashel first and take the other branch).
  - Dashel A (mark `d1`): attack Dashel until a blow names him. Checks: "Okay, okay! Enough fighting" within 20 s (DS7); no
    "Dashel Stonefist dies." (forbid to the end mark, `gps_probe`); no 1713 from 1712 to +6 s (forbid, `gps_probe`, DS11);
    `.quest status 1447` "[COMPLETE]" within 15 s of 1712 (DS10, DS11); `.npc info` "Faction: 122." (DS10).
  - Abandon (mark `ab`): the quest log abandons 1447 (`SelectQuestLogEntry`, `SetAbandonQuest`, `AbandonQuest`); `.quest
    status 1447` no longer "[COMPLETE]" (DS15).
  - Accept B (mark `a2`): his dialog again, accept 1447 (DS15). The same checks as Accept A (DS1, DS4).
  - Dashel B (mark `d2`): attack Dashel only, the thugs left alive (One is god; defend from them without a swing). Checks:
    "Okay, okay! Enough fighting" within 25 s (DS7); the thugs stop swinging (no thug blow from 1712 + 2 s to the end mark).
    FALLBACK if no 1712 by 25 s: `.damage 800` with Dashel selected (marked, counted).
  - Scene B (mark from 1712): "It's okay, boys", "All right, boss", "Yeah, okay, boss" in order within 15 s (DS8); a wire move of
    each 4969 and then `gone 4969` twice within 12 s of 1715 (DS9); `.quest status 1447` "[COMPLETE]" within 4 s of the second
    `gone` (DS10).
  - Turn-in: his quest dialog, 1447 turned in; 1247 in his list (DS16).

- **sc-katrana** (Lady Prestor 10497, Bolvar 10495). Lead faction: One (Alliance): 4185 is Alliance only, both NPCs are the
  throne room's. `[setup]` `quests_rewarded = [4184]`, `quests_absent = [4185, 4186]`.
  - Setup: as the rules (`.go creature 10497`; Bolvar stands 2.6 yd from her).
  - Before (mark `b`): her gossip opens: the text "glares at you" (KP1, benilla, unverified); `GetGossipOptions()` has no
    "Pardon the intrusion" (KP2's negative; green on both worlds); close.
  - Accept (mark `a`): Bolvar's quest dialog, accept 4185 (KP8); her gossip again: the option "Pardon the intrusion" (KP2).
  - Pages (mark `p`): choose it: page 4992 "standing right next to you" with "My apologies, Lady Prestor." (KP3); choose:
    4994 "lower our global defenses" with "Begging your pardon" (KP4); choose: 4996 "A new career" with "Thank you for your time"
    (KP5); choose: the window closes (`GossipFrame` hidden) and `.quest status 4185` "[COMPLETE]" within 3 s (KP6).
  - Turn-in: Bolvar's dialog, 4185 turned in; 4186 in his list (KP8).

- **sc-the-attack** (Tyrion 43667, Spybot 45707, Lescovar 10502, Marzon, Royal Guards 10523 / 10524, Elling Trias 79668).
  Lead faction: One (Alliance): 434 is Alliance only, Tyrion and Lescovar are Stormwind's. `[setup]` `quests_rewarded = [2745,
  2746]`, `quests_absent = [434, 394]`.
  - Setup: as the rules (`.go creature 43667`); premises: the Spybot alive within 3 yd of Tyrion; Tyrion "npcFlags: 3." (no
    event running). Lescovar stands 93 yd away in the garden, out of `TargetByName` reach: his premise is the previous card's end
    (his `seen` back, or 120 s since his `gone`), not a read here. W2 is read on Tyrion; `.npc aiinfo` "Event running: [NO]" is
    recorded (C++ only, 7.4).
  - Accept (mark `acc`): Tyrion's gossip: the text "tree branch" and 434 in the list (TY1); accept 434. Checks: "By your
    command!" within 3 s (TY3); `.npc info` on Tyrion "npcFlags: 1." (TY4); a wire move of 8856, then none for 4 s (SB1).
  - Spybot (from `acc`, One stays within 5 yd of Tyrion): "Wait here" in 3-15 s (SB2), `gone 7779` in 3-20 s (SB2); "Good day to
    you both", "Of course. He awaits you", "The Light be with you both" in order in 12-45 s (SB3); "your guest has arrived",
    "I will leave you to the library", "use the time wisely" in order in 60-130 s (SB4); a wire move of 1754 within 10 s of the
    last (SB5); `gone 8856` within 20 s of it (SB6).
  - Lescovar (from `acc`): "time for my meditation" in 110-190 s (GL1); "Yes, sir!" twice within 6 s of it and wire moves of
    both 1756 (GL2).
  - Meeting (from 322): the emote "waits for the guards to be out of sight" in 10-35 s; `seen 1755` after it; "What news from
    Westfall", "VanCleef sends word", "meddler Shaw", "I will return then" in order 3-6 s apart (GL3, GL4); the yell "KILL THEM!"
    within 6 s of the last (GL5); `.npc info` with Lescovar selected "Faction: 14." (GL5). A forbid `gps_probe` is not needed:
    every window has a line.
  - Kill (mark `k` at the yell, at once: the window is about 13 s, defect 1): walk to Lescovar (about 1 yd from point 17,
    15 yd from Tyrion), `TargetByName('Lord Gregor Lescovar')`, `AttackTarget()` again until a blow names him. Checks: the yells
    "How dare you!" and "The Defias shall succeed!" within 3 s of the first blow (GL6); "Lord Gregor Lescovar dies." within 30 s
    (GL7); then Marzon: "Marzon the Silent Blade dies." within 30 s more (GL8). FALLBACK (marked, counted): `.aoedamage 2000 8`
    (only the hostile 14s are valid targets; Tyrion, the guards and the priestess are friendly).
  - After (from Marzon's death): `.quest status 434` "[COMPLETE]" (GL7); `gone 1756` and `seen 1756` twice within 5 s (GL8, a
    real despawn); `seen 7779` within 5 s (GL8, if within sight: the garden is 64 yd away, 6.10); `.npc info` on Tyrion "npcFlags:
    3." (TY6).
  - Turn-in: FALLBACK `.go creature 79668` (marked: the walk to the Trade District is not the subject); Elling Trias's dialog, 434
    turned in; 394 in his list (GL9).

- **sc-the-attack-idle** (the same units). Lead faction: One (Alliance), as sc-the-attack. `[setup]` the same.
  - Setup, Accept: as sc-the-attack (TY3 read; the rest of Accept not repeated).
  - Wait (from `acc`): One stands by Tyrion; one say of the Spybot and Lescovar's 322 by 190 s as the premise of the next step
    (no checks beyond SB5's premise: sc-the-attack measures them).
  - Meeting: as sc-the-attack (GL3-GL5).
  - Idle (from the yell, One does nothing, `{ melee = false }`): no "How dare you!" from the yell to the end mark (forbid,
    `gps_probe`, GL10); `gone 1755` in 5-25 s (GL10, point 20's `ForcedDespawn`); `.npc info` with Lescovar selected "Faction:
    12." after it (GL10); `gone 1756` and `seen 1756` twice in 5-30 s (GL10, point 21); `gone 1754` in 5-40 s (GL12).
  - End: `.quest status 434` "[INCOMPLETE]" (GL11: the module's defect 1, recorded, not expect-failed); `.npc info` on Tyrion
    "npcFlags: 3." (TY6); One abandons 434 by the quest log (the next card needs it absent). Lescovar comes back at his spawn
    120 s after his `gone`, out of sight from Tyrion: the next Attack card starts no sooner than that (its Setup premise).

- **sc-the-attack-lost** (Tyrion, Spybot). Lead faction: One (Alliance), as sc-the-attack. `[setup]` the same.
  - Setup, Accept: as sc-the-attack (TY3).
  - Away (mark `aw`, within 3 s of 4593): trt walk legs out of the keep to a spot more than 220 yd from the Spybot's path (the
    legs fixed from the first run, 7.2; FALLBACK `.go xyz` to such a spot, marked); a `.gps` read of the spot.
  - Back (mark `bk`, 15 s after the spot is reached: three lost checks): walk (or the marked `.go creature 43667`) back to
    Tyrion. Checks: no Spybot within 30 yd (`TargetByName("Tyrion's Spybot")` fails or reads more than 30 yd, SB7); Tyrion's
    gossip: the text "patient with me" and no quest (TY2); `.quest status 434` "[INCOMPLETE]" (SB7, recorded: defect 2).
  - Respawn (from `bk`, up to 260 s): `seen 8856` near Tyrion (SB8); `.npc info` on Tyrion "npcFlags: 3." within 3 s of it (SB8,
    TY6); One abandons 434.

- **sc-master-wood** (Master Wood 2556006). Lead faction: One (Alliance): he answers only the Alliance. `[setup]` none.
  - Setup: as the rules (`.go creature 2556006`), then One stands 8 yd from him in sight (`.gps` distance read).
  - Rude (marks `r1`-`r5`, 4 s apart, `TargetByName('Master Wood')` then `DoEmote('RUDE')`): "go medieval on you" within 2 s of
    r1 (MW1); "beat some manners" within 2 s of r2 (MW2); "You're pushing it" within 2 s of r3 (MW3); no say of his from r4 to r5
    (forbid, `gps_probe` before r5, MW4); a wire move of 8383 within 2 s of r5 and a `.gps` distance under 3 yd 3 s later (MW5).
    The swing after the charge is read and recorded (MW6, 6.9).
  - Emotes (marks `e1`-`e4`, 4 s apart, after a 10 s walk back to 8 yd if he came close): `DoEmote('WAVE')`, `'BOW'`,
    `'SALUTE'`, `'FLEX'`; a shot after each (MW7); wire emote reads if 7.3 says the wire carries them.

## 6. Open checks (the lab, read-only)

1. **W1**: the world's boot log has `ldr:21` "Stormwind City's scripts registered from the module" on i1 / i2 / w2 and neither
   line on i3 / w1 (the module unloaded) or `ldr:17` (disabled).
2. The module units' AI on each world: `SELECT entry, ai_name, script_name, gossip_menu_id FROM creature_template WHERE entry IN
   (1749, 1754, 1755, 4961, 4969, 6090, 7766, 8383, 8856);` (expected '' / the seven names / 0 until R1).
3. Nothing in the rows today: `SELECT * FROM quest_start_scripts WHERE id IN (434, 1447, 1640, 4185);` and the same for
   `quest_end_scripts`, `creature_ai_events WHERE creature_id IN (...)`, `gossip_menu WHERE entry BETWEEN 5501101 AND 5501199`
   (all empty before R1).
4. Bartleby on 168 against the city guards: does anything of faction 11 / 12 come within his sight on the live world (a
   Patroller 1976 path from a dated update)? `SELECT c.guid, c.id, cm.point, cm.position_x, cm.position_y FROM creature c JOIN
   creature_movement cm ON cm.id = c.guid WHERE c.id IN (68, 1976) AND cm.position_x BETWEEN -8650 AND -8570 AND cm.position_y
   BETWEEN 345 AND 425;` and the same box around Dashel (-8720..-8640, 395..475) and Master Wood (-8745..-8665, 275..355).
5. The Royal Guards by Tyrion are 10523 and 10524 and nothing else of 1756 stands within 40 yd of point 1 or within 25 yd of
   points 17-20 of 1754 (the faction 14 flip): `SELECT guid, position_x, position_y FROM creature WHERE id = 1756 AND map = 0;`.
6. Dashel's unit flags on the live world (`SELECT unit_flags FROM creature_template WHERE entry = 4961;` expected 4608, the PvP
   bit 0x1000 set), and whether `.npc info` prints the unit flags (a lab read on a C++ world after the accept): decides DS3.
7. `.npc info` prints "DisplayID" (SB1's read of 6703): one lab read of Tyrion's Spybot 5 s after an accept.
8. Marzon's stealth (8874): is a stealthed summon sent to the client at all (does `seen 1755` come at the summon or at 323)? A
   wire read in the first C++ run; GL3's window is set by it.
9. Master Wood's charge with `triggerAutoAttack`: does he swing at One after it (`Unit::Attack` on a friendly)? A combat-log read
   in the first C++ run (MW6).
10. The visibility range in Stormwind (the priestess at 64 yd and the garden guards at about 60 yd from Tyrion): are `gone 7779`
    and the guards' `seen` on One's wire? If not, SB2's and GL8's reads move to a `.npc info` with the unit targeted by name.

## 7. Notes for the first runs, lab questions

1. Run the Attack cards in the order lost, idle, full on one world; the others in parallel.
2. Every clock window of sc-the-attack and -idle is set from section 1.7's estimate; the first C++ run records the real times
   and the generator widens each window to the measured time plus 50 %, the walk legs of -lost likewise.
3. Does the wire carry `SMSG_EMOTE` (MW7)? If yes, the emotes become M by a wire read; if not, they stay U with the shot.
4. `.npc aiinfo` on Tyrion prints the event flag only on a C++ world (D13); the cards record it and read the quest giver flag.
5. One stands still by Tyrion during the escorts: an escort whose clock runs only out of combat stalls while anything fights it,
   and the Spybot's and Lescovar's lost checks need One within 200 yd.
6. The kill window of sc-the-attack is about 13 s from the yell (defect 1): One walks to Lescovar during the meeting (no swing),
   and swings at the yell.

## 8. Coverage check (Opus, 2026-11-16)

### 8.1 Every row to its card

| Card | Rows |
|---|---|
| sc-bartleby | W2, BA1, BA3, BA4, BA5, BA8 |
| sc-dashel | W2, DS1, DS2, DS4, DS6, DS7, DS8, DS9, DS10, DS11, DS15, DS16 |
| sc-katrana | W2, KP1, KP2, KP3, KP4, KP5, KP6, KP8 |
| sc-the-attack | W2, TY1, TY3, TY4, TY6, SB1, SB2, SB3, SB4, SB5, SB6, GL1, GL2, GL3, GL4, GL5, GL6, GL7, GL8, GL9 |
| sc-the-attack-idle | W2, TY3, TY6, GL3, GL4, GL5, GL10, GL11, GL12 |
| sc-the-attack-lost | W2, TY2, TY3, TY6, SB7, SB8 |
| sc-master-wood | W2, MW1, MW2, MW3, MW4, MW5 (MW7 by shot) |

Every M row has a card. No card reads a row of another zone.

### 8.2 Module defects and rows defects

Module defects (13):
1. **medium**: 434's kill window. The event credit comes at phase 10, and if the player does not strike within about 13 s
   (phase 10's 5 s plus the walk from 17 to 20), Lescovar turns friendly at point 20 (`sc:746-748`): 434 then holds the event and
   never the kill, so it can never be completed; only an abandon frees it. Fix: give the event credit only at Lescovar's death by
   the escort player (or keep him on 14 until he dies or evades, and fail 434 at point 20).
2. **medium**: the escorts carry no quest (`Start(false, player, nullptr, ...)` `sc:1196`, `Start(false, player)` in phase 7):
   a lost or dead player leaves 434 INCOMPLETE (not failed) while the event resets, and Tyrion hides his quests until the Spybot
   respawns (240 s); the player must abandon and come back. Fix: pass 434 to both `Start`s, so the escort base fails it
   (`ScriptedEscortAI.cpp:168-180`).
3. **medium**: phase 12 and 13 have no timer and run on every update (`sc:867-890`); in 13 a dead escort player makes
   `RespawnInvolvedCreatures` run on every update until the lost check resets Lescovar (up to 5 s): the two Royal Guards are
   despawned and respawned tens of times. Fix: set the phase to 0 after the respawn and give 12 / 13 a 1 s timer.
4. **low**: Lescovar's `JustDied` (`sc:655-672`) does not call `npc_escortAI::JustDied`: the player's escort mark stays set. Fix:
   call the base first.
5. **low**: Bartleby: a pet's or any non-player's last blow ends the fight with no credit (`sc:76-84`), and his reset makes him
   friendly again: 1640 is stuck until abandoned. Fix: credit the dealer's owner (`GetCharmerOrOwnerPlayerOrPlayerItself`).
6. **low**: Dashel's accept changes the faction and the quest giver flag before thug 1's summon is checked, and returns false on
   its failure (`sc:437-452`), leaving him on 189 with no quest flag and no fight. Fix: summon first, or reset on failure.
7. **low**: the escort player's log-out: with no player found the lost check never fires (`ScriptedEscortAI.cpp:216-247`
   returns false) and Lescovar's points do nothing (`sc:721-723`): he walks the whole path with no scene and vanishes; Tyrion
   waits for the Spybot's respawn. Fix: treat a missing player as lost in Lescovar's update.
8. **low**: Master Wood's rude count is his, shared by every player and cleared only by `Reset` (`sc:1222-1227`): a second
   player's first /rude may get the third line or the charge. The fourth /rude does nothing (`sc:1236-1252`). Fix: a per-player
   count, or a reset after a quiet minute.
9. **trivial**: Tyrion's accept returns false while the event runs (`sc:1186-1188`), but the core has already added the quest
   and ignores the return (`Player.cpp:15009-15016`). The gossip hides the quest then, so only a shared quest reaches it. Fix:
   none needed; drop the dead return.
10. **trivial**: the Spybot's `AreCreaturesRequiredForQuestPresent` never returns false (`sc:956-1025`): its null checks are
    dead. Fix: return false when the priestess, Tyrion or Lescovar is missing.
11. **trivial**: Lady Prestor's select gives 4185's event without reading the quest again (`sc:518-522`); the core's
    `AreaExploredOrEventHappens` ignores a quest not in the log, so it is harmless. Fix: check the status.
12. **doc**: the header names quest 11223 and spell 42711 (`sc:17-28`); neither is in the file. Also Bartleby's accept uses a
    C-style cast of his AI (`sc:96`). Fix: drop them; `dynamic_cast`.
13. **doc**: `readme:15` says the core gives the units their `ai_name` when the module is off; every one is '' (`w0510`), so the
    module off leaves them with the default AI and every quest uncompletable. Fix: say so, and name R1.

No timer or callback of the module keeps a pointer: every unit is kept as an `ObjectGuid` and looked up again
(`GetMap()->GetCreature`), so a despawn or a log-out leaves no dangling pointer. R1 copies that: its scripts find units by entry
and distance, never by a stored guid beyond one script run.

Rows defects (1):
- **R1, high**: nothing in the rows stands in for the module: all four quests are uncompletable on a rows world (D1, D3, D5,
  D6), and three chains stop (1665; 1247 and the Missing Diplomat; 4186 and the Alliance Onyxia attunement; 394).

**R1, the rows package `sc-rows`** (ids **5501101-5501199**, the block reserved for Stormwind City; quest start scripts under the
quest ids 434, 1447 and 1640):

| Piece | Rows | Ids |
|---|---|---|
| the gate | `conditions` 5501101: `CONDITION_SCRIPT_LOADED` 62 with flag 0x1 (reversed), on the quest giver; every quest start script command carries it (1.11) | 5501101 |
| Bartleby | `creature_template` 6090 `ai_name` 'EventAI'; `quest_template` 1640 `StartScript` 1640; `quest_start_scripts` 1640: faction 168 (cmd 22) and attack the player (26); `creature_ai_events` 5501101 on aggro: `INVINCIBILITY` 15 % (52); 5501102 on HP 15 %: `QUEST_EXPLORED` 1640 to the victim if a player (7, with condition 5501102 "target is a player"), combat stop, faction reset, evade | events 5501101-5501102, scripts 5501101-5501103, conditions 5501102 |
| Dashel | 4961 'EventAI'; 1447 `StartScript` 1447; `quest_start_scripts` 1447: text 1961 to the player, the PvP flag off (cmd 4 on `UNIT_FIELD_FLAGS` 0x1000), faction 189, quest giver flag off, the two thugs (cmd 10, 30 s timed-or-dead, attacking the player), attack, phase 1; events: `INVINCIBILITY` 20 %, HP 20 % in phase 1 -> 1712, faction 35, combat stop, home, a script event to the thugs; reaching home -> the scene by delays 3 / 3 / 1.5 / 1 / 1.5 / 1 s, the thugs' lines and walks (cmd 3) with `DESPAWN_CREATURE` 3 s, `QUEST_EXPLORED` 1447 group mode 2, reset; with no thug alive (condition 5501104) straight to the credit; evade in phase 1 -> `FAIL_QUEST` 1447 (70, group) and the thugs despawned; 4969 'EventAI' with the stand-down script event | events 5501103-5501110, scripts 5501104-5501125, conditions 5501103-5501105 |
| Lady Prestor | 1749 `gossip_menu_id` 5501101; `gossip_menu` 5501101 page 2693; options: 5501101 "Pardon the intrusion ..." (condition 5501106: 4185 incomplete) -> menu 5501102 (page 2694) "My apologies ..." -> 5501103 (2695) "Begging your pardon ..." -> 5501104 (2696) "Thank you for your time ..." with action script 5501126 (`QUEST_EXPLORED` 4185, close gossip 187). Every page exists in `npc_text` (`nt`) | menus 5501101-5501104, script 5501126, condition 5501106 |
| Tyrion | 7766 `gossip_menu_id` 1761 (page 2393, exists, unused today); a second `gossip_menu` row (1761, 2394) with condition 5501107 (Tyrion not a quest giver, or no living Spybot within 166 yd), first in order so the core picks it; 434 `StartScript` 434: text 4593 by the Spybot, Tyrion's quest giver flag off, the Spybot's path started (cmd 60 from `creature_movement_special` 5501101) | condition 5501107, script 5501127 |
| the Spybot | 8856 'EventAI'; `creature_movement_special` path 5501101 = `swp` 8856 points 1-19 with point scripts 5501128-5501135 (1: Tyrion turns, display 6703, scale 1, 5 s wait; 2: the priestess `DESPAWN_CREATURE`, 3761; 6: 3781, 3783 at +5 s, 3782 and the kneel at +10 s; 18: 3762, 3784 +5, 3791 +10, Lescovar's path started +11) ; at 19 its own despawn; respawn -> Tyrion's quest giver flag back; an EventAI timer every 5 s out of combat while on the path: the escort player (remembered, cmd 107) dead or beyond 200 yd (condition 5501108) -> home and despawn | path 5501101, scripts 5501128-5501140, event 5501111, condition 5501108 |
| Lescovar, Marzon | 1754 'EventAI'; path 5501102 = `swp` 1754 points 1-22 with point scripts (13: the guards turn, 322, 3.5 s, then each guard 3690 and its walk; 17: Marzon by cmd 10, stealthed, 60 s timed-or-dead, and the meeting by delays 10 / 5 / 5 / 5 / 4 / 3 s; then `QUEST_EXPLORED` 434 group mode 2, Tyrion's yell 4613, both PvP off and faction 14; 5 s; Marzon walks off unless in combat; 20: faction 12, Marzon despawned; 21: the guards `DESPAWN_CREATURE` and `RESPAWN_CREATURE`, the priestess respawned, Tyrion back); aggro -> 3936 by Marzon, 3934, Marzon assists (72); death -> faction 12, the respawns and Tyrion back when Marzon is dead; 1755 'EventAI': death or despawn -> the same when Lescovar is dead; Lescovar's own lost check as the Spybot's | path 5501102, scripts 5501141-5501175, events 5501112-5501118, conditions 5501109-5501112 |
| Master Wood | 8383 'EventAI'; `creature_ai_events` `EVENT_T_RECEIVE_EMOTE` 22 with condition 5501113 (an Alliance player, out of combat): RUDE 77 in phases 0-4 (1403, 1404, 1402, nothing, the charge as a run to the player by cmd 3 and phase 0), each setting the next phase (cmd 44); WAVE 101, BOW 17, SALUTE 78, FLEX 41 -> the emotes 3, 23, 66, 11 (cmd 1) | events 5501119-5501127, scripts 5501176-5501185, condition 5501113 |
| the update's own undo and its `sql_shape.py` / `rows_lint.py` pass | | |

Ids used: 5501101-5501185 of the block (85 of 99), nothing outside it but the quest ids. The Royal Guards, the priestess,
Elling Trias and Bolvar are untouched.

Block checks (2026-11-16):
- `git grep -E '\b55011[0-9][0-9]\b'` over `sql/`, `modules/` and `src/` on fork/1181dev a19509941: **no hit**.
- Every id is at most 5501199, under 16777215 (the `mediumint` ceiling of `generic_scripts.id`, `conditions`, `gossip_menu`).
- No `test-cases/*/SHEET.md` on fork/tc/cards-new-way claims anything at or above 5501100; the nearest claims are Desolace's
  5501001-5501099 and its note "5500900-5501099" (`test-cases/Desolace/SHEET.md:675`). The block is free.
- The quest ids 434, 1447, 1640 (and 4185, not needed: its credit is a gossip script) have no row in `quest_start_scripts` or
  `quest_end_scripts` in the base world or any dated update, and no `StartScript` / `CompleteScript` (`w0507`).
- `gossip_menu` 1761 is named by no `creature_template` today (`gm`): R1 may give it to Tyrion.

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

| # | Question | Answer for these cards |
|---|---|---|
| 1 | Can every check fail? | Yes: each reads a line, a wire event, a flag or a status the rows world does not produce today (that is why they expect-fail there); the forbids end in a `gps_probe`. |
| 2 | What is set up by a GM, what is played? | Set up: the place (`.go creature`), the prior quests rewarded, god mode. Played: every accept, gossip, fight, abandon, emote, walk away and turn-in. FALLBACKs named: `.damage` on a thug or Dashel, `.aoedamage` on Lescovar and Marzon, the `.go` to Elling Trias and back from the lost spot. |
| 3 | Can a player reach every place? | Yes: every spot is a city NPC's; the only teleport past a walk is Elling Trias (a long city walk, not the subject). |
| 4 | Does the card prove which world runs? | W2 on every card; W1 by the lab (6.1). |
| 5 | Shortcut kills? | None of the module's units dies to a GM command unless the FALLBACK is used, and then it is counted. |
| 6 | Anchored on events or clocks? | Clock windows from the act's mark (rule (e): no line comes on rows), widened from the first C++ run. |
| 7 | Scaled? | No. |
| 8 | What the card does not see | The kneel, the morph's look, the animations (MW7 by shot), the PvP flag (DS3). |
| 9 | New console errors? | `forbid_err` from Setup on every card; R1's gate stops "EscortAI attempt to Start while already escorting" on C++ worlds. |
| 10 | Staleness | `depends` names the module, the rows update and trt. |
| 11 | Setup work beyond the subject? | One `.go creature` and the reads; no clear (nothing hostile near). |
| 12 | Lead faction | One for all (4.1), said in every card header. |

## DECISIONS (for the reviewer; the default first)

1. **Defect 1 (434's kill window) in R1**: copy the C++ (the event credit at the yell, faction 12 at point 20), so the rows equal
   the module; the module fix goes as its own change. Default: copy, and file the module fix.
2. **Defect 2 (no quest on the escorts)**: copy the C++ (434 not failed on a lost escort). Default: copy; the fix passes 434 in
   the module and R1 adds `FAIL_QUEST` together.
3. **Master Wood's charge in rows (D10)**: a run to the player (cmd 3) and no swing, until 6.9 says whether the C++ swings.
   Default: the run; MW5 reads the move and the distance, which both forms meet.
4. **Tyrion's page**: reuse the unused menu 1761 (page 2393) and add the 2394 row to it, rather than a new menu in the block.
   Default: 1761.
5. **The three Attack cards**: keep the idle and lost branches as their own cards (each about 5-7 min) rather than one long card.
   Default: three cards.
6. **The Elling Trias turn-in**: a marked `.go creature` rather than a walk across the city. Default: the teleport.

## Counts

86 mechanic rows: M 54, E 20, U 12. Every M row is read by a card; W1 is a log read for the lab (counted U).

| Class | Rows |
|---|---|
| M (54) | W2, BA1, BA3, BA4, BA5, BA8, DS1, DS2, DS4, DS6, DS7, DS8, DS9, DS10, DS11, DS15, DS16, KP1, KP2, KP3, KP4, KP5, KP6, KP8, TY1, TY2, TY3, TY4, TY6, SB1, SB2, SB3, SB4, SB5, SB6, SB7, SB8, GL1, GL2, GL3, GL4, GL5, GL6, GL7, GL8, GL9, GL10, GL11, GL12, MW1, MW2, MW3, MW4, MW5 |
| E (20) | W3, BA2, BA7, BA9, BA10, DS12, DS14, DS17, KP9, TY7, SB9, SB10, SB11, GL15, GL16, GL17, GL18, MW8, DOC1, DOC2 |
| U (12) | W1, BA6, DS3, DS5, DS13, KP7, TY5, GL13, GL14, MW6, MW7, MW9 |

D: 18:

| Class | Count | D |
|---|---|---|
| open | 3 | D4, D10, D11 |
| module wrong | 2 | D14, D18 |
| rows wrong | 9 | D1, D2, D3, D5, D6, D7, D8, D9, D12 |
| rows wrong (cosmetic) | 1 | D13 |
| accepted | 0 | |
| equal on both | 3 | D15, D16, D17 |

Module defects: 13 items: medium 3 (items 1-3), low 5 (items 4-8), trivial 3 (items 9-11), doc 2 (items 12, 13). Rows defects:
1 (R1 high). Rows wip: **needed** (R1, one package `sc-rows`, ids 5501101-5501199, quest start scripts 434, 1447 and 1640).

Old cards: none of this module; the grep's hits are other zones' and kept (section 2).

Open checks: 10 (6.1-6.10).

New cards: 7, all led by One (Alliance):

| Folder | Cards |
|---|---|
| `Beat-Bartleby` | sc-bartleby |
| `The-Missing-Diplomat` | sc-dashel |
| `The-True-Masters` | sc-katrana |
| `The-Attack` | sc-the-attack, sc-the-attack-idle, sc-the-attack-lost |
| `Master-Wood` | sc-master-wood |
