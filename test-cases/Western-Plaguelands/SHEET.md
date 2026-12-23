# Western Plaguelands (map 0, zone 28): the audit sheet

Opus 5.5, 2026-11-14 (EPIC10 zone sheet). Same structure as `test-cases/Thunder-Bluff/SHEET.md`, `test-cases/Loch-Modan/SHEET.md`
and `test-cases/Silverpine-Forest/SHEET.md`. the owner’s rule of 2026-11-02: a zone is done like a dungeon, by its module and
not by the flat cards; measure the C++ first, then make the rows identical (rows that differ from the C++ are a rows defect unless
the C++ is proven wrong, A16). Row ids (CA3, AT2 ...) are cited in the quotes of the cards to be generated; D-numbers are the
parity differences of section 1.7.

It covers the whole module `modules/mod-zone-western-plaguelands`: **four** registered names (`wp:318-342`).
- `npcs_dithers_and_arbington` for Alchemist Arbington 11056 (Chillwind Camp, Alliance) and Apothecary Dithers 11057 (the Bulwark,
  Horde): a gossip hello and a gossip select. A player who has turned in "Mission Accomplished!" (5237 or 5238) gets four
  "What does the ... Cauldron need?" options, a text per cauldron and then "Thanks, i need a Vitreous Focuser", which makes the NPC
  cast Vitreous Focuser 17529 on him (item 13370).
- `npc_the_scourge_cauldron` for The Scourge Cauldron 11152, an invisible trigger at each of the four plague cauldrons. When a player
  with that cauldron's "Target:" quest incomplete comes into its sight, it summons the Cauldron Lord who carries the cauldron key,
  and kills itself.
- `npc_andorhal_tower` for Andorhal Tower One to Four 10902-10905: invisible triggers that give the kill credit of "All Along the
  Watchtowers" (5097 / 5098) to a player in their sight while a Beacon Torch 176093 stands within 20 yd.
- `npc_highprotectorlorik` for High Protector Lorik 1846 in Hearthglen: a combat AI with Retribution Aura, Arcane Blast, Divine
  Shield, Holy Light and Shield Slam.

The sheet also covers the base data the script leans on: the templates and spawns, the eight "Target:" quests, 5097 / 5098,
5237 / 5238, the gossip texts, the cauldron objects, the Cauldron Lords' loot, the torch spell and its focus objects.

**Count:** 53 mechanic rows: M 31, E 13, U 9 (30 M read by the six new cards; W1 is a log read for the lab).
**Cards: 6** new (`wp-` prefix, none exist): wp-cauldrons-alliance, wp-cauldrons-horde, wp-watchtowers, wp-focuser-arbington,
wp-focuser-dithers, wp-lorik-fight. No old card touches the module.
**Rows: none exist.** Every `ai_name` is '' (`w0510`). On a rows world:
- the cauldron trigger and the four towers are `AggressorAI`s with faction 35, so they never even get a sight call: no Cauldron Lord
  is ever summoned, so the eight "Target:" quests can never be completed, and no tower ever credits, so 5097 / 5098 cannot either;
- Dithers and Arbington show their default text and the vendor option only: no cauldron options, no focuser;
- Lorik is a plain `AggressorAI`: melee and the template's aura, no spell.

**D: 14** (rows wrong 5, module wrong 1, accepted 2, open 2, equal on both 4). **Module defects: 7 items** (low 3, trivial 2,
doc 2). **Rows defects: 1** (R1, high: the whole module; a rows wip package specified in 8.2, free id block **2800001-2800099**).

**Lead faction (4.1):** the zone is contested, so it is decided per card.
- wp-cauldrons-alliance, wp-watchtowers, wp-focuser-arbington play **One** (Alliance quests 5216 / 5222, 5097, 5237; Arbington is
  Stormwind's, faction 12, hostile to the Horde).
- wp-cauldrons-horde and wp-focuser-dithers play **Orko** (Horde quests 5231 / 5235, 5238; Dithers is the Undercity's, faction 68,
  hostile to the Alliance).
- wp-lorik-fight plays **Pali** (Alliance). The Scarlet Crusade (faction 67) is hostile to both factions, so neither gates it; the
  seat is chosen for its class: Shield Slam needs a victim that casts, and One is a warrior with no cast.

Research only: no run, no MySQL, no lab, no trt.exe. Live-only facts are open checks in section 6; lab questions in section 7.

Sources:

- **C++** = `modules/mod-zone-western-plaguelands/` on fork/1181dev **8cec8323d**, read by `git show`. This worktree is tc/wp-sheet
  off fork tc/cards-new-way b9f670059. The module's last change is bfc12d0a1. 400 lines in all:
  - `wp` = `src/western_plaguelands.cpp` (344), namespace `mod_zone_western_plaguelands` (`wp:16`):
    - header `wp:1-6`, with `SDComment: Quest support: 5216,5219,5222,5225,5229,5231,5233,5235. To obtain Vitreous Focuser`; the
      ContentData `wp:8-12` names `npcs_dithers_and_arbington`, `npc_myranda_hag` (not in this module) and
      `npc_the_scourge_cauldron` (module defect 6);
    - `GossipHello_npcs_dithers_and_arbington` `wp:24-44`:
      - `PrepareQuestMenu` if he is a quest giver (`wp:26-27`); the vendor option `GOSSIP_TEXT_BROWSE_GOODS` (action TRADE) if he is
        a vendor (`wp:29-30`);
      - with 5237 **or** 5238 rewarded (`wp:32`), four options, `GOSSIP_ACTION_INFO_DEF + 1..4`: "What does the Felstone Field
        Cauldron need?", "... the Dalson's Tears Cauldron ...", "... the Writhing Haunt Cauldron ...", "... the Gahrron's Withering
        Cauldron need?" (`wp:34-37`), and `SEND_GOSSIP_MENU(3985)` (`wp:38`);
      - else `SEND_GOSSIP_MENU(GetGossipTextId(pCreature))` (`wp:40-41`), the `npc_gossip` text of the spawn; returns true;
    - `GossipSelect_npcs_dithers_and_arbington` `wp:46-75`:
      - TRADE: the vendor list (`wp:50-52`);
      - +1..+4: add "Thanks, i need a Vitreous Focuser" (+5) and send text 3980 / 3981 / 3982 / 3983 (`wp:53-68`);
      - +5: `CLOSE_GOSSIP_MENU`, then `pCreature->CastSpell(pPlayer, 17529, false)` (`wp:69-72`); no reward check here;
      - returns true for every action (`wp:74`);
    - `npc_the_scourge_cauldronAI : ScriptedAI` `wp:81-147`:
      - `Reset` calls `EnableMoveInLosEvent()` (`wp:88-91`);
      - `DoDie` `wp:93-101`: `DealDamage` of its whole health to itself, **then** `SetRespawnDelay(600)` when the delay is below 600 s
        (module defect 1);
      - `MoveInLineOfSight` `wp:103-146`: players only (`wp:105-106`; the second type check at `wp:108` is redundant). It switches
        on the trigger's own `GetAreaId()` and, when the player's status of either faction's quest is `QUEST_STATUS_INCOMPLETE`,
        calls `SummonCreature(<lord>, 0, 0, 0, 0, TEMPSUMMON_TIMED_OR_DEAD_DESPAWN, 600000)` and `DoDie()`:

        | Area | Cauldron | Quests (A / H) | Summon | Lines |
        |---|---|---|---|---|
        | 199 | Felstone Field | 5216 / 5229 | 11075 Cauldron Lord Bilemaw | `wp:112-118` |
        | 200 | Dalson's Tears | 5219 / 5231 | 11077 Cauldron Lord Malvinious | `wp:120-126` |
        | 201 | Gahrron's Withering | 5225 / 5235 | 11078 Cauldron Lord Soulwrath | `wp:128-134` |
        | 202 | The Writhing Haunt | 5222 / 5233 | 11076 Cauldron Lord Razarch | `wp:136-142` |

      - It has no distance, no line-of-sight and no GM check: the reach is whatever the relocation notify visits (1.3);
    - `npc_andorhal_towerAI : Scripted_NoMovementAI` `wp:153-183`: `GO_BEACON_TORCH` 176093 (`wp:150-152`); `Reset` calls
      `EnableMoveInLosEvent()` (`wp:160-163`); `MoveInLineOfSight`, players only: if `GetClosestGameObjectWithEntry(m_creature,
      176093, 20.0f)`, then `KilledMonsterCredit(own entry, own guid)` for that player (`wp:165-172`);
    - `npc_highprotectorlorikAI : ScriptedAI` `wp:189-311`, spells at `wp:191-199`: Retribution Aura 8990, Arcane Blast 10833,
      Divine Shield 13874, Holy Light 15493, Shield Slam 15655:
      - `Reset` `wp:216-224`: global cooldown 0, Arcane Blast 7000, Divine Shield / Holy Light / Shield Slam 2000;
      - `UpdateAI` `wp:226-306`. First, on every update, with or without a victim: if 8990 is missing, cast it on himself,
        triggered (`wp:228-229`). No victim, no further work (`wp:232-233`). Then a shared global cooldown (`wp:236-244`: 1 ms while
        he casts), and in order:
        - Divine Shield on himself at 15 % or below, again after 45 s, GCD 1 s (`wp:247-259`);
        - Arcane Blast on the victim, again after 10-12 s (`wp:262-274`);
        - Holy Light on himself at 60 % or below **and** mana above 700, again after 2-6 s (`wp:277-289`);
        - Shield Slam on the victim **while the victim casts a non-melee spell**, again after 9 s (`wp:292-304`);
        - melee (`wp:306`);
      - the timers tick only with a victim (`wp:232-233` returns first), so every first cast counts from the pull;
    - `AddSC_western_plaguelands` `wp:318-342`: the four names; Dithers / Arbington with `pGossipHello` and `pGossipSelect`
      (`wp:322-326`), the cauldron, the tower and Lorik with `GetAI` (`wp:328-341`).
  - `ldr` = `src/mod_zone_western_plaguelands_loader.cpp` (22): the conf `mod-zone-western-plaguelands.Enable`, default true
    (`ldr:15`). It logs one of two lines:
    - "[mod-zone-western-plaguelands] disabled by mod-zone-western-plaguelands.Enable -- no script registered" (`ldr:17`);
    - "[mod-zone-western-plaguelands] Western Plaguelands's scripts registered from the module" (`ldr:21`).
  - `conf` = `conf/mod-zone-western-plaguelands.conf.dist` (12, `Enable = 1` at `conf:12`).
  - `readme` = `README.md` (17). The switch at `readme:13-15`: "the core gives the creatures their `ai_name`" (`readme:15`). Every
    `ai_name` is '' (module defect 7).
- **Core** on fork/1181dev 8cec8323d, read by `git show`:
  - `CreatureAISelector.cpp:37-106` (the script's `GetAI` first, then `ai_name`, then by permit; `AggressorAI` for a creature that is
    not `NO_AGGRO`);
  - `Creature.h:1007-1015` (`EnableMoveInLosEvent`: clears `NO_SEARCH_FOR_OTHERS` / `NO_BROADCAST_TO_OTHERS`, sets
    `AI_USES_MOVE_IN_LOS`); `Unit.cpp:5537-5560` (`SetFactionTemplateId`: a faction with no hostile mask, such as 35, gets
    `NO_SEARCH_FOR_OTHERS` unless `AI_USES_MOVE_IN_LOS` is set);
  - `GridNotifiersImpl.h:60-70` (`CallAIMoveLOS`: skipped under `LOST_CONTROL | NO_SEARCH_FOR_OTHERS`, in evade, or with no AI),
    `:85-95` (`PlayerRelocationNotifier`: nothing for a dead or taxi-flying player, nothing for a dead creature; no distance test);
  - `Unit.cpp:10909-10976` (`RelocationNotifyEvent` visits the cells round the mover with the radius MaxCreaturesAttackRadius 40
    (`World.cpp:1126`) times Rate.Creature.Aggro; `OnRelocated` schedules it after `Visibility.AIRelocationNotifyDelay` 1000 ms
    (`World.cpp:683`) on **every** relocation; a unit that stands still sends none);
  - `Player::SetGameMaster` (faction 35, combat stop; the visibility stays on) and `Unit.cpp:7016` (`IsVisibleForOrDetect`: true
    for `VISIBILITY_ON`): a GM in GM mode is still seen by these triggers;
  - `Object.cpp:662-663` (a GM viewer is sent units without `UNIT_FLAG_NOT_SELECTABLE`, so a GM can select a trigger);
    `Object.cpp:2206-2240` (`SummonCreature` at x = y = z = 0: the summon stands `CONTACT_DISTANCE` beside the summoner, `:2237`);
  - `Object.h:87` and `TemporarySummon.cpp:124-140` (`TEMPSUMMON_TIMED_OR_DEAD_DESPAWN`: gone 600 s after the summon while out of
    combat and alive, or when its corpse goes);
  - `Creature.cpp:1908` (the respawn delay is read from the spawn at load), `:2140-2161` (the respawn time is fixed **at the death**
    from the delay of that moment), `:422-482` (`RemoveCorpse`);
  - `GameObject.cpp:1278-1284` (a GM in GM mode is sent objects that are not spawned; the client drops them at the next visibility
    pass, about 2 s after `.gm off`);
  - `Player.cpp:14262-14278` (`SendPreparedGossip`: the `npc_gossip` text, or the menu's when the template has a menu),
    `:14406-14446` (`GetGossipTextId`: the menu row with the highest fitting condition wins);
  - `CreatureEventAI.cpp:94-95` (an `EVENT_T_OOC_LOS` event enables the sight call), `:183` (an event's `condition_id` is asked of
    the invoker, the source being the creature), `:1449-1481` (`UpdateEventsOn_MoveInLineOfSight`: the range, the reaction and the
    flags); `CreatureEventAI.h:39-77` (event types: `TIMER_IN_COMBAT` 0, `HP` 2, `OOC_LOS` 10, `TARGET_CASTING` 13,
    `MISSING_AURA` 27), `:127-139` (`ULF_NO_LOS` 0x100, `ULF_SKIP_UNATTACKABLE` 0x200, `ULF_PLAYERS_ONLY` 0x400);
  - `CreatureAI.cpp:196-260` (`UpdateSpellsList` / `DoSpellsListCasts`: no health or target-casting gate per slot);
  - `ScriptMgr.h:115-130` (`KILL_CREDIT` 8, `TEMP_SUMMON_CREATURE` 10), `:144` (`CAST_SPELL` 15), `:247-250` (`DEAL_DAMAGE` 48),
    `:437-440` (`SET_RESPAWN_DELAY` 100, "for the creature's next death");
  - `Conditions.h:35-44` (`OR` -2, `AND` -1), `:63-65` (`AREAID` 4, target or source), `:77-82` (`QUESTREWARDED` 8,
    `QUESTTAKEN` 9), `:123-127` (`NEARBY_GAMEOBJECT` 21, around the target), `:496-498` (`CONDITION_FLAG_SWAP_TARGETS` 0x2);
  - `Commands.cpp:2954-2985` (`.aoedamage`), `:4110-4156` (`.quest add`), `:4158-4190` (`.quest remove`: back to NONE **and**
    not rewarded, `:4182-4185`), `:4276` (`.quest status`: "Quest ID: %u - [%s] - Rewarded: %s (%s)"), `:10715-10752`
    (`.npc aiinfo`: the AI class by `typeid`, and the template's script name whatever runs).
- **World** (`sql/` on fork/1181dev 8cec8323d, read as files):
  - `w0510` = `database_updates/world/20260510092659_world.sql` (creature_template, REPLACE; no later update changes these
    templates beyond the mass `loot_id` / pickpocket CASE statements):
    - High Protector Lorik **1846** (`w0510:3588`): level 61 elite (rank 1), 8300 hp, 2486 mana, faction 67, `npc_flags` 0,
      detection 20 yd, damage 279-334, `spell_id1-4` 13008 / 10833 / 15655 / 13874 (unused by both worlds), `auras` 8990, `ai_name`
      '', `script_name` 'npc_highprotectorlorik';
    - Andorhal Tower One-Four **10902-10905** (`w0510:8767-8770`): level 1, faction 35, `unit_flags` 33555200 (`NOT_SELECTABLE` and
      immune to players and NPCs), display 7804 (invisible), `flags_extra` 2, `script_name` 'npc_andorhal_tower';
    - Alchemist Arbington **11056** (`w0510:8867`): level 58, faction 12, `npc_flags` 7 (gossip, quest giver, vendor),
      `gossip_menu_id` 0; Apothecary Dithers **11057** (`w0510:8868`): faction 68, `npc_flags` 7, `gossip_menu_id` 0; both
      `script_name` 'npcs_dithers_and_arbington';
    - The Scourge Cauldron **11152** (`w0510:8923`): faction 35, `npc_flags` 2, `unit_flags` 33555200, display 7804,
      `flags_extra` 2, `script_name` 'npc_the_scourge_cauldron';
    - the Cauldron Lords (`w0510:8881-8884`), faction 21, `EventAI`, detection 18 yd: Bilemaw 11075 (53, 3940 hp), Razarch 11076
      (56, 2976 hp), Malvinious 11077 (55, 3172 hp), Soulwrath 11078 (58, 4263 hp). They have no spawn: only the trigger makes them.
  - `cre` = `base/tw_world_creature.sql:60` (map 0):

    | Guid | Unit | Position | Respawn |
    |---|---|---|---|
    | 28415 | Dithers | 1751.82 -729.987 60.15 (the Bulwark; Derrington 28421 stands 11 yd off) | 300 s |
    | 45242 | Arbington | 965.135 -1417.87 66.55 (Chillwind Camp; Valorfist 45239 stands 7.6 yd off) | 315 s |
    | 45420 | cauldron trigger, Felstone Field | 1726.79 -1179 59.34 | 473 s |
    | 45421 | cauldron trigger, Dalson's Tears | 1867.25 -1563.51 59.46 | 473 s |
    | 45422 | cauldron trigger, the Writhing Haunt | 1474.86 -1867.65 58.62 | 473 s |
    | 45419 | cauldron trigger, Gahrron's Withering | 1680.6 -2282.77 59.17 | 473 s |
    | 45429 / 45427 / 45428 / 45426 | Tower One / Two / Three / Four | 1314.08 -1305.33 63.79 / 1467.73 -1403.47 67.06 / 1553.46 -1488.11 67.72 / 1329.93 -1587.96 61.20 | 473 s, still |
    | 48616 | Lorik | 2857.62 -1515.51 145.79, a 39-point loop (`base/tw_world_creature_movement.sql:46`, x 2822-2917, y -1536 to -1439) | 660 s |

    Every cauldron stands among faction-21 undead: 9-13 within 35 yd, the nearest 3-11 yd off. Each tower has a Skeletal Warlord
    1788 (56, 10031 hp) 9-12 yd from the torch spot and Executioners 1787 within 25 yd. Two Scarlet Paladins 1834 (55, 7558 hp,
    guids 48595 and 48448, 0.2 yd apart) stand 21 yd from Lorik's spawn point; Scarlet Workers and Sentinels stand along his loop.
  - `go` = `base/tw_world_gameobject_template.sql:72` and `base/tw_world_gameobject.sql:57-58`:
    - the four "Scourge Cauldron" objects, type 2 (quest giver), lock 43: 176361 Felstone (guid 45324, 12 yd from its trigger),
      177289 Dalson's (45318), 176393 Writhing (45312), 176392 Gahrron's (45319). Each ends its area's two "Target:" quests;
    - Beacon Torch 176093, type 5;
    - the torch's spell focus objects 805, type 8: Andorhal Tower One 176094 (radius 15, guid 99887, 1304.99 -1318.37), Andorhal
      Tower 176095 (radius 20, 99886, 1481.41 -1414.8), Three 176096 (15, 99889, 1557.94 -1470.4), Four 176097 (15, 99888, 1311.9
      -1589.82). Each focus stands 16-18 yd from its tower unit, so the torch spot lies between them (the midpoints in 5.1).
  - `w0507` = `database_updates/world/20260507165648_world.sql` (quest_template; no later text or objective change):
    - **5216 / 5219 / 5222 / 5225** "Target: ..." (Alliance 589, `w0507:3411`, `:3414`, `:3417`, `:3420`) and **5229 / 5231 / 5233 /
      5235** (Horde 434, `w0507:3424`, `:3428`, `:3430`, `:3434`): each needs its key x1 (13194 Felstone, 13195 Dalson's, 13197
      Writhing, 13196 Gahrron's) and its bottle (13186-13189, the source item). Given by High Priestess MacDonnell 11053 (Chillwind)
      or Shadow Priestess Vandis 11055 (the Bulwark), ended at the cauldron object;
    - **5097 / 5098** "All Along the Watchtowers" (`w0507:3359-3360`): Alliance 589 / Horde 434, level 56, source item 12815 Beacon
      Torch, `ReqCreatureOrGOId1-4` 10902-10905 x1, no start script. From and to Valorfist 10838 / Derrington 10837;
    - **5237 / 5238** "Mission Accomplished!" (`w0507:3436-3437`): Alliance / Horde, level 58, no objective, reward 15799. From and to
      Valorfist / Derrington.
  - `loot` = `base/tw_world_creature_loot_template.sql:49`: each Lord drops its key as a quest drop (-100): 11075 13194, 11076 13197,
    11077 13195, 11078 13196.
  - `nt` = `base/tw_world_npc_text.sql:54`: 3979 -> 6525, 3980 -> 6520, 3981 -> 6521, 3982 -> 6522, 3983 -> 6523, 3984 -> 6524,
    3985 -> 6525. `bt` = `base/tw_world_broadcast_text.sql:49`:
    - 6520: the Felstone agent needs "six osseous agitators" from skeletal undead;
    - 6521 and **6522 are the same text**: "five somatic intensifiers" from zombie or ghoul undead (a data note: the Writhing Haunt's
      text repeats Dalson's);
    - 6523: "four ectoplasmic resonators" from wraith and ghostly undead;
    - 6524: "This job is definitely not worth sixteen-five a year.";
    - 6525: "Well now $n, let's get to work on those cauldrons! ... get a vitreous focuser from me ...".
  - `ng` = `base/tw_world_npc_gossip.sql:39`: (28415, 3979) for Dithers, so his default text is 6525 already; (45242, 3984) for
    Arbington.
  - `gm` = `base/tw_world_gossip_menu.sql:41`: menu 3228 holds texts 3985 and 3984 with no condition, and no template uses it; menu
    3985 belongs to Gregor Greystone 10431. `gmo` = `base/tw_world_gossip_menu_option.sql`: menu 0, the defaults by npc flag (the
    vendor option "I want to browse your goods.", npcflag 4).
  - `st` = `base/tw_world_spell_template.sql`: 17529 Vitreous Focuser (`:13656`, create item 13370, a cast time); 17016 Placing
    Beacon Torch (`:13222`, summons 176093 in front of the caster, spell focus 805); 8990 Retribution Aura (`:7453`); 10833 Arcane
    Blast (`:8705`, a knockback); 13874 Divine Shield (`:10694`); 15493 Holy Light (`:11936`, a cast time, 150 mana); 15655 Shield
    Slam (`:12052`; `20260721013813_world.sql:363` adds `customFlags` 32768).
  - `it` = `base/tw_world_item_template.sql:170-171`: 12815 Beacon Torch (quest class, max count 1, spell 17016, 5 charges); 13370
    Vitreous Focuser (quest class, **max count 1**, bonding 4); the keys and bottles; 15799 Heroic Commendation Medal.
  - `fac` = `base/tw_world_faction_template.sql:51`: 12 (Arbington) hostile 4, the Horde; 68 (Dithers) hostile 2, the Alliance;
    67 (Scarlet) hostile 1, every player; 21 (the undead) hostile 1; 35 friendly to all.
  - `ai` = `base/tw_world_creature_ai_events.sql:52`: the Lords' aggro lines (texts 6494-6497) and Drain Life 17173 for Razarch and
    Malvinious. No `creature_ai_events` row exists for 1846, 10902-10905, 11056, 11057 or 11152.

## 1. Inventory

### 1.1 Units, quests, texts (map 0)

| Entry | Name | Facts | Spawn | AI on a C++ world | AI on a rows world (today) |
|---|---|---|---|---|---|
| 11152 | The Scourge Cauldron | invisible trigger, faction 35, not selectable (`w0510:8923`) | four, 473 s (`cre`) | `npc_the_scourge_cauldronAI` | `AggressorAI`, no sight call (`NO_SEARCH_FOR_OTHERS`) |
| 10902-10905 | Andorhal Tower One-Four | invisible triggers, faction 35 (`w0510:8767-8770`) | one each, 473 s | `npc_andorhal_towerAI` | `AggressorAI`, no sight call |
| 11056 | Alchemist Arbington | faction 12, gossip + quest giver + vendor (`w0510:8867`) | 45242, Chillwind Camp | no `GetAI`: `ReactorAI` or `AggressorAI` by permit, the same on both | the same |
| 11057 | Apothecary Dithers | faction 68, flags 7 (`w0510:8868`) | 28415, the Bulwark | the same on both | the same |
| 1846 | High Protector Lorik | level 61 elite, 8300 hp, faction 67 (`w0510:3588`) | 48616, a waypoint loop in Hearthglen | `npc_highprotectorlorikAI` | `AggressorAI` (aura from the template only) |
| 11075-11078 | the Cauldron Lords | `EventAI`, faction 21 (`w0510:8881-8884`) | none: summoned | `CreatureEventAI` (base rows) | the same, but never summoned |
| 5216 ... 5235 (8 quests) | "Target: ..." | key + bottle, ended at the cauldron (`w0507`) | | completable | **not completable**: no Lord, no key (R1) |
| 5097 / 5098 | All Along the Watchtowers | four tower credits (`w0507:3359-3360`) | | completable | **not completable** (R1) |
| 5237 / 5238 | Mission Accomplished! | no objective (`w0507:3436-3437`) | | the key to Dithers' and Arbington's options | the same quest, but it unlocks nothing (R1) |

Out of scope: the "Target:" chain before 5216 / 5229 (MacDonnell's and Vandis's earlier quests), the cauldron objects' own turn-in
and the next quests, the Lords' base `EventAI`, the Hearthglen Scarlets other than Lorik, and the zone's other quests and units.

### 1.2 The way in

Western Plaguelands is map 0; a seat hops with `.go creature <guid>` or `.go xyz`. The friendly camps are the Bulwark (Dithers,
Derrington) for the Horde and Chillwind Camp (Arbington, Valorfist) for the Alliance; the cauldrons, Andorhal and Hearthglen are
hostile ground. Every hostile spot is cleared by `.aoedamage` under `.gm on` first. The triggers are the subjects of the cauldron and
tower cards; Dithers and Arbington have no `GetAI`, so their cards hop first to a trigger for the world proof (W2) and give a
`setup_reason` for the second hop.

### 1.3 Which world, "W", and the triggers' reach

| # | Mechanic | C++ | Rows (today; after R1) | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the module's startup line | `ldr:17` / `ldr:21` | none (not loaded) or `ldr:17` (Enable 0) | the world log at start: a log read for the lab (6.9) | M | n/a | none |
| W2 | the subject's AI class tells the worlds apart | `npc_the_scourge_cauldronAI`, `npc_andorhal_towerAI`, `npc_highprotectorlorikAI` (`CreatureAISelector.cpp:37-106`) | today `AggressorAI`; after R1 `CreatureEventAI` (R1 sets `ai_name` 'EventAI' on 11152, 10902-10905 and 1846) | `.npc aiinfo` with the trigger or Lorik selected (a GM can select a trigger, `Object.cpp:662-663`); the class is the premise of every C++ / rows expectation and is recorded | M | differs by design (the proof) | all six (Setup) |
| W3 | the module unloaded while running | a made AI stays until the creature is made again; the gossip hooks stop at once | the rows act from the next creation / hello | none: `module unload` is a console command | U | D13 | none |

The reach of both triggers: the sight call comes from the player's relocation notify (`Unit.cpp:10909-10976`), which visits every
creature in the cells within 40 yd of the player and tests no distance (`GridNotifiersImpl.h:85-95`). The script adds none, so a
cauldron fires on a quester somewhere between 40 yd and the far edge of the visited cells (about 50 yd), through walls, and only
when the player moves: a player who stands still sends no notify.

### 1.4 The cauldrons, "CA"

| # | Mechanic | C++ | Rows (today; after R1) | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| CA1 | Felstone: 5216 incomplete brings Cauldron Lord Bilemaw 11075 | `wp:112-118` | none; R1 event 2800050 | wire: 11075 created beside the trigger in the walk's window w..w+6 after One passes 55 yd (mark l) | M | D1 | wp-cauldrons-alliance |
| CA2 | the Writhing Haunt: 5222 brings Razarch 11076 | `wp:136-142` | none; R1 event 2800052 | the same read for 11076 | M | D1 | wp-cauldrons-alliance |
| CA3 | Dalson's Tears: 5231 brings Malvinious 11077 | `wp:120-126` | none; R1 event 2800051 | the same read for 11077 | M | D1 | wp-cauldrons-horde |
| CA4 | Gahrron's Withering: 5235 brings Soulwrath 11078 | `wp:128-134` | none; R1 event 2800053 | the same read for 11078 | M | D1 | wp-cauldrons-horde |
| CA5 | the other faction's quest of each area (5229 at Felstone, 5233 at the Haunt, 5219 at Dalson's, 5225 at Gahrron's) | the second half of each `\|\|` | the same OR in R1 | none: the same line read with the other quest id would need a seat of the other faction at a hostile camp's quest | E | = | none |
| CA6 | with no "Target:" quest in the log, nothing comes | `wp:112-142` (the status test) | the same (today nothing; after R1 the condition) | forbid: no 1107x created in the Without walk; a `.gps` reply inside the window is its premise | M | = | both cauldron cards |
| CA7 | with the quest COMPLETE (the key and the bottle held), nothing comes | the status test is INCOMPLETE only | the same after R1 (`value2` 1) | none: it needs the trigger alive again (8 min, CA9) after the key | E | = | none |
| CA8 | the trigger dies at the summon, so a second walk-in brings no second Lord | `wp:93-101` | after R1 DEAL_DAMAGE 100 % | forbid: no second 1107x created on the walk back in, l+15..l+45; the trigger's `.npc aiinfo` answers no living creature (lab point 6) | M | = | both cauldron cards |
| CA9 | the trigger comes back after 473 s on the first death after a load, 600 s afterwards | `wp:93-101`, `Creature.cpp:2140-2161` (module defect 1) | after R1 600 s on every death (`SET_RESPAWN_DELAY` before the kill) | none: a 8-10 min wait for a value 230 can read (6.6) | E | D2 | none |
| CA10 | the reach: the summon fires at the notify's edge, 40-50 yd, with no line of sight | `wp:103-146`, `Unit.cpp:10909-10976` | after R1 `OOC_LOS` with `ULF_NO_LOS`, max range 100 (the notify stays the limit) | the summon falls in the leg from 70 yd to 30 yd; the One-to-cauldron distance at mark l is recorded from `.gps` | M | D3 | both cauldron cards |
| CA11 | a GM in GM mode with the quest summons too | no `IsGameMaster` test; GM mode keeps him visible (module defect 2) | after R1 the same (`ULF_PLAYERS_ONLY` counts a GM) | none: every Setup keeps the quests out of the log until the GM is off (5.1); a forced GM summon would spend the trigger | E | D12 | none |
| CA12 | the Lord's aggro line and spells | base `EventAI` (`ai`) | the same | none: not the module; the Key step's fight sees them, recorded | U | = | none |
| CA13 | the Lord goes 600 s after the summon out of combat, or with his corpse | `wp:116`, `TemporarySummon.cpp:124-140` | after R1 `dataint4` 1, 600000 ms | none: a 10 min wait | E | = | none |
| CA14 | the key: the Lord's death drops it, and the quest turns COMPLETE | `loot` (core loot) | the same once a Lord exists | the Key step: the Lord killed by the seat, the key looted; `.quest status` "[COMPLETE]" k..k+3 | M | D1 (no Lord today) | both cauldron cards |
| CA15 | the redundant player-type test | `wp:108` (module defect 5) | none | none | U | = | none |
| CA16 | a dead or flying player never triggers | `GridNotifiersImpl.h:85-88` | the same | none: core | U | = | none |

### 1.5 The Andorhal towers, "AT"

| # | Mechanic | C++ | Rows (today; after R1) | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| AT1 | Tower One 10902 credits a moving player with 5097 while a torch stands within 20 yd of it | `wp:165-172` | none; R1 event 2800054 | Lua quest-log objective "Tower One marked: 1/1" (unverified) after the step t..t+4; the judged read is AT9 | M | D4 | wp-watchtowers |
| AT2 | Tower Two 10903 | the same | none; R1 2800055 | "Tower Two marked: 1/1" | M | D4 | wp-watchtowers |
| AT3 | Tower Three 10904 | the same | none; R1 2800056 | "Tower Three marked: 1/1" | M | D4 | wp-watchtowers |
| AT4 | Tower Four 10905 | the same | none; R1 2800057 | "Tower Four marked: 1/1" | M | D4 | wp-watchtowers |
| AT5 | no torch, no credit | `wp:168` | the same | at Tower One before the torch: a 12 yd walk past the tower, then "Tower One marked: 0/1" and `.quest status 5097` "[INCOMPLETE]" | M | = | wp-watchtowers |
| AT6 | a torch more than 20 yd from the tower gives nothing | `wp:168` | after R1 the condition's 20 yd | none: the focus (15 yd) and the tower (16-18 yd apart) leave a thin band; the placement is not precise enough to judge | E | = | none |
| AT7 | the credit waits for the player's next move | no notify while he stands (`Unit.cpp:10957-10976`) | the same | none judged: the card steps 3 yd after each torch; lab point 4 records whether a credit came before the step | E | = | none |
| AT8 | any player whose notify reaches the tower gets the credit, not only the torch's placer (module defect 3) | `wp:165-172` | after R1 the same, one player per 1 s repeat (D5) | none: it needs a second seat with 5097 | E | D5 | none |
| AT9 | 5097 COMPLETE after the four credits | the quest's four `ReqCreatureOrGOId` | the same once the towers credit | `.quest status 5097` "[INCOMPLETE]" after Tower Three, "[COMPLETE]" after Tower Four t4..t4+4 | M | D4 | wp-watchtowers |
| AT10 | the Horde's 5098 by the same hook | `KilledMonsterCredit` serves every quest that asks for the entry | the same | none: the same line for Orko | E | = | none |
| AT11 | the torch's object, its lifetime, the spell focus | core spell 17016 (`st`) | the same | none: core; the cast is the premise of each tower step (the torch seen within 20 yd by `.gobject near` under GM, lab point 3) | U | = | none |

### 1.6 Dithers and Arbington, "GO", and Lorik, "LO"

| # | Mechanic | C++ | Rows (today; after R1) | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| GO1 | without 5237 / 5238 rewarded: the spawn's own text and the vendor option only | `wp:26-30`, `wp:40-41` | the same today (`ng`, menu 0's vendor option); after R1 menus 2800030 / 2800031 with no option but the vendor | `GossipFrame` shown k..k+2; `GetNumGossipOptions()` 1; Arbington's text holds "sixteen-five a year", Dithers' "get to work on those cauldrons" (unverified) | M | = | both focuser cards |
| GO2 | with 5237 or 5238 rewarded: four options and text 3985 | `wp:32-38` | **none** today; R1 options 1-4 under condition 2800003 | `GetNumGossipOptions()` 5 (vendor first); the text holds "get to work on those cauldrons" (unverified) | M | D6 | both focuser cards |
| GO3 | option Felstone: text 3980 and the focuser option | `wp:53-56` | none; R1 menu 2800032 | `GetGossipText()` holds "osseous agitators" (unverified); `GetNumGossipOptions()` 1 | M | D6 | both focuser cards |
| GO4 | option Dalson's: text 3981 | `wp:57-60` | none; R1 2800033 | "somatic intensifiers" (unverified) | M | D6 | wp-focuser-dithers |
| GO5 | option the Writhing Haunt: text 3982 (the same words as 3981, data note) | `wp:61-64` | none; R1 2800034 | "somatic intensifiers" (unverified) and one option | M | D6 | wp-focuser-dithers |
| GO6 | option Gahrron's: text 3983 | `wp:65-68` | none; R1 2800035 | "ectoplasmic resonators" (unverified) | M | D6 | wp-focuser-dithers |
| GO7 | the focuser option: the window closes and the NPC casts 17529 on the player; 13370 lands in the bags | `wp:69-72` | none; R1 `gossip_scripts` 2800040 | `GossipFrame` hidden by s+1; wire `spell 17529 by 1105x` s..s+4; `GetItemCount(13370)` 1 by s+5 | M | D7 | both focuser cards |
| GO8 | asked again with 13370 held: the cast comes and the item does not (max count 1) | `wp:69-72`, `it` | after R1 the same | wire `spell 17529 by 11057` r..r+4; `GetItemCount(13370)` still 1 at r+5 | M | D7 | wp-focuser-dithers |
| GO9 | the vendor option opens the vendor list | `wp:50-52` | the core's vendor option (menu 0 today; R1's option 0) | `MerchantFrame` shown v..v+2 (unverified API) | M | = | wp-focuser-dithers |
| GO10 | the other faction's reward unlocks the same options (5237 at Dithers) | `wp:32` | the same OR in R1 | none: a Horde seat cannot take the Alliance's 5237 at Valorfist | E | = | none |
| GO11 | his quest list in the same window | `wp:26-27`, core | the core | none: core | U | = | none |
| GO12 | action +5 sent with no reward unlocked still casts | `wp:69-72` (module defect 4) | after R1 an option row exists only under its menu | none: needs a forged packet | U | = | none |
| LO1 | Lorik pulls a player in 20 yd, melees, and wears Retribution Aura | `wp:228-229`, `wp:306`, `w0510:3588` | the same (`AggressorAI`, the template's aura) | wire `attack start by 1846 on` Pali g..g+6 (mark a); his melee on Pali in the combat log | M | = | wp-lorik-fight |
| LO2 | the aura comes back at once when it is taken off, in or out of combat | `wp:228-229` | **none** today (the template aura only); R1 event 2800064 (`MISSING_AURA`) | `.unaura 8990` with Lorik selected (mark u); wire `spell 8990 by 1846` u..u+2 | M | D9 | wp-lorik-fight |
| LO3 | Arcane Blast 7 s after the pull, then every 10-12 s | `wp:219`, `wp:262-274` | none; R1 2800060 | `spell 10833 by 1846` a+6..a+9.5 and again 10-12 s after the first (+1.5 s on rows) | M | D8 | wp-lorik-fight |
| LO4 | Shield Slam on a victim that casts | `wp:292-304` | none; R1 2800063 (`TARGET_CASTING`) | Pali starts Holy Light on herself (mark h); `spell 15655 by 1846` h..h+2.5 | M | D8, D14 | wp-lorik-fight |
| LO5 | Holy Light on himself at 60 % or below, with mana | `wp:277-289` | none; R1 2800062 | after the Shield step's `.damage`: `start 15493 by 1846` d+1..d+6 | M | D8, D11 | wp-lorik-fight |
| LO6 | Divine Shield at 15 % or below, then 45 s | `wp:247-259` | none; R1 2800061 | `.damage 7300` from full health (mark d); `spell 13874 by 1846` d..d+2.5 | M | D8 | wp-lorik-fight |
| LO7 | the shared 1 s global cooldown and the 2 s first delay | `wp:220-221`, `wp:236-244` | R1 has no shared cooldown | none: inside the windows of LO4-LO6 | E | D10 | none |
| LO8 | no Holy Light at 700 mana or less | `wp:279` | R1: a mana condition if one exists (D11) | none: draining 1800 mana would need 12 heals | E | D11 | none |
| LO9 | his waypoint loop | core (`base/tw_world_creature_movement.sql:46`) | the same | none: core | U | = | none |
| LO10 | an evade resets his timers | `wp:216-224` | EventAI resets its events | none: a second pull for the same timers | E | = | none |
| LO11 | the template's `spell_id1-4` | unused (no spell list) | unused | none | U | = | none |

### 1.7 Parity differences (D)

| D | What differs | C++ | Rows | Kind | Seen by |
|---|---|---|---|---|---|
| D1 | the Cauldron Lord summon | `wp:103-146` | **none**: no sight call, no Lord, eight quests dead | **rows wrong**, R1 | CA1-CA4, CA14 |
| D2 | the trigger's respawn after the summon | 473 s on the first death after a load, 600 s later (the delay is set after the death, `Creature.cpp:2140-2161`) | R1: 600 s on every death | **module wrong**, module defect 1 (DECISIONS 2) | CA9 (the lab’s read, 6.6) |
| D3 | the trigger's reach | the notify's cells, 40-50 yd, no line of sight | R1: `OOC_LOS`, `ULF_NO_LOS`, max range 100, so the notify stays the limit | **equal on both** by R1's spec | CA10 |
| D4 | the tower credit | `wp:165-172` | **none** | **rows wrong**, R1 | AT1-AT4, AT9 |
| D5 | two players reaching one tower in the same second | each gets the credit | R1: the event's 1 s repeat serves one | **accepted** (DECISIONS 4): one seat per card; the repeat is the notify's own delay | AT8 |
| D6 | the cauldron options and their texts | `wp:32-68` | **none**: the default text and the vendor option | **rows wrong**, R1 | GO2-GO6 |
| D7 | the focuser cast | `wp:69-72` | **none** | **rows wrong**, R1 | GO7, GO8 |
| D8 | Lorik's four spells | `wp:247-304` | **none**: melee only | **rows wrong**, R1 | LO3-LO6 |
| D9 | the aura's return out of combat | every update, with or without a victim (`wp:228-229`) | R1 `MISSING_AURA`; whether that event runs out of combat is not read here | **open**: a wip check of `CreatureEventAI` before R1's GO | LO2 |
| D10 | the shared 1 s cooldown and the 2 s first delay of three checks | `wp:220-221`, `wp:236-244` | none in R1 | **accepted** (DECISIONS 6): the windows of LO4-LO6 hold both | LO4-LO6 |
| D11 | Holy Light's 700-mana gate | `wp:279` | R1: a condition on the creature's mana if the core has one | **open**: a wip check; if none, drop the gate and accept | LO5, LO8 |
| D12 | a GM in GM mode with the quest | summons (no GM test) | after R1 the same | **equal on both** (module defect 2 records it) | CA11 |
| D13 | the module unloaded at run time | the made AIs and the hooks | the rows act from the next creation / hello | **equal on both** by design | W3 |
| D14 | Shield Slam's trigger | the victim casts a non-melee spell (`wp:294`) | R1 `TARGET_CASTING` | **equal on both** by R1's spec; that the event reads the victim is a wip check | LO4 |

### 1.8 Under the loaded module (what the R1 rows do on a C++ world)

| R1 writes (8.2) | Acts on a C++ world? | Why |
|---|---|---|
| `ai_name` 'EventAI' on 11152, 10902-10905 and 1846, and their `creature_ai_events` / `creature_ai_scripts` | no | the script's `GetAI` comes first (`CreatureAISelector.cpp:37-106`), so `CreatureEventAI` is never made for them |
| `gossip_menu_id` 2800030 / 2800031 on 11056 / 11057, the menus, the options, `gossip_scripts` 2800040, the conditions | no | the hello and the select return true (`wp:43`, `wp:74`), so `PrepareGossipMenu` and `Player::OnGossipSelect` never run |

Verdict: nothing doubles, and no row needs a SCRIPT_LOADED gate. W2 stays the proof: after R1 a rows world reads
`CreatureEventAI` where a C++ world reads the script's class.

## 2. Existing cards (read)

None touches the module. I searched trt `Claude outputs/karty/test/*.toml` (492 files) and `test-cases/**` (this worktree). The
terms were Western Plaguelands, Chillwind, Andorhal, Bulwark, Sorrow Hill, Dithers, Arbington, Lorik, Cauldron, Beacon Torch,
Watchtower, and the ids 1846, 10902-10905, 11056, 11057, 11075-11078, 11152, 176093, 176361, 177289, 176393, 176392, 5097, 5098,
5216-5238, 17529 and 17016:
- `karty/test/a30p6yg.toml`, `a30p6ygc.toml`, `a30p6yw.toml`, `a30p6ywc.toml` (Sapphiron): the number 5237 is a Naxxramas
  coordinate. **Keep**, untouched.
- `karty/test/b212.toml` (the terrain streaming walk): the number 10903 is a coordinate. **Keep**, untouched.
- `test-cases/Scholomance/` (`so_cards.py` and 14 cards): they name Western Plaguelands as the landing outside the instance (Caer
  Darrow). Another module's green cards. **Keep**, untouched.
- `test-cases/The-Black-Morass/bm_cards.py:3065`, the Crescent Grove, Hateforge Quarry and Sunken Temple SHEETs and
  `Temple-of-AhnQiraj/_dungeon/ar20`: number hits only. **Keep**, untouched.

Nothing to rewrite or delete. No overlap with another zone's cards.

## 3. Gap classes (every E and U line)

- **E** (13):
  - CA5 (the other faction's quest of each area), CA7 (a COMPLETE quester: the trigger must come back first), CA9 (an 8-10 min
    respawn, read by the lab instead), CA11 (a GM summon would spend the trigger), CA13 (the Lord's 10 min despawn);
  - AT6 (the 20 yd edge is not precise enough to place), AT7 (the credit before the step, recorded only), AT8 (a second seat with
    5097), AT10 (the Horde quest by the same hook);
  - GO10 (the other faction's reward);
  - LO7 (the shared cooldown, inside the windows), LO8 (the mana gate, 12 heals), LO10 (a second pull).
- **U** (9): W3 (a console command), CA12 (the Lords' base rows), CA15 (redundant code), CA16 (core), AT11 (core spell), GO11 (core
  quest list), GO12 (a forged packet), LO9 (core waypoints), LO11 (unused template fields).
- **M without a card** (1): W1, a log read for the lab (6.9).

## 4. Party

- wp-cauldrons-alliance, wp-watchtowers, wp-focuser-arbington: **One** alone (`group = false`).
- wp-cauldrons-horde and wp-focuser-dithers: **Orko** alone (a Horde lead plays alone, the bots are Alliance).
- wp-lorik-fight: **Pali** alone. Lorik and his Scarlets are hostile to every seat; Pali's Holy Light is the cast LO4 needs.
- `.god on` in every Setup. GM is used only for the hops, the reads, the AoE clears, the FALLBACK quest moves and item
  cleanup. Every dialog read and every walk-in is made with **GM off**: a GM skips the gossip conditions (so a rows world after R1
  would show the options to anyone), and a GM in GM mode still triggers a cauldron (CA11).

### 4.1 Character and faction

The rule: the lead is of the content's faction. For a Horde player the masks of `fac:51` are 4; for an Alliance player, 2.

| Unit / quest | Gate | For Orko (Horde) | For One / Pali (Alliance) | Cite |
|---|---|---|---|---|
| Arbington 11056 (faction 12), Valorfist 10838, MacDonnell 11053 | hostile 4 | hostile: no gossip, guards attack | friendly | `w0510:8867`, `fac:51` |
| Dithers 11057 (faction 68), Derrington 10837, Vandis 11055 | hostile 2 | friendly | hostile | `w0510:8868` |
| 5216 / 5222 / 5097 / 5237 | RequiredRaces 589 | refused | Alliance quests; FALLBACK `.quest add` (the chains before them are not the module) | `w0507` |
| 5231 / 5235 / 5098 / 5238 | RequiredRaces 434 | Horde quests; FALLBACK `.quest add` | refused | `w0507` |
| the cauldron triggers, the towers (faction 35) | none | the hook reads the quest only | the same | `w0510` |
| Lorik 1846 (faction 67) | hostile to all | hostile | hostile | `w0510:3588` |
| the undead round the cauldrons and towers (21) | hostile to all | cleared by AoE | cleared by AoE | `cre` |

Per card:
- **wp-cauldrons-alliance. Lead faction: One** (Alliance). 5216 and 5222 are Alliance quests from MacDonnell at Chillwind Camp.
  Pali would do the same; One is the default Alliance lead.
- **wp-cauldrons-horde. Lead faction: Orko** (Horde). 5231 and 5235 are Horde quests from Vandis at the Bulwark. Rogo would do the
  same; Orko is the default Horde lead.
- **wp-watchtowers. Lead faction: One** (Alliance). 5097 is Valorfist's at Chillwind Camp; the Horde's 5098 runs through the same
  hook (AT10), so one faction is enough.
- **wp-focuser-arbington. Lead faction: One** (Alliance). Arbington is Stormwind's (faction 12, hostile to the Horde), and his
  unlock is turned in at Valorfist (5237).
- **wp-focuser-dithers. Lead faction: Orko** (Horde). Dithers is the Undercity's (faction 68, hostile to the Alliance), and his
  unlock is turned in at Derrington (5238).
- **wp-lorik-fight. Lead faction: Pali** (Alliance). The Scarlet Crusade is hostile to both factions, so no faction gate decides;
  Pali is the Alliance seat with a cast-time spell (LO4). No Horde seat casts either (Orko is a warrior).

## 5. Card plan (6 cards)

| Card | Folder | Lead | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|---|
| wp-cauldrons-alliance | `Cauldrons-Alliance` | One | i1 / i2 / w2 | i3 / w1 | Setup; Without; Felstone; Again; Key; Haunt; Clean | W2, CA1, CA2, CA6, CA8, CA10, CA14 | about 5 min |
| wp-cauldrons-horde | `Cauldrons-Horde` | Orko | i1 / i2 / w2 | i3 / w1 | Setup; Without; Dalson; Again; Key; Gahrron; Clean | W2, CA3, CA4, CA6, CA8, CA10, CA14 | about 5 min |
| wp-watchtowers | `Watchtowers` | One | i1 / i2 / w2 | i3 / w1 | Setup; Untorched; One; Two; Three; Four; Clean | W2, AT1-AT5, AT9 | about 4 min |
| wp-focuser-arbington | `Focuser-Arbington` | One | i1 / i2 / w2 | i3 / w1 | Setup; Without; Reward; Options; Focuser; Clean | W2, GO1-GO3, GO7 | about 2 min |
| wp-focuser-dithers | `Focuser-Dithers` | Orko | i1 / i2 / w2 | i3 / w1 | Setup; Without; Reward; Options; Focuser; Again; Vendor; Clean | W2, GO1-GO9 | about 3 min |
| wp-lorik-fight | `High-Protector-Lorik` | Pali | i1 / i2 / w2 | i3 / w1 | Setup; Aura; Alone; Slam; Shield; Clean | W2, LO1-LO6 | about 2 min |

There is one card per mechanic group for both modes, and no `-cpp` twin. A card tells the modes apart by W2's class, read in its
Setup.

`expect_fail` per world. Each one names its defect and is lifted when R1 is applied and its run is green. No C++ world carries an
`expect_fail`: the module defects of 8.2 are recorded, not expect-failed, and no card step judges one of them.

| Card | i1 / i2 / w2 (C++) | i3 / w1 (rows) |
|---|---|---|
| wp-cauldrons-alliance | none | `["Felstone", "Key", "Haunt"]` (R1: CA1, CA2, CA14); Without and Again are green today |
| wp-cauldrons-horde | none | `["Dalson", "Key", "Gahrron"]` (R1: CA3, CA4, CA14) |
| wp-watchtowers | none | `["One", "Two", "Three", "Four"]` (R1: AT1-AT4, AT9); Untorched is green today |
| wp-focuser-arbington | none | `["Options", "Focuser"]` (R1: GO2, GO3, GO7) |
| wp-focuser-dithers | none | `["Options", "Focuser", "Again"]` (R1: GO2-GO8); Without and Vendor are green today |
| wp-lorik-fight | none | `["Aura", "Alone", "Slam", "Shield"]` (R1: LO2-LO6; Alone fails on LO3's Arcane Blast, its LO1 half is green today) |

Expected:
- **C++ today:** green.
- **Rows today:** red where listed; the rest green.
- **After R1:** green on both.

No `expect_fail` sits on a step that is "nelze posoudit" by its premise. The premises (W2's class, the quest status before a walk
or a read, GM off, the AoE clear's deaths) are separate checks.

**Split across worlds:** yes. Each card is one file, run on a C++ world and on a rows world; map 0 is per world, so the runs share
nothing. **Within one world:**
- the two cauldron cards use different cauldrons and may run together; neither may run with another card at its cauldrons, and
  each spends its triggers for 8-10 min (CA9): a rerun on the same world waits 10 min;
- wp-focuser-arbington hops to Tower One for W2 and must not run while wp-watchtowers stands there with a torch;
- wp-focuser-dithers hops to the Felstone trigger for W2 with no "Target:" quest in the log; it must not run during
  wp-cauldrons-alliance's Felstone step (its AoE clear and the Lord);
- wp-lorik-fight's clear kills two Scarlet Paladins for 5+ min; nothing else plays Hearthglen.

**Cut into sub-cards:** the cauldrons are two cards by faction, two areas each; the towers stay one card, because the quest turns
COMPLETE only after all four; the two focuser cards are one per NPC and faction. Lorik is one fight.

### 5.1 Card spec

Build them with a generator `test-cases/Western-Plaguelands/wp_cards.py`, in the style of `test-cases/Thunder-Bluff/tb_cards.py`,
`test-cases/Loch-Modan/` and `test-cases/Blackrock-Spire/bs_cards.py` (`gps_probe`, the `.npc aiinfo` read waited for, the marks and
the `within` windows, the gossip reads).

Each card's `[card]`:
- `dungeon = "Western Plaguelands"`, `family = "wp"`, `suites = ["Western-Plaguelands"]`,
  `covers = ["modules/mod-zone-western-plaguelands/"]`;
- `depends` = `core:modules/mod-zone-western-plaguelands/`, the rows update `rows:<stamp of wp-rows>` (once R1 has its dated
  update), and `trt:crates/trt/`;
- the setup lists: the cauldron cards `[setup] quests_absent` = their two quests and the other faction's two of the same areas;
  wp-watchtowers `[5097]`; the focuser cards `[5237]` / `[5238]` and their faction's four "Target:" quests (the W2 hop stands at a
  cauldron);
- a header comment that names the C++ run (i1 / i2 / w2) and the rows run (i3 / w1), the world proof (W2), the `expect_fail`s with
  their defect, and the lead faction line;
- `trash`: `clear` for the cauldron cards, wp-watchtowers and wp-lorik-fight (by AoE, `trash_why` names the spawns of 1.1); `n/a`
  for the focuser cards (friendly camps).

Quotes cite the row ids. English text. No task ids in code comments.

Rules every card keeps:
- **Setup = the shortest legal way to the subject:** `.gm on`, `.god on`; the quest premises by `.quest status` and FALLBACK
  `.quest remove` of a leftover **before any hop near a cauldron** (a GM with a quest still triggers it, CA11); one hop to the
  subject, wait 8 s; `.gps` and the same-level premise (|dz| < 3, within 15 yd); the AoE clear with its deaths as a premise;
  `TargetByName` (a frame late, then re-read), then `.npc aiinfo` with the class as the W2 premise; `ClearTarget()` and `.gm off`.
  `forbid_err` from Setup.
- **GM off before every dialog read and every walk-in, and every wire `seen` window starts at least 2 s after `.gm off`.** A GM in
  GM mode is sent objects a player is not (`GameObject.cpp:1278-1284`), and the client drops them only at the next visibility pass
  (about 2 s).
- **A quest's server state is read by `.quest status <id>` ("Quest ID: N - [COMPLETE]", `Commands.cpp:4276`).** Never use
  `.quest complete` as a premise: it leaves spell-cast counters at 0. `.quest add` is the FALLBACK way in for every quest (4.1); the
  rewarded premise of the focuser cards is a played turn-in, and Clean's `.quest remove` puts the seat back to "not rewarded"
  (`Commands.cpp:4182-4185`).
- **The client is benilla.** These are assumptions, each marked unverified until a first run records it (lab point 2): the gossip
  texts, the option titles, the quest-log objective strings ("Tower One marked: 1/1"), the Lords' aggro lines, `MerchantFrame`,
  the loot and the item use. The judged reads are the option counts, `.quest status`, `GetItemCount`, and the wire
  `created` / `spell <id> by <entry>` / `attack start by` records.
- **A forbid needs a record inside its window.** A chat forbid with no chat line is "nelze posoudit", so every forbid window
  (CA6, CA8) carries a `.gps` probe of its own: the probe selects the player first (`TargetUnit('player')`, as `gps_probe` in
  `bs_cards.py`). Windows close on the step's end mark.
- **No `wait_for` on a line one mode may never produce.** The Lord's creation, the tower credit, the focuser cast and Lorik's spells
  never come on a rows world today, so they are read in fixed windows after a played act, never waited for.
- **Spots on open ground, cleared.** A level 60 pulls a hostile spawn from about 23 yd, and a spawn near a walk leg's end pulls
  within 5 yd. Every hostile spot is cleared by `.aoedamage` under GM first; the walk legs end on cleared ground. The cauldron start
  spots (70 yd out) were picked as the points with the fewest faction-21 spawns within 30 yd (5.1 per card; lab point 5 checks the
  ground). No card needs line of sight for a Charge.
- **Rows timing.** A rows spell-list or event tick is 1.25-1.35 s, so every rows window is 1.5 s wider at its end than the C++ one.
- **No escort here.** The module has none, so the "a C++ escort gated on no target stalls in a fight" lesson does not apply.
- **Played where a player can:** the walk-ins by `walk_to` legs, the dialogs by `{ click = <guid> }` and `SelectGossipOption(n)`,
  the turn-ins by the quest window, the fights by `AttackTarget()`, Pali's Holy Light by `CastSpellByName`. The GM shortcuts are
  named FALLBACK each time.
- **Every window hangs on a mark set by the act and ends inside its step.** Lua clocks are cleared per step, and each step has its
  own premise.
- Do not run between 02:00 and 03:00 (event 152's console errors redden `forbid_err`).

Per card:

- **wp-cauldrons-alliance** (Felstone trigger 45420, Writhing trigger 45422). Lead faction: One (Alliance). 5216 and 5222 are
  MacDonnell's Alliance quests.
  - **Setup.** Quest premises: 5216, 5222, 5229, 5233 "[NONE]" (FALLBACK `.quest remove`). `.go xyz 1726.79 -1179 59.34` (the
    Felstone trigger). FALLBACK clear `.aoedamage 12000 45`; premise: the undead deaths in the combat log within 2 s, and the
    trigger still answers (it is immune, lab point 1). `TargetByName("The Scourge Cauldron")`, `.npc aiinfo` (W2). Hop to the start
    spot `.go xyz 1662.1 -1152.2` (70 yd west, no hostile within 30 yd; `setup_reason`: the walk-in is the subject) and
    `.aoedamage 12000 30` there. `.gm off`, wait 2 s.
  - **Without.** No quest in the log. Walk 70 -> 50 -> 25 yd: `walk_to [1680.6, -1159.9]`, `walk_to [1703.7, -1169.4]` (marks
    w1, w2). CA6: forbid `created 11075` w1..w2+4, with a `.gps` probe inside. Walk back to the start spot.
  - **Felstone.** FALLBACK `.quest add 5216` at the start spot (70 yd out; a GM-level command, GM mode stays off). Premise
    `.quest status 5216` "[INCOMPLETE]". Walk the same legs (mark w). CA1 / CA10: wire `created 11075` in w..w2+6 (mark l); the
    `.gps` distance to 1726.79 -1179 at l is recorded (expected 40-55 yd).
  - **Again.** Walk back out to 70 yd and in again (mark w'). CA8: forbid a second `created 11075` w'..w'+30, with a `.gps` probe.
  - **Key.** One walks to the Lord and fights him (`AttackTarget()`, a `{ melee = true }` hold); the Lord's death (mark x); the
    corpse looted (lab point 7; FALLBACK `.additem 13194` named as such). Premise `GetItemCount(13186)` 1 (the bottle; FALLBACK
    `.additem 13186`). CA14: `.quest status 5216` "[COMPLETE]" x..x+5 after the loot.
  - **Haunt.** `.gm on`; quest premise 5222 "[NONE]"; `.go xyz 1474.86 -1867.65 58.62` (the Writhing trigger), `.aoedamage 12000 45`,
    `.npc aiinfo`; start spot `.go xyz 1484.6 -1798.3` (70 yd north, a line clear of objects), `.aoedamage 12000 30`; `.gm off`, wait 2 s;
    FALLBACK `.quest add 5222`; walk `[1481.8, -1818.1]`, `[1479.0, -1837.9]`, `[1478.3, -1842.9]` (mark w). CA2: wire `created 11076` w..w2+6. The Lord
    is left to his 10 min despawn.
  - **Clean.** `.gm on`. FALLBACK `.quest remove 5216` and `5222`, `.additem 13194 -1`, `.additem 13186 -1`, `.additem 13188 -1`;
    the four quests "[NONE]".
- **wp-cauldrons-horde** (Dalson's trigger 45421, Gahrron's trigger 45419). Lead faction: Orko (Horde). 5231 and 5235 are
  Vandis's Horde quests. The same steps as the Alliance card:
  - Dalson's: `.go xyz 1867.25 -1563.51 59.46`, start spot `.go xyz 1867.2 -1493.5` (70 yd north; two hostiles within 30 yd before
    the clear), legs `[1867.2, -1513.5]`, `[1867.2, -1538.5]`; quest 5231; CA3: `created 11077`; Key: 13195, bottle 13187.
  - Gahrron's: `.go xyz 1680.6 -2282.77 59.17`, start spot `.go xyz 1690.9 -2213.5` (70 yd north, a line clear of objects), legs `[1688.0, -2233.3]`,
    `[1685.0, -2253.1]`, `[1684.3, -2258.0]`; quest 5235; CA4: `created 11078` (Soulwrath, level 58, wanders: `movement_type` 1).
  - Quest premises: 5219, 5225, 5231, 5235 "[NONE]".
- **wp-watchtowers** (Tower One 45429 to Four 45426). Lead faction: One (Alliance). 5097 is Valorfist's Alliance quest.
  - **Setup.** Premise 5097 "[NONE]". `.go xyz 1309.5 -1311.8` (the torch spot of Tower One: 8 yd from the tower unit, 8 yd from the
    focus 176094). `.aoedamage 12000 30` (the Skeletal Warlord 10031 hp, the Executioners); premise: their deaths, the tower still
    answers. `TargetByName("Andorhal Tower One")`, `.npc aiinfo` (W2). FALLBACK `.quest add 5097`; "[INCOMPLETE]";
    `GetItemCount(12815)` 1 (FALLBACK `.additem 12815`). `.gm off`, wait 2 s.
  - **Untorched.** No torch within 25 yd (premise read under GM before `.gm off`, lab point 3). Walk 12 yd past the tower and back
    (mark u). AT5: "Tower One marked: 0/1" and `.quest status 5097` "[INCOMPLETE]" at u+3.
  - **One.** Face the tower (trt face) and use the torch (played item use, lab point 8; FALLBACK `.cast 17016`), mark c; the cast
    takes its cast time. Then step 3 yd (`walk_to`), mark t. AT1: "Tower One marked: 1/1" t..t+4.
  - **Two / Three / Four.** `.gm on`, hop to the next torch spot (`.go xyz 1474.6 -1409.1`, `1555.7 -1479.3`, `1320.9 -1588.9`), clear
    `.aoedamage 12000 30`, `.gm off`, wait 2 s, torch, step (AT2-AT4). AT9: "[INCOMPLETE]" after Three; "[COMPLETE]" t4..t4+4 after
    Four.
  - **Clean.** FALLBACK `.quest remove 5097`, `.additem 12815 -1`; "[NONE]". The torches burn out by themselves.
- **wp-focuser-arbington** (Arbington 45242; Tower One 45429 for W2). Lead faction: One (Alliance). Arbington is Stormwind's, and
  5237 is turned in at Valorfist.
  - **Setup.** Quest premises: 5237 read, 13370 count 0 (FALLBACK `.additem 13370 -1`). `.go creature 45429` (Tower One),
    `.npc aiinfo` (W2; `setup_reason`: Arbington has no `GetAI`, his class is the same on both worlds). `.go creature 45242`; the
    same-level premise. `.gm off`, wait 2 s.
  - **Without.** Premise "Rewarded: No" (a seat a crash left rewarded makes this step "nelze posoudit"; Clean puts it back). Click
    Arbington (mark k). GO1: `GossipFrame` shown k..k+2, `GetNumGossipOptions()` 1, "sixteen-five a year". `CloseGossip()`.
  - **Reward.** FALLBACK `.quest add 5237`; "[COMPLETE]" (no objective). Click Valorfist (45239, 7.6 yd) and turn 5237 in through
    the quest window (lab point 2). Premise "Rewarded: Yes".
  - **Options.** Click Arbington. GO2: 5 options, "get to work on those cauldrons". `SelectGossipOption(2)` (Felstone). GO3:
    "osseous agitators", 1 option.
  - **Focuser.** `SelectGossipOption(1)` (mark s). GO7: `GossipFrame` hidden by s+1; wire `spell 17529 by 11056` s..s+4;
    `GetItemCount(13370)` 1 by s+5.
  - **Clean.** `.gm on`. FALLBACK `.quest remove 5237` (status NONE, not rewarded), `.additem 13370 -1`, `.additem 15799 -1`.
- **wp-focuser-dithers** (Dithers 28415; the Felstone trigger 45420 for W2). Lead faction: Orko (Horde). Dithers is the
  Undercity's, and 5238 is turned in at Derrington.
  - **Setup.** Quest premises: 5238 read; 5229, 5231, 5233, 5235 "[NONE]" (the W2 hop stands at a cauldron); 13370 count 0.
    `.go xyz 1726.79 -1179 59.34`, `.npc aiinfo` of the trigger (W2; `setup_reason` as above). The Felstone undead pull nobody under
    GM; no clear is needed for a read. `.go creature 28415`; the same-level premise. `.gm off`, wait 2 s.
  - **Without.** "Rewarded: No". Click Dithers. GO1: 1 option, "get to work on those cauldrons" (his default text is 6525 too).
  - **Reward.** FALLBACK `.quest add 5238`; click Derrington (28421, 11 yd) and turn it in. "Rewarded: Yes".
  - **Options.** Click Dithers: GO2 (5 options). Option 2: GO3 "osseous agitators". `CloseGossip()`, click again, option 3: GO4
    "somatic intensifiers". Again, option 4: GO5 "somatic intensifiers" (the same words, data note). Again, option 5: GO6
    "ectoplasmic resonators".
  - **Focuser.** From GO6's window, `SelectGossipOption(1)` (mark s). GO7 as in the Arbington card, `by 11057`.
  - **Again.** Click, option 2, the focuser option (mark r). GO8: `spell 17529 by 11057` r..r+4; `GetItemCount(13370)` still 1 at
    r+5.
  - **Vendor.** Click, `SelectGossipOption(1)` (mark v). GO9: `MerchantFrame` shown v..v+2. `CloseMerchant()`.
  - **Clean.** `.gm on`. FALLBACK `.quest remove 5238`, `.additem 13370 -1`, `.additem 15799 -1`.
- **wp-lorik-fight** (Lorik 48616). Lead faction: Pali (Alliance). The Scarlets are hostile to both factions; Pali has the cast
  LO4 needs.
  - **Setup.** `.go creature 48595` (the two Scarlet Paladins, `setup_reason`: the clear must not touch Lorik). Premise: Lorik more
    than 12 yd away (`.gps` against his live spot; else wait for his loop). FALLBACK clear `.aoedamage 8000 8`; premise: two
    Scarlet Paladin deaths. `.go creature 48616` (his live spot); the same-level premise. `TargetByName("High Protector Lorik")`,
    `.npc aiinfo` (W2). Premise: his health full (`UnitHealth("target")` 100).
  - **Aura.** Still under GM (he cannot fight a GM). With Lorik selected, `.unaura 8990` (mark u). LO2: wire `spell 8990 by 1846`
    u..u+2 (rows +1.5).
  - **Alone.** `ClearTarget()`, `.gm off` (mark g); Pali stands 10 yd from him and does not swing, so his health stays full. LO1:
    `attack start by 1846 on` Pali g..g+6 (mark a); his melee on Pali. LO3: `spell 10833 by 1846` a+6..a+9.5, and again at the
    first cast + 10..12 (+1.5 on rows). After the knockback Pali walks back to him (`walk_to` his live spot) without swinging, and a
    `{ melee = true }` hold keeps her facing him through the long wait.
  - **Slam.** Pali casts Holy Light on herself (mark h). LO4: `spell 15655 by 1846` h..h+2.5.
  - **Shield.** FALLBACK `.damage 7300` with Lorik selected (mark d; from full health he is left 1000 / 8300, 12 %). LO6:
    `spell 13874 by 1846` d..d+2.5. LO5: `start 15493 by 1846` d+1..d+6.
  - **Clean.** `.gm on`; Pali hops 60 yd off (FALLBACK). Wire: Lorik leaves combat within 15 s; `.npc info` shows him full. The
    Paladins come back by themselves.

## 6. Open checks (the lab, read-only)

Nine points: eight SELECT groups and one log read. Run each on the world DB of i2 (C++) and i3 (rows), and on w1 / w2 if they are
to run these cards. Answer per world in the port notes, then add a section 9.x here. Points 2,
3 and 8 decide whether a world can run the cards at all.

1. The module's units as each world has them (W2, 1.1):
   ```sql
   SELECT `entry`, `name`, `level_min`, `health_max`, `faction`, `npc_flags`, `unit_flags`, `gossip_menu_id`, `spell_list_id`, `detection_range`, `auras`, `ai_name`, `script_name`, `flags_extra` FROM `creature_template` WHERE `entry` IN (1846, 10902, 10903, 10904, 10905, 11056, 11057, 11075, 11076, 11077, 11078, 11152);
   ```
   Expected: as `w0510` in Sources; every `ai_name` '' except the Lords' `EventAI`; 11056 / 11057 `gossip_menu_id` 0.
2. The spawns (1.2, the cards' hops):
   ```sql
   SELECT `guid`, `id`, `map`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecsmin`, `spawntimesecsmax`, `wander_distance`, `movement_type`, `spawn_flags` FROM `creature` WHERE `id` IN (1846, 10902, 10903, 10904, 10905, 11056, 11057, 11152, 10837, 10838) OR `guid` IN (48595, 48448);
   SELECT `guid`, `id`, `position_x`, `position_y`, `position_z`, `spawntimesecsmin`, `state` FROM `gameobject` WHERE `id` IN (176361, 177289, 176393, 176392, 176094, 176095, 176096, 176097, 176093);
   ```
   Expected: as `cre` and `go`; no spawned 176093; `spawn_flags` without a random or dynamic respawn on the four triggers.
3. Nothing else scripts or rows the units (D1, D4, D6, D8), and the R1 block is free:
   ```sql
   SELECT `id`, `creature_id` FROM `creature_ai_events` WHERE `creature_id` IN (1846, 10902, 10903, 10904, 10905, 11056, 11057, 11152);
   SELECT `id` FROM `creature_ai_events` WHERE `id` BETWEEN 2800001 AND 2800099;
   SELECT `id` FROM `creature_ai_scripts` WHERE `id` BETWEEN 2800001 AND 2800099;
   SELECT `condition_entry` FROM `conditions` WHERE `condition_entry` BETWEEN 2800001 AND 2800099;
   SELECT `entry` FROM `gossip_menu` WHERE `entry` BETWEEN 2800001 AND 2800099;
   SELECT `id` FROM `gossip_scripts` WHERE `id` BETWEEN 2800001 AND 2800099;
   ```
   Expected: all empty (a world with R1 shows its rows instead).
4. The quests and the relations (4.1):
   ```sql
   SELECT `entry`, `Title`, `RequiredRaces`, `QuestLevel`, `PrevQuestId`, `SrcItemId`, `ReqItemId1`, `ReqItemId2`, `ReqCreatureOrGOId1`, `ReqCreatureOrGOId2`, `ReqCreatureOrGOId3`, `ReqCreatureOrGOId4`, `QuestFlags`, `StartScript`, `CompleteScript` FROM `quest_template` WHERE `entry` IN (5097, 5098, 5216, 5219, 5222, 5225, 5229, 5231, 5233, 5235, 5237, 5238);
   SELECT `id`, `quest` FROM `creature_questrelation` WHERE `quest` IN (5097, 5098, 5216, 5222, 5231, 5235, 5237, 5238);
   SELECT `id`, `quest` FROM `creature_involvedrelation` WHERE `quest` IN (5097, 5098, 5237, 5238);
   SELECT `id`, `quest` FROM `gameobject_involvedrelation` WHERE `quest` IN (5216, 5222, 5231, 5235);
   ```
   Expected: as `w0507`; 5237 / 5238 from and to 10838 / 10837; the "Target:" quests ended at their cauldron objects.
5. The texts and the gossip (GO1-GO6):
   ```sql
   SELECT `ID`, `BroadcastTextID0` FROM `npc_text` WHERE `ID` BETWEEN 3979 AND 3985;
   SELECT `guid`, `textid` FROM `npc_gossip` WHERE `guid` IN (28415, 45242);
   SELECT `entry`, `text_id`, `condition_id` FROM `gossip_menu` WHERE `entry` IN (3228, 3985) OR `text_id` BETWEEN 3979 AND 3985;
   ```
   Expected: 6525 / 6520 / 6521 / 6522 / 6523 / 6524 / 6525; (28415, 3979), (45242, 3984); menu 3228 (3984, 3985) and 3985 (4841).
6. The triggers' respawn after a summon (CA9, D2): on a C++ world where a cauldron card has run since the last start,
   ```sql
   SELECT `guid`, `respawn_time`, FROM_UNIXTIME(`respawn_time`) FROM `creature_respawn` WHERE `guid` IN (45419, 45420, 45421, 45422);
   ```
   read right after the run: a first summon after a load gives about 473 s from the summon, a second one 600 s (module defect 1).
   The table name is the world's own (it may live in the characters DB).
7. The loot and the items (CA14, GO7, GO8, AT):
   ```sql
   SELECT `entry`, `item`, `ChanceOrQuestChance` FROM `creature_loot_template` WHERE `entry` IN (11075, 11076, 11077, 11078) AND `item` BETWEEN 13194 AND 13197;
   SELECT `entry`, `name`, `class`, `max_count`, `stackable`, `spellid_1`, `spellcharges_1` FROM `item_template` WHERE `entry` IN (12815, 13186, 13194, 13370, 15799);
   ```
   Expected: -100 each; 13370 `max_count` 1; 12815 spell 17016, 5 charges.
8. The spells (LO, GO7, AT) and the factions (4.1):
   ```sql
   SELECT `entry`, `name`, `castingTimeIndex`, `durationIndex`, `rangeIndex`, `effect1`, `effectMiscValue1`, `requiresSpellFocus` FROM `spell_template` WHERE `entry` IN (8990, 10833, 13874, 15493, 15655, 17016, 17529);
   SELECT `id`, `our_mask`, `friendly_mask`, `hostile_mask` FROM `faction_template` WHERE `id` IN (12, 21, 35, 67, 68);
   ```
   Expected: 17016 focus 805, effect 50, misc 176093; 17529 effect 24 (create item); 12 = hostile 4, 68 = hostile 2, 67 / 21 =
   hostile 1, 35 = hostile 0.
9. The log read (W1): in each world's last startup log, the module line (`ldr:21` on a C++ world; `ldr:17` or no line on a rows
   world).

## 7. Notes for the first runs, lab questions

1. The AoE clears: does `.aoedamage` leave the triggers and towers alive (immune flags)? Read `.npc aiinfo` after each clear. If a
   trigger dies, the card must clear from a point 46+ yd off instead; record which.
2. Benilla's API: `GetGossipText()`, `GetNumGossipOptions()`, `SelectGossipOption(n)`, the quest window turn-in
   (`SelectGossipActiveQuest`, `CompleteQuest`, `GetQuestReward`), `GetQuestLogLeaderBoard`, `MerchantFrame`, `CastSpellByName`.
   Record the exact texts of 3980-3985, the option titles and the objective strings. Until then every text clause is unverified.
3. The torch: `.gobject near 25` under GM before and after each placement; the torch's lifetime (durationIndex 22). A leftover torch
   from another run must not stand at Tower One for Untorched.
4. The tower credit: does it come at the cast, or only after the 3 yd step (AT7)? Record the moment of the objective line.
5. The start spots: the four 70 yd spots are flat open ground? Record `.gps` z and any spawn the clear left; move a spot if needed
   and say why.
6. The trigger after a summon: what does `.npc aiinfo` answer with a dead trigger selected (or can it be selected at all)? If
   nothing, CA8's second read is the forbid alone.
7. The loot: can a card loot a corpse (the key is a quest drop)? If not, the Key step uses the named FALLBACK `.additem` and is
   recorded as not played.
8. The torch use: can a card use a bag item? If not, the FALLBACK `.cast 17016`; does `.cast` keep the spell focus test?
9. The wire record names: what does the wire log write when a summon appears (`created <entry>`?) and when Lorik starts a cast
   (`start <id> by <entry>`)? Fix the reads in `wp_cards.py` to the recorded format.
10. Lorik's loop: how far does he walk in the 2 min of the card? If he pulls a Scarlet Sentinel or Worker, add it to the clear.

## 8. Coverage check (Opus, 2026-11-14)

This is an independent inventory of the module (4 names, 344 + 22 lines of C++, the README and the conf) against the world rows on
fork/1181dev 8cec8323d. No row for any of the module's units exists.

### 8.1 Every row to its card

Read by the cards: W2; CA1-CA4, CA6, CA8, CA10, CA14; AT1-AT5, AT9; GO1-GO9; LO1-LO6.

No card:
- M: W1 (a log read, 6.9);
- E: CA5, CA7, CA9, CA11, CA13, AT6, AT7, AT8, AT10, GO10, LO7, LO8, LO10;
- U: W3, CA12, CA15, CA16, AT11, GO11, GO12, LO9, LO11.

### 8.2 Module defects and rows defects

Module defects, each fixed on a branch off fork/1181dev. None is expect-failed: no card step judges one.

1. **Low.** `wp:93-101`: `DoDie` sets the 600 s respawn delay **after** `DealDamage` has killed the trigger, and the respawn time is
   fixed at the death (`Creature.cpp:2140-2161`). On the first death after a load the trigger is back after its spawn's 473 s,
   while the Lord stays up to 600 s out of combat (more in combat), so a second quester can bring a second Lord. Fix: call
   `SetRespawnDelay(600)` before `DealDamage`. R1 does it in that order. Not carded (CA9, the lab’s read 6.6).
2. **Low.** `wp:103-146`: the trigger has no GM test and no distance or line-of-sight test. A GM in GM mode with a "Target:" quest
   summons the Lord, and any quester does so from 40-50 yd, through terrain. Fix: skip `IsGameMaster()` players; the reach is kept
   (it is the retail feel, and R1 copies it). DECISIONS 3. Not carded (CA11).
3. **Low.** `wp:165-172`: the tower credits every player whose notify reaches it while a torch stands within 20 yd, not only the
   torch's placer, and the placer only on his next move. Fix, if wanted: credit the caster of 17016 (a spell-hit or summon hook).
   DECISIONS 4. Not carded (AT7, AT8).
4. **Trivial.** `wp:69-72`: the focuser action casts with no reward check; only the menu gates it. Fix: test 5237 / 5238 again in
   the select. Not carded (GO12).
5. **Trivial.** `wp:108`: the second player-type test inside the first one's guard. Fix: drop it. Not carded.
6. **Doc.** `wp:1-12`: the header names only the cauldron quests, and the ContentData names `npc_myranda_hag` (not in the module)
   and omits the tower and Lorik. Fix: name the four scripts. Not carded.
7. **Doc.** `readme:15`: "the core gives the creatures their `ai_name`". Every `ai_name` is '' (`w0510`), so with the module off the
   triggers are dead, eight quests and 5097 / 5098 cannot be completed, and Lorik is melee only, until R1 exists. The README should
   say so and name R1's update once it lands. Not carded.

Rows defects:

- **R1** (high): D1, D4, D6, D7, D8. No rows exist. On a rows world no Cauldron Lord ever comes (the eight "Target:" quests are
  dead), no tower credits (5097 / 5098 are dead), Dithers and Arbington never offer the cauldron options or the focuser, and Lorik
  fights with melee alone. Fix: a rows wip package (`wip_updates/` per table) with ids from the free block **2800001-2800099**.
  The block was checked three ways: `git grep -E '\b28000[0-9][0-9]\b'` over `sql/`, `modules/` and `src/` on fork/1181dev
  8cec8323d (no hit); every id is below 16777215 (mediumint: `conditions.condition_entry`, `gossip_menu.entry`, `gossip_scripts.id`,
  `creature_ai_events.id`, `creature_ai_scripts.id`); no other SHEET's block overlaps it (`test-cases/**` here and on every fork
  `tc/` branch: no hit; the nearest are 1978001-1978099 and 3057001-3057099). The generator asserts the range. No row needs a
  SCRIPT_LOADED gate (1.8).
  - `creature_template`: `ai_name` 'EventAI' on 11152, 10902, 10903, 10904, 10905 and 1846 (`script_name` kept);
    `gossip_menu_id` 2800030 on 11056 and 2800031 on 11057.
  - `conditions`:
    - 2800001 = QUESTREWARDED 8, 5237; 2800002 = QUESTREWARDED 8, 5238; 2800003 = OR -2 (2800001, 2800002);
    - per cauldron, a QUESTTAKEN 9 pair with `value2` 1 (incomplete), their OR, the trigger's own area (AREAID 4 with
      `CONDITION_FLAG_SWAP_TARGETS` 0x2, so the source's area is asked, as `wp:110`), and the AND of both:
      Felstone 2800004 (5216), 2800005 (5229), 2800006 OR, 2800007 area 199, 2800008 AND;
      Dalson's 2800009 (5219), 2800010 (5231), 2800011 OR, 2800012 area 200, 2800013 AND;
      the Writhing Haunt 2800014 (5222), 2800015 (5233), 2800016 OR, 2800017 area 202, 2800018 AND;
      Gahrron's 2800019 (5225), 2800020 (5235), 2800021 OR, 2800022 area 201, 2800023 AND;
    - 2800024 = NEARBY_GAMEOBJECT 21, 176093, 20 yd, with `CONDITION_FLAG_SWAP_TARGETS` (around the tower, as `wp:168`);
    - 2800025 = Lorik's mana above 700, if the core has a condition for a creature's power (D11; else none).
  - `creature_ai_events` (each with its own `creature_ai_scripts` id, the same number):
    - 2800050-2800053, creature 11152: `EVENT_T_OOC_LOS` 10, param1 = `ULR_ANY` 0 | `ULF_NO_LOS` 0x100 | `ULF_PLAYERS_ONLY` 0x400,
      max range 100, repeat 1-1 s; `condition_id` 2800008 / 2800013 / 2800018 / 2800023. The script: `SET_RESPAWN_DELAY` 100, 600;
      `TEMP_SUMMON_CREATURE` 10, the area's Lord (11075 / 11077 / 11076 / 11078), x / y / z of that area's trigger spawn,
      `datalong2` 600000, `dataint4` 1 (`TEMPSUMMON_TIMED_OR_DEAD_DESPAWN`); `DEAL_DAMAGE` 48 on itself, 100 percent;
    - 2800054-2800057, creatures 10902-10905: `EVENT_T_OOC_LOS`, the same flags and range, repeat 1-1 s, `condition_id` 2800024.
      The script: `KILL_CREDIT` 8, `datalong` the tower's own entry, `datalong2` 0 (personal), the invoker the target;
    - 2800060-2800064, creature 1846:
      - 2800060 `EVENT_T_TIMER_IN_COMBAT` 0, initial 7-7 s, repeat 10-12 s: CAST 10833 on the victim;
      - 2800061 `EVENT_T_HP` 2, 15 % to 0 %, repeat 45 s: CAST 13874 on himself;
      - 2800062 `EVENT_T_HP` 2, 60 % to 0 %, repeat 2-6 s, `condition_id` 2800025 if it exists: CAST 15493 on himself;
      - 2800063 `EVENT_T_TARGET_CASTING` 13, repeat 9 s: CAST 15655 on the victim;
      - 2800064 `EVENT_T_MISSING_AURA` 27, 8990, 1 stack, repeat 1 s: CAST 8990 on himself, triggered (D9: in and out of combat);
  - `gossip_menu`:
    - 2800030 (Arbington) = text 3984, condition 0; and text 3985 under 2800003 (`wp:38`, `wp:40-41`);
    - 2800031 (Dithers) = text 3979, condition 0; and text 3985 under 2800003;
    - 2800032-2800035 = texts 3980 / 3981 / 3982 / 3983 (`wp:53-68`).
  - `gossip_menu_option`, in menus 2800030 and 2800031 alike:
    - 0: the vendor option ("I want to browse your goods.", `option_id` 3, npcflag 4), condition 0 (`wp:29-30`);
    - 1-4: the four "What does the ... Cauldron need?" titles (`wp:34-37`), `option_id` 1, npcflag 1, `action_menu_id`
      2800032-2800035, condition 2800003;
    - in each of 2800032-2800035, option 0: "Thanks, i need a Vitreous Focuser" (`wp:55`), `action_menu_id` -1 (close),
      `action_script_id` 2800040.
  - `gossip_scripts` 2800040: CAST_SPELL 15, `datalong` 17529, not triggered; the source the NPC and the target the player
    (`wp:71`), no swap flag.
  - Wip checks before the GO review: D9 (`MISSING_AURA` out of combat), D11 (a power condition), D14 (`TARGET_CASTING` reads the
    victim); whether `TEMP_SUMMON_CREATURE` with a set x / y / z or with 0 puts the Lord beside the trigger; whether
    `action_menu_id` -1 closes the window; whether menu 0's default vendor option is added on top of a template menu (then drop
    option 0); `rows_lint` before compile.
  - Proof: the six cards green on i3 / w1 with their R1 `expect_fail`s lifted, and still green on i1 / i2 / w2 with nothing doubled
    (1.8).

Data notes, no defect:
- text 3982 (the Writhing Haunt) is broadcast 6522, the same words as Dalson's 6521 (`bt`); the wiki's Writhing Haunt reagent is
  not checked here;
- base menu 3228 holds texts 3984 and 3985, the C++'s two texts, but no template uses it; R1 uses its own block instead;
- Lorik's `spell_id1-4` (13008, 10833, 15655, 13874) are read by neither world.

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | CA1-CA4 fall without the Lord's creation; CA6 / CA8 fall on a Lord where none may come (each forbid with a `.gps` record inside); CA14 falls without COMPLETE; AT1-AT4 / AT9 fall without the credit; AT5 falls on an early credit; GO1-GO9 fall on the wrong option count, a missing cast or a second item; LO1-LO6 fall on a missing or early cast |
| 2. GM-set vs played | played: the walk-ins, the Lord fights, the torch placements (if benilla can use an item), the clicks, the selects, the turn-ins, Lorik's pull, Pali's Holy Light. GM-set: the hops, the reads, `.quest add` / `.quest remove` (FALLBACK: the chains before them are not the module), the AoE clears, `.unaura`, the one `.damage`, the item cleanup |
| 3. places a player cannot reach | none: open fields, Andorhal's streets, the camps and Hearthglen are a player's normal ground |
| 4. which world | in the game: the subject's `.npc aiinfo` class (W2) in every Setup; d6 / rows pinned by `depends` |
| 5. shortcut kills | none of a subject: the Lords die in a played fight; Lorik is never killed; the undead and the two Scarlet Paladins are cleared by AoE as trash |
| 6. anchored windows | every window counts from a mark set by the act (`w`, `l`, `x`, `u`, `c`, `t`, `k`, `s`, `r`, `v`, `g`, `a`, `h`, `d`) and ends inside its step |
| 7. scaled | none |
| 8. what the cards do not see | the E and U rows (section 3); module defects 1-7; the Lord's look and the torch's flame (eyes, one shot per summon and per torch) |
| 9. console errors | `forbid_err` from Setup; no step expects an error line |
| 10. staleness | `depends` = `modules/mod-zone-western-plaguelands/`, the R1 update, `trt:crates/trt/` |
| 11. Setup does only its subject | one hop per subject (the focuser cards two, with `setup_reason`, for W2), the same-level premise, the world read, the quest premise; each AoE clear first, under GM |
| 12. the seat | One for the Alliance quests and Arbington, Orko for the Horde quests and Dithers, Pali for the Scarlet fight (4.1) |

## DECISIONS (for the reviewer; the default first)

1. R1's shape. **Default:** the package of 8.2: `EventAI` for the cauldron trigger, the towers and Lorik; gossip menus with
   conditions for Dithers and Arbington; no gate. Alternative: a spell list for Lorik. A spell list has no health or
   target-casting gate per slot (`CreatureAI.cpp:196-260`), so Divine Shield, Holy Light and Shield Slam could not be matched.
2. Module defect 1 (the respawn delay set after the death). **Default:** fix the C++ (the delay before the kill), and R1 does the
   same, so D2 closes. Alternative: keep the C++ and make R1 copy the 473 s first cycle (no row can copy "the first death after a
   load"), which leaves D2 open.
3. Module defect 2 (a GM summons a Lord). **Default:** record it only; every card keeps the quests out of a GM's log near a
   cauldron. Alternative: add an `IsGameMaster()` skip to the C++ and `ULF_SKIP_UNATTACKABLE`-like handling to R1 (the core has no
   GM flag for `OOC_LOS`, so the rows would need a condition).
4. Module defect 3 and D5 (the tower credit to bystanders, one per second on the rows). **Default:** record and accept: the cards
   play one seat. Alternative: credit the torch's caster from the spell, in both modes.
5. The Key steps (CA14). **Default:** play the Lord's fight and the loot on both cauldron cards, so the eight quests are proven
   completable end to end. Alternative: stop at the summon (CA1-CA4) and leave the key to the core.
6. D10 (Lorik's shared 1 s cooldown and 2 s first delay). **Default:** accept; the windows of LO4-LO6 hold both. Alternative: an
   EventAI phase trick for a shared cooldown, which no other sheet uses.
7. D11 (Holy Light's 700-mana gate). **Default:** use a creature-power condition if the wip check finds one; else drop the gate in
   R1 and accept the D (LO8 is E). Alternative: an `EVENT_T_MANA` event that disables the heal below 28 % mana.

## Counts

53 mechanic rows: M 31, E 13, U 9. 30 of the 31 M are read by the cards (W2 as the world proof); W1 has none (a log read).

| Class | Rows |
|---|---|
| M (31) | W1, W2, CA1-CA4, CA6, CA8, CA10, CA14, AT1-AT5, AT9, GO1-GO9, LO1-LO6 |
| E (13) | CA5, CA7, CA9, CA11, CA13, AT6, AT7, AT8, AT10, GO10, LO7, LO8, LO10 |
| U (9) | W3, CA12, CA15, CA16, AT11, GO11, GO12, LO9, LO11 |

D: 14:

| Class | Count | D |
|---|---|---|
| rows wrong | 5 | D1, D4, D6, D7, D8 |
| module wrong | 1 | D2 |
| accepted | 2 | D5, D10 |
| open | 2 | D9, D11 |
| equal on both | 4 | D3, D12, D13, D14 |

Module defects: 7 items: low 3 (items 1-3), trivial 2 (items 4, 5), doc 2 (items 6, 7). Rows defects: R1 (high, a rows wip
package, ids 2800001-2800099).

Old cards: none of the module's; the number hits and the Scholomance cards are kept untouched.

New cards: 6:

| Folder | Card | Lead |
|---|---|---|
| `Cauldrons-Alliance` | wp-cauldrons-alliance | One (Alliance) |
| `Cauldrons-Horde` | wp-cauldrons-horde | Orko (Horde) |
| `Watchtowers` | wp-watchtowers | One (Alliance) |
| `Focuser-Arbington` | wp-focuser-arbington | One (Alliance) |
| `Focuser-Dithers` | wp-focuser-dithers | Orko (Horde) |
| `High-Protector-Lorik` | wp-lorik-fight | Pali (Alliance) |
