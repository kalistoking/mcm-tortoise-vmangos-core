# Undercity (map 0, zone 1497): the audit sheet

Opus 5.5, 2026-11-11 (EPIC10 zone sheet). Same structure as `test-cases/Thunder-Bluff/SHEET.md`, `test-cases/Teldrassil/SHEET.md`
and `test-cases/Balor/SHEET.md`. the owner’s rule of 2026-11-02: a zone is done like a dungeon, by its module and not by the
flat cards; measure the C++ first, then make the rows identical (rows that differ from the C++ are a rows defect unless the C++ is
proven wrong, A16). Row ids (SY3, GO3 ...) are cited in the quotes of the cards to be generated; D-numbers are the parity
differences of section 1.6.

It covers the whole module `modules/mod-zone-undercity`: **one** registered name (`uc:209-219`).
- `npc_lady_sylvanas_windrunner` for Lady Sylvanas Windrunner 10181, the Banshee Queen, has three hooks:
  - a combat AI `boss_sylvanasAI` with five spells (Summon Skeleton, Fade, Black Arrow, Multi-Shot, Shoot), a 5 s pause after
    Fade, and an area check;
  - a gossip hello that offers a Revantusk message option while quest 80800 is incomplete and the player holds item 83020 but not
    83024, and then the quest menu;
  - a gossip select that plays a 14 s scene (five lines said to that player, emotes, flags) and swaps 83020 for 83024.

The sheet also covers the base data the script leans on: her template and her one spawn, her quests and their relations, the five
spells and the Skeleton 6412 they summon, the items 83020 / 83024, the guard call of her `SUMMON_GUARD` flag, and the units that
stand near her (Varimathras 17.5 yd off).

**Count:** 31 mechanic rows: M 15, E 7, U 9 (14 M read by the two new cards; W1 is a log read for the lab).
**Cards: 2** new (`uc-` prefix, none exist): uc-sylvanas-gossip, uc-sylvanas-fight. No old card touches the module.
**Rows: none exist.** On a rows world Sylvanas is an `AggressorAI` (`ai_name` '', not `NO_AGGRO`): plain melee, no spell, no
pause; her gossip window is the core's (default text and her quests), which is what the C++ shows today too.

**The Revantusk branch is dead on both worlds:** quest 80800 is not in any `quest_template` (base or update), so `uc:164` is
never true. The cards measure that absence; R1 ports the branch anyway (DECISIONS 2).

**D: 12** (rows wrong 2, accepted 2, open 2, equal on both 6). **Module defects: 11 items** (medium 2, low 5, trivial 3, doc 1;
item 1 is in the core). **Rows defects: 1** (R1, high: the combat AI and the dead branch; a rows wip package specified in 8.2, free
id block **1018101-1018199**).

**Lead faction (4.1):**
- uc-sylvanas-gossip plays **Orko** (Horde: she is the Forsaken's queen, faction 118, friendly to the Horde only; her quests are
  Horde).
- uc-sylvanas-fight plays **One** alone (Alliance). The content is an attack on the Forsaken's leader: faction 118 is hostile to
  the Alliance only, so no Horde seat can start that fight.

Research only: no run, no MySQL, no lab, no trt.exe. Live-only facts are open checks in section 6; lab questions in section 7.

Sources:

- **C++** = `modules/mod-zone-undercity/` on fork/1181dev **20055beb9**, read by `git show`. This worktree is tc/uc-sheet off fork
  tc/cards-new-way b892a9bfe. The module's last change is bfc12d0a1 (history: 818b3861f the first upload, 795198132 the module
  split). 272 lines in all:
  - `uc` = `src/undercity.cpp` (221), namespace `mod_zone_undercity` (`uc:29`):
    - header `uc:17-25`;
    - spell enum `uc:37-45`: Summon Skeleton 20464, Fade 20672, Black Arrow 20733, Multi-Shot 20735, Shoot 20463; the note "TODO :
      TIMERS TO CHECK" at `uc:47-49`;
    - `boss_sylvanasAI : public ScriptedAI` `uc:51-149`:
      - `Reset` `uc:59-67`: Summon Skeleton 25000, Fade 50000, the faded timer 0, Black Arrow 15000, Multi-Shot 10000, Shoot 10000;
      - `UpdateAI` `uc:69-140`:
        - while the faded timer runs, it returns at once: no cast, no melee. When it runs out it calls
          `GetMotionMaster()->Clear()` (`uc:71-80`);
        - no victim, no work (`uc:82-83`). Then, in order:
        - Summon Skeleton on herself, again 25 s after a cast that is OK (`uc:85-91`);
        - Fade on herself (`uc:93-106`). On `CAST_OK`: `MoveFollow(victim, 30.0f, GetAngle(victim))`, Fade again in 50 s, the Black
          Arrow, Multi-Shot and Shoot timers set to 0, the faded timer 5000;
        - Black Arrow on `SelectAttackingTarget(ATTACKING_TARGET_RANDOM, 0)`, again after 15 s (`uc:108-117`);
        - Multi-Shot on a random attacker the same way, again after 10 s (`uc:119-128`);
        - Shoot on the victim, again after 10 s (`uc:130-136`);
        - every timer is reset on `CAST_OK` only; any other result leaves it expired, so the check runs again on every update;
        - melee (`uc:138`) and `EnterEvadeIfOutOfCombatArea(uiDiff)` (`uc:139`);
    - `GetAI_boss_sylvanas` `uc:151-154`; `DoAfterTime` `uc:156-160`: adds a `LambdaBasicEvent` to the **player's** `m_Events`;
    - `GossipHello_npc_lady_sylvanas_windrunner` `uc:162-172`:
      - with `GetQuestStatus(80800) == QUEST_STATUS_INCOMPLETE`, `HasItemCount(83020, 1)` and not `HasItemCount(83024, 1)` it adds
        "Lady Sylvanas, the Revantusk Tribe have sent me with this message." (action `GOSSIP_ACTION_INFO_DEF + 1`, `uc:164-165`);
      - if she is a quest giver, `PrepareQuestMenu` (`uc:167-168`);
      - `SEND_GOSSIP_MENU(GetGossipTextId(pCreature))` (`uc:170`); returns true;
    - `GossipSelect_npc_lady_sylvanas_windrunner` `uc:174-207`. On that action:
      - she gets `UNIT_FLAG_NOT_SELECTABLE | UNIT_FLAG_SPAWNING | UNIT_FLAG_IMMUNE_TO_NPC` (`uc:178`);
      - `MonsterSayToPlayer` "What manner of buffoonery is this?" (`uc:179`);
      - 83020 is destroyed and the inventory saved (`uc:180-184`);
      - four lambdas on the player's events capture the raw `player` and `c` pointers:
        - 3 s: "The Forest Trolls were my greatest enemy in life and although I?ve long left that life behind I am still
          bitter." with `EMOTE_ONESHOT_TALK` (`uc:185-188`). The `?` is the bytes EF BF BD (U+FFFD) in the source (`uc:186`);
        - 7 s: "You do not understand how brutish, savage and stupid these mongrels are." with `EMOTE_ONESHOT_NO` (`uc:189-192`);
        - 11 s: "I will not stand for this, no Forest Troll filth shall step in my home." with `EMOTE_ONESHOT_NO` (`uc:193-196`);
        - 14 s: "Now leave." with `EMOTE_ONESHOT_TALK`, `player->AddItem(83024, 1)`, and only `NOT_SELECTABLE | SPAWNING` removed,
          so `IMMUNE_TO_NPC` stays (`uc:197-203`);
      - `CLOSE_GOSSIP_MENU`; it returns true for every action (`uc:205-206`);
    - `AddSC_undercity` `uc:209-219`: "npc_lady_sylvanas_windrunner" with `pGossipHello`, `pGossipSelect` and `GetAI`.
  - `ldr` = `src/mod_zone_undercity_loader.cpp` (22): the conf `mod-zone-undercity.Enable`, default true. It logs one of two lines:
    - "[mod-zone-undercity] disabled by mod-zone-undercity.Enable -- no script registered";
    - "[mod-zone-undercity] Undercity's scripts registered from the module".
  - `conf` = `conf/mod-zone-undercity.conf.dist` (12, `Enable = 1`).
  - `readme` = `README.md` (17): "the core gives the creatures their `ai_name`". Her `ai_name` is '' (module defect 11).
- **Core** on fork/1181dev 20055beb9, read by `git show`:
  - `ScriptedAI.cpp`:
    - `:77-86`, the base `UpdateAI`, the only `ScriptedAI` path that runs a spell list; her override never calls it;
    - `:285-292`, the enum `NPC_SYLVANAS` 10181, `NPC_VARIMATHRAS` 2425;
    - `:294-342`, `EnterEvadeIfOutOfCombatArea`, every 2.5 s with a victim. `fX, fY, fZ` are her **own** current position
      (`:307-309`), and the case `NPC_SYLVANAS` / `NPC_VARIMATHRAS` returns false while `GetDistance(fX, fY, fZ) < 120.0f`
      (`:331-335`): a distance to herself, always 0. The check never evades her and never logs (module defect 1);
  - `CreatureAISelector.cpp:44-46` (the script's `GetAI` wins over `ai_name`); `AggressorAI.cpp` (melee and a spell list);
  - `CreatureAI.cpp:51-126` (`CanCastSpell`: a lost-control state gives `CAST_FAIL_STATE`; `rangeIndex` 1 Self Only returns
    `CAST_OK` before any range or sight check; otherwise the max range, and the min range gives `CAST_FAIL_TOO_CLOSE`),
    `:128-170` (`DoCastSpellIfCan`: `CAST_FAIL_IS_CASTING` while a non-melee spell is cast);
  - `Spell.cpp:7096-7110` (`CheckRange`: Self Only is OK at any range), `:3703-3710` (an instant spell is cast at once);
  - `MotionMaster.cpp:438-455` (`MoveFollow` returns without moving under `UNIT_STAT_LOST_CONTROL`, which holds `FLEEING`,
    `UnitDefines.h:376`), `:212-237` (`DirectClean`); `MotionMaster.h:112` (`Clear(bool reset = true, bool all = false)`);
  - `Unit.cpp:9747-9860` (`SetFeared`: the apply stops the cast and the target and starts `MoveFeared`; the remove gives a creature
    back its chase of the top threat);
  - `Creature.cpp:2386-2392` (`IsImmuneToSpellEffect` applies `mechanic_immune_mask` only when the spell is not cast on self, so
    Fade's own fear lands), `:2721-2743` (`IsOutOfThreatArea`, the core's leash from the combat start position), `:3558-3559`
    (the guard call at combat start for `SUMMON_GUARD`), `:3798-3803` (`CallNearestGuard`: the nearest friendly guard in 50 yd);
  - `GuardMgr.cpp`: `AREA_UNDERCITY` 1497 (`:99`), `NPC_DEATHGUARD_ELITE` 7980 (`:155`), the Undercity entry
    `AreaGuardInfo(NPC_NONE, NPC_DEATHGUARD_ELITE)` (`:198`), the 10 s cooldown (`:27`), faction 118 to `TEXT_GUARD_UNDEAD` 4484
    "Intruders! Attack the intruders!" (`:121`, `:379-386`), `SummonGuard` `:413-450`: a hardcore enemy gets nothing; an area that
    is not listed gets `CallNearestGuard`; a listed area with a charge left says the text and summons the guard 5 yd off for
    2 min (`TEMPSUMMON_TIMED_OR_DEAD_DESPAWN`), which attacks the enemy;
  - `Player.cpp`: `:14045-14235` (`PrepareGossipMenu`: menu 0's defaults when the template has no menu; **a GM skips the
    conditions**), `:14236-14280` (`SendPreparedGossip`), `:14406-14415` (`GetGossipTextId`: `npc_gossip` by guid, else
    `DEFAULT_GOSSIP_MESSAGE` 0xffffff, `GossipDef.h:33`), `:14452` (`PrepareQuestMenu`), `:15886-15895` (`GetQuestStatus`: NONE
    for an unknown quest), `:17839+` (`_LoadQuestStatus` skips a quest with no template), `:24083-24105` (`AddItem`: with no room,
    "You don't have any space in your bags." and no item);
  - `Object.cpp:3239-3248` (`MonsterSayToPlayer`: `CHAT_MSG_MONSTER_SAY`, `LANG_UNIVERSAL`, to that player only);
    `EventProcessor.h:73-89` (`LambdaBasicEvent`);
  - `Commands/Commands.cpp`: `:4110-4127` (`.quest add` with an unknown quest: "Quest %u not found.", string 471,
    `tw_world_mangos_string.sql:47`), `:4228-4250` (`.quest status`, the same reply), `:4276` (the status format),
    `:2954-2985` (`.aoedamage`), `:10715-10750` (`.npc aiinfo`);
  - `UnitDefines.h:404-430` (unit flags: `SPAWNING` 0x2, `IMMUNE_TO_NPC` 0x200, `PVP` 0x1000, `NOT_SELECTABLE` 0x02000000);
  - `ScriptMgr.h`: TALK 0 (`datalong` the chat type, `dataint` a broadcast text, `:79-82`), EMOTE 1, MODIFY_FLAGS 4, CAST_SPELL
    15 (`:144-148`), CREATE_ITEM 17, REMOVE_ITEM 40, SET_COMBAT_MOVEMENT 43, COMBAT_HOLD 106 (EventAI only: `datalong` 1 hold,
    0 release; `datalong2` 0x1 pauses the EventAI timers, 0x2 keeps the target; `:456-466`); `TARGET_T_HOSTILE` 1 (`:2269`);
    `Conditions.h`: AND -1, ITEM 2, QUESTTAKEN 9, and the reverse-result flag (NOT -3 is deprecated).
- **World** (`sql/` on fork/1181dev 20055beb9, read as files):
  - `w0510` = `database_updates/world/20260510092659_world.sql` (creature_template, REPLACE; no later update, d6 or wip file
    touches 10181, 80800, 83020 or 83024):
    - Lady Sylvanas Windrunner **10181** 'Banshee Queen' (`w0510:8436`; base copy `tw_world_creature_template.sql:118`): level
      63, 799500 hp, 52400 mana, faction **118**, **`npc_flags` 3** (gossip and quest giver), **`gossip_menu_id` 0**, detection
      20 yd, call for help 5 yd, leash 0, rank 3, damage 1489-1610, ranged damage 220.81-320.77, `unit_flags` 36928 (0x8000 |
      PVP 0x1000 | 0x40), racial leader, equipment 10181, `mechanic_immune_mask` 2764783451 (fear immune), `flags_extra` 2654216
      (`LARGE_AOI` 0x200000 | PVP 0x80000 | `CHASE_GEN_NO_BACKING` 0x8000 | `SUMMON_GUARD` 0x8), `ai_name` '', `spell_list_id` 0,
      `script_name` 'npc_lady_sylvanas_windrunner';
    - Varimathras **2425** (`w0510:4031`): level 62, 518000 hp, faction 68, `npc_flags` 3, `EventAI`, spell list 24250,
      detection 20 yd, `flags_extra` 557064 (`SUMMON_GUARD`), respawn 86400 s;
    - Skeleton **6412** (`w0510:7008`): level 24-25, 832 hp, faction 21, `ai_name` '';
    - Deathguard Elite **7980** (`w0510:7669`): level 55, faction 71;
    - Royal Dreadguard 13839: level 60, 10072 hp, faction 71, `EventAI`, spell list 138390, detection 20 yd.
  - `ceq` = `base/tw_world_creature_equip_template.sql:41`: 10181 = 2179, 0, 14118 (a ranged weapon for Shoot).
  - `cre` = `base/tw_world_creature.sql:60`:
    - Sylvanas: guid **32039**, map 0, 1290.41 316.247 -57.2376, o 1.309, respawn 86400 s, still. No `npc_gossip` row for 32039,
      no `creature_ai_events` and no `creature_spells` for 10181;
    - round her (no later update touches these spawns):

      | Unit | Distance | Facts |
      |---|---|---|
      | Waypoint 20101, guid 1243060 | 8.8 yd | event 130 |
      | Sharlindra 2227, guid 32049 | 13.5 yd, dz -2.8 | faction 68, `NO_AGGRO` |
      | Kwee Q. Peddlefeet 16075, guid 2360 | 16.9 yd | event 115 |
      | **Varimathras 2425, guid 31901** | **17.5 yd**, 1287.77 333.508 -59.9998 (north of her) | see `w0510` |
      | Lake Frenzy 6033 | 23.8 yd, 45 yd higher | |
      | Kwee, guid 3490 | 29.8 yd | event 8 |
      | Sir Malory Wheeler 15007, guid 32068 | 32.6 yd | |
      | Emissaries 14990, 15105, 15106, 20122, 20123 | 37-43 yd | events 18 / 19 / 20 |
      | Horde Warbringer 15350, guid 32075 | 39.1 yd | |
      | **Royal Dreadguards 13839** | 41958 at 41.8, 33824 at 42.7 (1306.3 276.605), 28483 at 48.8, 41959 at 51.6, 41965 at 55.5, 38304 at 55.8 yd | z -63.6 |
      | Battlemasters 347, 2804 | 45-46 yd | |
  - `rel` = `database_updates/world/20260507184157_world.sql` (a drop and full re-insert of the relations): she ends 41841 and
    80727 (`rel:2689-2690`) and gives 5961 and 80728 (`rel:8818-8819`).
  - `w0507` = `database_updates/world/20260507165648_world.sql` (quest_template):
    - 5961 "The Champion of the Banshee Queen" (`w0507:3646`): Horde (434), level 54 / 56, flags 8, no prev;
    - 80727 "Dark Temper for a Dark Lady" (`w0507:7074`): level 60, source and required item 53013, prev 0;
    - 80728 "The Future Looks Grim" (`w0507:7075`);
    - 41841 "Artifact of the Dark Lady" (`w0507:595`): level 32 / 38, required item 41939;
    - **80800 is not there**, nor in the base file or any other update. No quest names 83020 or 83024, and no loot table drops
      83020. Creature 91320 "Quest 80800 Custom Objective Trigger" has a template and no spawn of its own.
  - `it` = `database_updates/world/20260505222630_world.sql`: 83020 "Well Sealed Parchment" (`it:21673`, class 12, bonding 4);
    83024 "Sealed Response from Undercity" (`it:21677`, max count 1). Siblings: 83021-83023 (Orgrimmar, Thunder Bluff,
    Darkspear) and 83016-83019 (the Alliance's); the Alliance quests 40371-40375 are "[DEPRECATED] Appealing to the Alliance".
  - `gmo` = `base/tw_world_gossip_menu_option.sql:52`: menu 0's defaults; of them only id 0 QUESTGIVER (npcflag 2, `option_id` 2)
    matches her, and it adds no line.
  - `st` = `base/tw_world_spell_template.sql`, with the client's DBC stores (SpellRange, SpellCastTimes, SpellDuration,
    SpellRadius) from `<wow>\data - pro 1.18.2_7272\dbc\`:
    - **20463 Shoot** (`st:16153`): `rangeIndex` 54 "Geoff Monster Shoot", **5-30 yd**, instant, a ranged weapon spell;
    - **20464 Summon Skeleton** (`st:16154`): SUMMON_GUARDIAN 6412, base points 2 (**three** Skeletons), radius 5 yd, duration
      **240 s**, Self Only;
    - **20672 Fade** (`st:16334`): invisibility, MOD_FEAR and speed +50 %, **3 s**, instant, on herself;
    - **20733 Black Arrow** (`st:16389`): shadow, a **2 s** cast, `rangeIndex` 1 **Self Only** (no range or sight check), 200
      every 5 s for 60 s, on an enemy;
    - **20735 Multi-Shot** (`st:16391`): 0-30 yd, instant, weapon damage, start recovery category 133 at 1500 ms.

## 1. Inventory

### 1.1 Units, quests, texts (map 0)

| Entry | Name | Facts | Spawn | AI on a C++ world | AI on a rows world |
|---|---|---|---|---|---|
| 10181 | Lady Sylvanas Windrunner | level 63 boss, 799500 hp, faction 118 (hostile to the Alliance), gossip and quest giver (3), `SUMMON_GUARD`, detection 20 yd (`w0510:8436`) | 32039 in the Royal Quarter, 86400 s (`cre`) | `boss_sylvanasAI` | `AggressorAI` (no spell list) |
| 6412 | Skeleton | level 24-25, 832 hp, summoned three at a time for 240 s (`w0510:7008`, `st:16154`) | none | core | core |
| 7980 | Deathguard Elite | level 55, faction 71, the guard her call summons (`GuardMgr.cpp:198`) | none | core | core |
| 2425 | Varimathras | level 62, 518000 hp, faction 68, `EventAI`, detection 20 yd (`w0510:4031`) | 31901, 17.5 yd north of her | core (EventAI) | the same |
| 5961, 80728 / 41841, 80727 (quests) | her quests | offered / ended by her (`rel`) | | listed by `PrepareQuestMenu` | listed by the core |
| 80800 (quest) | (the Revantusk message) | **no template** | | the option's gate is never true | none |
| 83020 / 83024 | Well Sealed Parchment / Sealed Response from Undercity | `it:21673`, `it:21677`; no source for 83020 | | swapped at the select | none (R1) |

Out of scope: her quests' own chains (core quest flow), the event-only units of `cre`, Varimathras's own script, and the city's
other NPCs. No gameobject, areatrigger or event of the zone is named by the module.

### 1.2 The way in

Undercity is on map 0; the Royal Quarter is its north-west wing. A Horde seat hops in with `.go creature 32039` and lands on her
(friendly ground, no hostile). An Alliance seat must not land within 20 yd of Varimathras (17.5 yd north of her, `EventAI`,
detection 20 yd) nor within 20 yd of a Royal Dreadguard (the nearest 41.8 yd off). The fight card hops to the spot **8 yd south of
her, (1291.6 308.3)**, on the line from Varimathras through her: 25.5 yd from Varimathras, 35 yd from the Dreadguard 33824; Sharlindra
(`NO_AGGRO`, 13.5 yd from her) does not aggro. Its height is a lab question (7.4); the premise is |dz| < 3 to her.

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the module's startup line | `ldr` (the registered line) | none (not loaded) or the disabled line (Enable 0) | the world log at start: a log read for the lab (6.9) | M | n/a | none |
| W2 | her AI class tells the worlds apart | `boss_sylvanasAI` (`uc:151-154`, `CreatureAISelector.cpp:44-46`) | today `AggressorAI` (`ai_name` ''); after R1 `CreatureEventAI` | `.npc aiinfo` with her selected, the reply waited for; the class is the premise of every C++ / rows expectation and is recorded | M | differs by design (the proof) | both (Setup) |
| W3 | the module unloaded while running | the made AI stays until she is made again; the gossip hooks stop at once | the rows act from the next hello / creation | none: `module unload` is a console command | U | D11 | none |

### 1.4 Sylvanas in combat, "SY"

Times count from her aggro, mark a; f is the Fade cast (a+50 by `uc:59-67`).

| # | Mechanic | C++ | Rows (today; after R1) | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| SY1 | she aggroes an Alliance player in 20 yd by sight and melees | `ScriptedAI` sight aggro, `uc:138` | `AggressorAI`; after R1 EventAI | wire `attack start by 10181 on` One g+2..g+6 after `.gm off` (mark a); her melee hits on One in a..a+8 `mn 2` | M | = | uc-sylvanas-fight |
| SY2 | Multi-Shot 20735 at 10 s, then every 10 s, on a random attacker | `uc:64`, `uc:119-128` | none; R1 event 1018104 | `spell 20735 by 10181` a+9..a+12 and a+19..a+22 | M | D1 | uc-sylvanas-fight |
| SY3 | Black Arrow 20733 at 15 s (a 2 s cast), then every 15 s, at any range | `uc:63`, `uc:108-117`, `st:16389` | none; R1 event 1018103 | `start 20733 by 10181` a+14..a+17 (mark b), `spell 20733 by 10181` b+1.5..b+2.8 | M | D1 | uc-sylvanas-fight |
| SY4 | the collision at 30 s: Black Arrow is checked first and starts; Multi-Shot fails on `IS_CASTING`, retries on every update and fires when the cast ends | `uc:108-128`, `CreatureAI.cpp:128-170` | none; after R1 how an EventAI event retries a failed cast is not read here | `start 20733 by 10181` a+29..a+32 (mark b2); `spell 20735 by 10181` b2+1.5..b2+3.5 `mn 1`, none in b2..b2+1.5 | M | D1, D2 | uc-sylvanas-fight |
| SY5 | Summon Skeleton 20464 at 25 s and 50 s: three Skeletons 6412 each, 240 s | `uc:60`, `uc:85-91`, `st:16154` | none; R1 event 1018101 | `spell 20464 by 10181` a+24..a+27 (mark s) and `seen 6412` `mn 3` s..s+3; again f-1..f+6.5 (the C++ re-arms the timer in the update it fires, so the second expiry falls in the Fade's update or, a step late, in the first update after the pause: i1 round 2, f+4.96) | M | D1 | uc-sylvanas-fight |
| SY6 | Shoot 20463 never fires in melee: its 5 yd minimum range fails the cast, and it retries on every update | `uc:130-136`, `st:16153`, `CreatureAI.cpp:51-126` | none (no Shoot at all); after R1 event 1018105 under the same range check | forbid `spell 20463 by 10181` a+2..a+48 (One stands in her melee) | M | D1, D9 | uc-sylvanas-fight |
| SY7 | Fade 20672 at 50 s, after the Summon in the same update | `uc:61`, `uc:93-106` | none; R1 event 1018102 | `spell 20672 by 10181` a+49..a+52 (mark f) | M | D1 | uc-sylvanas-fight |
| SY8 | the faded pause: 5 s with no cast and no melee | `uc:71-80` | none; R1 COMBAT_HOLD 0x1 \| 0x2 for 5 s | forbid `start 20733` / `spell 20735` / `spell 20463` / `spell 20464 by 10181` f+0.5..f+4.5; no melee hit by her on One in f+0.5..f+4.5 (the Skeletons' hits are not hers) | M | D3 | uc-sylvanas-fight |
| SY9 | after the pause Black Arrow starts at once (its timer is 0) and Multi-Shot follows its cast | `uc:101-104`, `uc:108-128` | none; R1 the release script casts both | `start 20733 by 10181` f+4.5..f+7 (mark b3); `spell 20735 by 10181` b3+1.5..b3+3.5 | M | D3, D4 | uc-sylvanas-fight |
| SY10 | Fade's fear: she runs off invisible at +50 % for 3 s; the `MoveFollow(victim, 30)` does nothing under her own fear | `uc:98`, `MotionMaster.cpp:438-455`, `Creature.cpp:2386-2392` | none; R1 the same spell | none: the path is random and the wire carries no reliable read of it; eyes, a shot at f+1 | E | D1 | none (shot) |
| SY11 | after the pause she stops chasing for the rest of the fight (`Clear()` drops the chase the fear's end gave back) | `uc:78`, `Unit.cpp:9747-9860` | none; R1 SET_COMBAT_MOVEMENT off at the release | none as such: SY12 reads its effect; eyes, a shot at r+3 | E | D5 | none (shot) |
| SY12 | Shoot fires when the victim is 5-30 yd off | `uc:130-136` | none; R1 event 1018105 | after One walks 10 yd back (mark r at `reached`): `spell 20463 by 10181` r..r+11 `mn 1` | M | D1 | uc-sylvanas-fight |
| SY13 | Black Arrow ignores range and sight (Self Only range) | `st:16389`, `Spell.cpp:7096-7110` | the same spell after R1 | none: a read needs a seat more than 30 yd off behind a wall in her fight; it is the spell's data, equal on both | U | = | none |
| SY14 | Black Arrow's damage over time on its target, 200 every 5 s for 60 s | `st:16389` | the same spell after R1 | none: the combat log line of a periodic hit is not yet known in benilla (lab point 8) | E | D1 | none |
| SY15 | her area check is dead: it measures her distance to herself, never evades, never logs; only the core's threat-area leash is left | `uc:139`, `ScriptedAI.cpp:307-335`, `Creature.cpp:2721-2743` | `AggressorAI` / EventAI have no such call; the same core leash | none: both worlds evade the same way, and a forbid of a log line that can never be written cannot fall | E | D10 | none |
| SY16 | the guard call at her aggro on an Alliance player: "Intruders! Attack the intruders!" and a Deathguard Elite 7980 summoned 5 yd off for 2 min (if her area is 1497 and a charge is left), else the nearest guard in 50 yd | `Creature.cpp:3558-3559`, `GuardMgr.cpp:413-450` | the same (core) | `seen 7980` a..a+3 `mn 1` (the text "Intruders" unverified); a missing guard with "no charge left" is a lab note, not the module's | M | D12 | uc-sylvanas-fight |
| SY17 | an evade resets her timers to the first values | `ScriptedAI` evade -> `Reset` `uc:59-67` | after R1 the EventAI timers restart | none: a second pull doubles the card for a read of the same timers | E | = | none |
| SY18 | Varimathras 17.5 yd off is not pulled: her call for help is 5 yd, his sight 20 yd | `w0510:8436`, `w0510:4031` | the same | none as a mechanic; the fight's premise forbids his `attack start` (5.1) | U | = | none |
| SY19 | the Skeletons fight for her (her guardians) | `st:16154` | the same spell after R1 | none: their hits on One are not judged (One is under `.god on`) | E | D1 | none |

### 1.5 The gossip, "GO"

| # | Mechanic | C++ | Rows (today; after R1) | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| GO1 | her click opens a gossip window: the default text and her quests (5961 / 80728 to take, 41841 / 80727 to end when in the log) | `uc:167-170`, `Player.cpp:14406-14415` (no `npc_gossip`, so `DEFAULT_GOSSIP_MESSAGE`) | today the core's window: menu 0's defaults add no line (`gmo:52`), the same text and quests; after R1 menu 1018130, the same | Lua `GossipFrame` shown k..k+2; `GetNumGossipOptions()` 0; `GetNumGossipAvailableQuests()` the count of open check 3 (unverified until a run records it) | M | D6 | uc-sylvanas-gossip |
| GO2 | a GM's click | the script's own checks, GM or not | after R1 a GM skips the conditions (`Player.cpp:14045-14235`) and would see the Revantusk option | none: every read is made with GM off | E | D8 | none |
| GO3 | the Revantusk option needs 80800 incomplete, 83020 held and 83024 not: 80800 has no template, so the option never shows, not even with 83020 in the bags | `uc:164-165`, `Player.cpp:15886-15895` | none today; after R1 the option under condition 1018123, false for the same reason | `.quest status 80800` replies "Quest 80800 not found." (premise); after FALLBACK `.additem 83020`, `GetNumGossipOptions()` 0 | M | D7 | uc-sylvanas-gossip |
| GO4 | the select: her flags `NOT_SELECTABLE \| SPAWNING \| IMMUNE_TO_NPC`, and "What manner of buffoonery is this?" said to that player alone | `uc:178-179` | after R1 gossip script 1018140 | none: unreachable on both worlds (GO3) | U | D7 | none |
| GO5 | 83020 destroyed and saved at once | `uc:180-184` | after R1 REMOVE_ITEM | none: unreachable | U | D7 | none |
| GO6 | the lines at 3, 7 and 11 s with their emotes | `uc:185-196` | after R1 TALK and EMOTE at delays 3 / 7 / 11 | none: unreachable | U | D7 | none |
| GO7 | at 14 s "Now leave.", 83024 added, `NOT_SELECTABLE \| SPAWNING` removed and `IMMUNE_TO_NPC` left set | `uc:197-203` | after R1 the item and all three flags removed (module defect 4's fix) | none: unreachable | U | D7 | none |
| GO8 | the select closes the window and returns true for any action | `uc:205-206` | none | none: her menu offers no other action | U | = | none |
| GO9 | taking and ending her quests | not the module (`rel`, core quest flow) | the same | none: the module only lists them (GO1) | U | = | none |

### 1.6 Parity differences (D)

| D | What differs | C++ | Rows | Kind | Seen by |
|---|---|---|---|---|---|
| D1 | her five spells | `uc:59-136` | **none**: an `AggressorAI` with no spell list | **rows wrong**, R1 | SY2-SY7, SY10, SY12, SY14, SY19 |
| D2 | a cast that fails on `IS_CASTING` | retried on every update, so Multi-Shot fires at the end of Black Arrow's cast (`uc:119-128`) | R1's EventAI event: whether a failed cast is retried or waits a full repeat is not read here | **open**: a wip check of `CreatureEventAI` before R1's GO; if it waits, a script on the Black Arrow event casts Multi-Shot 2 s later | SY4 |
| D3 | the faded pause | 5 s with no cast and no melee (`uc:71-80`) | **none** today; R1 COMBAT_HOLD `datalong` 1, `datalong2` 0x1 \| 0x2, released at 5 s | **rows wrong**, R1. Wip check: the hold clears the motion, so it must come before the Fade cast in the script, or it ends the fear's run | SY8, SY9 |
| D4 | the timers after the pause | Black Arrow, Multi-Shot and Shoot set to 0 at Fade (`uc:101-104`), so their next rounds count from f+5 | R1: the release script casts Black Arrow at f+5 and Multi-Shot / Shoot at f+7; the events keep their own phase (the hold pauses them 5 s), so the next Black Arrow comes at a+65, not a+70 | **accepted** (DECISIONS 5): no row resets another event's timer that I could find; the cards read only the first casts after the pause | SY9 |
| D5 | the chase after the pause | none: `Clear()` leaves her idle (`uc:78`) | R1: SET_COMBAT_MOVEMENT 43 off at the release | **equal on both** by R1's spec (DECISIONS 3; module defect 2 decides whether the C++ changes first) | SY11, SY12 |
| D6 | the gossip window | the script's window: the default text and her quests | the core's: the same | **equal on both** | GO1 |
| D7 | the Revantusk branch | unreachable (no quest 80800); `MonsterSayToPlayer` would speak to the player alone | today none; R1 ports it under conditions, so it is unreachable too. TALK has no "say to one player": a whisper (`datalong` 4) is the nearest | **open**: unmeasurable on both until 80800 exists; the say-versus-whisper choice is DECISIONS 2 | GO3-GO7 |
| D8 | a GM's view of the option | the script checks the quest whatever the GM state | after R1 a GM skips the conditions and sees the option | **accepted**: GM only; no card reads with GM on | GO2 |
| D9 | Shoot's minimum range | `CanCastSpell` refuses it under 5 yd and the timer stays expired | R1's event casts through the same `DoCastSpellIfCan` / `CanCastSpell` | **equal on both** by reading; the retry is D2's wip check | SY6, SY12 |
| D10 | the leash | the dead area check (`ScriptedAI.cpp:331-335`) and the core's threat-area leash | the core's leash only | **equal on both** (the dead check does nothing) | SY15 |
| D11 | the module unloaded at run time | the module's AI and hooks | the rows act from the next hello / creation | **equal on both** by design | W3 |
| D12 | the guard call | core (`SUMMON_GUARD`) | the same | **equal on both** | SY16 |

### 1.7 Under the loaded module (what the R1 rows do on a C++ world)

| R1 writes (8.2) | Acts on a C++ world? | Why |
|---|---|---|
| `creature_template` 10181 `ai_name` 'EventAI' | no | the script's `GetAI` wins (`CreatureAISelector.cpp:44-46`); W2 still reads `boss_sylvanasAI` |
| `creature_ai_events` 1018101-1018105 and `creature_ai_scripts` 1018101-1018112 | no | no `CreatureEventAI` is made for her, so no event runs |
| `gossip_menu_id` 1018130, its option, the conditions 1018120-1018123, `gossip_scripts` 1018140 | no | the script sends its own menu and returns true for hello and select, so `PrepareGossipMenu` and `Player::OnGossipSelect` never run |
| `broadcast_text` 1018150-1018154 | no | only R1's scripts name them |

Verdict: nothing doubles, and no row needs a SCRIPT_LOADED gate. After R1, W2 tells the worlds apart by `boss_sylvanasAI` against
`CreatureEventAI`.

## 2. Existing cards (read)

None touches the module. I searched trt `Claude outputs/karty/test/*.toml` (492 files) and `test-cases/**` (this worktree). The
search terms were Sylvanas, Windrunner, Banshee, Revantusk, Undercity, Royal Quarter, `npc_lady_sylvanas`, `boss_sylvanas`, 10181,
32039, 80800, 83020, 83024, 20463, 20464, 20672, 20733, 20735 and 6412:
- `karty/test/a47.toml`, `a47c.toml`, `b110b.toml` and `test-cases/_general/_tool/b110b/card.toml`: the hits are run ids
  (`...101817`, a timestamp), not her entry. **Keep**, untouched.
- `test-cases/Shadowfang-Keep/sfk_cards.py:760` names "faction 68 Undercity" for Deathstalker Adamant, another module's prisoner.
  **Keep**, untouched.
- `test-cases/Tirisfal-Glades/` (done and green) names no unit of this module; the only overlap is map 0 and the Deathguard Elite
  entry 7980, which the guard call also uses in Tirisfal's areas (`GuardMgr.cpp:208-210`). **Not touched.**

Nothing to rewrite or delete.

## 3. Gap classes (every E and U line)

- **E** (7):
  - SY10 (the fear's path), SY11 (standing after the pause): eyes, a shot each;
  - SY14 (the periodic hit's log line is not known);
  - SY15 (both worlds evade the same way);
  - SY17 (a second pull for the same timers);
  - SY19 (the Skeletons' hits, not hers);
  - GO2 (GM only).
- **U** (9): W3 (a console command), SY13 (spell data, equal on both), SY18 (not the module), GO4-GO7 (unreachable on both: no
  quest 80800), GO8 (no such action), GO9 (core quest flow).
- **M without a card** (1): W1, a log read for the lab (6.8).

## 4. Party

- uc-sylvanas-gossip: **Orko** alone (`group = false`; a Horde lead plays alone, the bots are Alliance). Orko is level 60 and
  meets no hostile in Undercity.
- uc-sylvanas-fight: **One** alone. Her random-target spells (Black Arrow, Multi-Shot) pick from her list, and with one attacker
  they pick One; the module has no mechanic that needs a second attacker (unlike Cairne's Charge).
- `.god on` in every Setup. GM is used only for the hops, the reads and the FALLBACK item and quest moves. Every dialog
  read is made with **GM off** (GO2), and every wire `seen` window starts at least 2 s after `.gm off`.

### 4.1 Character and faction

| Unit / quest | Gate | For Orko (Horde) | For One (Alliance) | Cite |
|---|---|---|---|---|
| Sylvanas 10181 (faction 118) | hostile to the Alliance only | friendly: gossip and quests | hostile: no gossip; she can be attacked and aggroes in 20 yd | `w0510:8436` |
| Varimathras 2425 (68), Royal Dreadguards 13839 (71), Deathguard Elite 7980 (71) | Undercity's factions | friendly | hostile: they attack by sight in 20 yd | `w0510:4031`, `cre` |
| 5961 | RequiredRaces 434 | a Horde quest at her | refused | `w0507:3646` |
| 80800 | no template | `.quest add` and `.quest status` reply "not found" | the same | `Commands.cpp:4110-4127` |

Per card:
- **uc-sylvanas-gossip. Lead faction: Orko** (Horde). She is the Forsaken's queen, her window opens to the Horde only, and her
  quests and the Revantusk message are Horde content. Rogo would do the same; Orko is the default Horde lead.
- **uc-sylvanas-fight. Lead faction: One** (Alliance). The content is an attack on the Horde's leader in her throne room; faction
  118 is hostile to the Alliance only, so no Horde seat can attack her. Pali would do the same; One is the default Alliance lead.

## 5. Card plan (2 cards)

| Card | Folder | Lead | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|---|
| uc-sylvanas-gossip | `Sylvanas-Gossip` | Orko | i1 / i2 / w2 | i3 / w1 | Setup; Window; Parchment; Clean | W2, GO1, GO3 | about 1 min |
| uc-sylvanas-fight | `Sylvanas-Windrunner` | One | i1 / i2 / w2 | i3 / w1 | Setup; Pull; Volleys; Fade; After; Range; Clean | W2, SY1-SY9, SY12, SY16 | about 2.5 min |

There is one card per mechanic group for both modes, and no `-cpp` twin. A card tells the modes apart by W2's class, read in its
Setup.

`expect_fail` per world. Each one names its defect and is lifted when the fix is applied and its run is green:

| Card | i1 / i2 / w2 (C++) | i3 / w1 (rows) |
|---|---|---|
| uc-sylvanas-gossip | none | none (D6 and D7 are equal today) |
| uc-sylvanas-fight | none | `["Volleys", "Fade", "After", "Range"]` (R1: D1, D3); Pull is green (core) |

Expected:
- **C++ today:** green.
- **Rows today:** uc-sylvanas-gossip green; uc-sylvanas-fight red in the four listed steps.
- **After R1:** green on both; the open D2 decides whether SY4's window holds on a rows world (the wip check comes first).

No `expect_fail` sits on a step that is "nelze posoudit" by its premise. The premises (W2's class, "Quest 80800 not found.", GM
off, Varimathras not in the fight) are separate checks.

**Split across worlds:** yes. Each card is one file, run on a C++ world and on a rows world; map 0 is per world, so the runs share
nothing. **Within one world:**
- uc-sylvanas-gossip changes nothing on her and may run with anything except the fight;
- uc-sylvanas-fight must not run while another card stands in the Royal Quarter: her fight, the guard it summons, her Skeletons
  (240 s) and her Fade reach everyone near her. The next fight run waits until no 6412 or 7980 is seen (its Setup premise).

**Cut into sub-cards:** no. Every timer counts from one pull, and Fade, After and Range need the pull's 50 s. The gossip card is
already apart.

### 5.1 Card spec

Build them with a generator `test-cases/Undercity/uc_cards.py`, in the style of `test-cases/Thunder-Bluff/` and
`test-cases/Teldrassil/td_cards.py` (the `.npc aiinfo` read waited for, the marks and the `within` windows, the gossip reads) and
`gps_probe` from `test-cases/Blackrock-Spire/bs_cards.py:543-546`.

Each card's `[card]`:
- `dungeon = "Undercity"`, `family = "uc"`, `suites = ["Undercity"]`, `covers = ["modules/mod-zone-undercity/"]`;
- `depends` = `core:modules/mod-zone-undercity/`, the rows update `rows:<stamp of uc-rows>` (once R1 has its dated update), and
  `trt:crates/trt/`;
- `[setup] quests_absent = [80800]` for the gossip card (its status read must stay "not found");
- a header comment that names the C++ run (i1 / i2 / w2) and the rows run (i3 / w1), the world proof (W2), the `expect_fail`s
  with their defects, and the lead faction line;
- `trash`: uc-sylvanas-gossip `n/a` (no hostile to a Horde seat); uc-sylvanas-fight `n/a` with `trash_why`: no trash stands in her
  20 yd sight from the landing spot; the only hostiles near her are Varimathras (a named boss, 518000 hp, not trash) and the
  guards, all kept out of reach by the spot (1.2) and read as a premise. No AoE clear: it would hit her and Varimathras.

Quotes cite the row ids. English text. No task ids in code comments.

Rules every card keeps:
- **Setup = the shortest legal way to the subject:**
  - `.gm on`, `.god on`, one hop (`.go creature 32039` for the Horde card, `.go xyz` for the fight), wait 8 s;
  - `.gps` and the same-level premise (|dz| < 3, within 15 yd of her);
  - `TargetByName("Lady Sylvanas Windrunner")` (a frame late, then re-read), then `.npc aiinfo` with the class as the W2 premise;
  - the quest and item premises, then `ClearTarget()` and `.gm off`.
  - `forbid_err` from Setup.
- **GM off before every dialog read, and every wire `seen` window starts at least 2 s after `.gm off`.** A GM in GM mode is sent
  even unspawned objects (`GameObject.cpp:1278-1284`), and the client drops them only at the next visibility pass (about 2 s). A
  GM also skips the gossip conditions (GO2).
- **A quest's server state is read by `.quest status <id>`** ("Quest ID: N - [COMPLETE]", `Commands.cpp:4276`; for 80800 the
  reply "Quest 80800 not found."). Never use `.quest complete` as a premise: it leaves spell-cast counters at 0, so the client's
  completion flag stays nil.
- **The client is benilla.** These are assumptions, each read marked unverified until a first run records it (lab point 2): the
  default gossip text, her quest titles and their count, the option title, the speaker string "Lady Sylvanas Windrunner" in the
  combat log, and the guard text "Intruders! Attack the intruders!". The judged reads are the option count, `.quest status`,
  `GetItemCount`, and the wire `start` / `spell <id> by <entry>`, `seen <entry>` and `attack start by` records.
- **A chat `forbid` needs a chat line inside its window.** The fight's forbids are wire forbids; where a window may hold no chat
  line at all (Fade's pause), a `gps_probe` (a `.gps` reply inside the window) is the premise that the log was read.
- **Played where a player can:** the dialog by `{ click = 32039 }` and `CloseGossip()`; the pull by sight after `.gm off`, the
  fight by `AttackTarget()`, the step back by `walk_to` + `reached`.
- **Every window hangs on a mark set by the act and ends inside its step** (`k`, `k2`, `g`, `a`, `b`, `b2`, `s`, `f`, `b3`, `r`).
  Lua clocks are cleared per step, and each step has its own premise.
- Do not run between 02:00 and 03:00 (event 152's map-0 console errors redden `forbid_err`).

Per card:

- **uc-sylvanas-gossip** (Sylvanas 32039). Lead faction: Orko (Horde). She is the Forsaken's queen and talks to the Horde only.
  - **Setup.** `.go creature 32039`; the same-level premise; `.npc aiinfo` (W2). Premises: `.quest status 80800` replies "Quest
    80800 not found." (if the quest exists on a world, the run is "nelze posoudit" and this sheet must be redone: the branch is
    live); `GetItemCount(83020)` 0 and `GetItemCount(83024)` 0 (FALLBACK `.additem <id> -1` and a read again if not). Record
    `.quest status` of 5961, 80728, 41841 and 80727.
  - **Window.** GM off. Click her (mark k). `GossipFrame` shown k..k+2 (GO1). `GetNumGossipOptions()` 0;
    `GetNumGossipAvailableQuests()` as recorded (open check 3: 5961 and 80728 if Orko has neither done). `CloseGossip()`.
  - **Parchment.** FALLBACK `.gm on`, `.additem 83020`, `.gm off`; `GetItemCount(83020)` 1 (premise). Click her (mark k2).
    `GossipFrame` shown k2..k2+2, `GetNumGossipOptions()` 0 (GO3). `CloseGossip()`.
  - **Clean.** FALLBACK `.additem 83020 -1`; `GetItemCount(83020)` 0.
- **uc-sylvanas-fight** (Sylvanas 32039). Lead faction: One (Alliance). Only the Alliance can attack the Forsaken's leader (faction
  118).
  - **Setup.**
    - `.gm on`, `.god on`; `.go xyz 1291.6 308.3 -57.2` (8 yd south of her, lab point 4), facing her; the same-level premise.
    - `.npc aiinfo` (W2). Premise: no `seen 6412` and no `seen 7980` in the 4 s after the hop (a fight run before has ended).
    - `ClearTarget()`.
  - **Pull.** `.gm off` (mark g). Read:
    - SY1: wire `attack start by 10181 on` One g+2..g+6 (mark a; the 2 s rule, and she sees One at 8 yd); `AttackTarget()` on
      her at a; her melee hits on One a..a+8 `mn 2`;
    - SY16: `seen 7980` a..a+3 `mn 1`;
    - premise for the whole fight: forbid `attack start by 2425` g..end of After (Varimathras stays out; a wire forbid).
  - **Volleys** (a..a+48). Read:
    - SY2: `spell 20735 by 10181` a+9..a+12 and a+19..a+22;
    - SY3: `start 20733 by 10181` a+14..a+17 (mark b) and `spell 20733 by 10181` b+1.5..b+2.8;
    - SY5: `spell 20464 by 10181` a+24..a+27 (mark s), `seen 6412` `mn 3` s..s+3;
    - SY4: `start 20733 by 10181` a+29..a+32 (mark b2), `spell 20735 by 10181` b2+1.5..b2+3.5 `mn 1`, none in b2..b2+1.5;
    - SY6: forbid `spell 20463 by 10181` a+2..a+48 (One stays in her melee; she chases him).
  - **Fade.** Read:
    - SY7: `spell 20672 by 10181` a+49..a+52 (mark f); SY5 again: `spell 20464 by 10181` f-1..f+6.5 (in the Fade's update, or the first after the pause);
    - SY8: forbid `start 20733`, `spell 20735`, `spell 20463` and `spell 20464 by 10181` in f+0.5..f+4.5, and no melee hit by her
      on One in f+0.5..f+4.5; `gps_probe` inside the window;
    - a shot at f+1 (SY10, eyes).
  - **After.** Read SY9: `start 20733 by 10181` f+4.5..f+7 (mark b3); `spell 20735 by 10181` b3+1.5..b3+3.5. A shot at f+6
    (SY11, eyes: where she stands).
  - **Range.** At f+10 One stops attacking and walks 10 yd south to (1293.2 298.5) by `walk_to` (mark r at `reached`; 35 yd from
    Varimathras, 25.5 yd from the Dreadguard 33824). Read SY12: `spell 20463 by 10181` r..r+11 `mn 1`. A shot at r+3 (SY11).
  - **Clean.** `.gm on`; One hops 60 yd east (FALLBACK). Wire: she leaves combat within 15 s; her health is full by `.npc info`
    after her evade. The Deathguard Elite goes after 2 min and the Skeletons after 240 s at most (lab point 6).

## 6. Open checks (the lab, read-only)

Nine points: eight SELECT groups and one log read. Run each on the world DB of i2 (C++) and i3 (rows), and on w1 / w2 if they are
to run these cards. Answer per world in the port notes, then add a section 9.x here. Points 2
and 4 decide whether a world can run the cards at all.

1. The units as each world has them (W2, 1.1):
   ```sql
   SELECT `entry`, `name`, `level_min`, `health_max`, `faction`, `npc_flags`, `unit_flags`, `gossip_menu_id`, `spell_list_id`, `detection_range`, `call_for_help_range`, `ai_name`, `script_name`, `flags_extra`, `mechanic_immune_mask` FROM `creature_template` WHERE `entry` IN (10181, 2425, 2227, 6412, 7980, 13839);
   ```
   Expected 10181: 63, 799500, 118, 3, 36928, 0, 0, 20, 5, '', `npc_lady_sylvanas_windrunner`, 2654216, 2764783451.
2. Her spawn and what stands round her (1.2, the fight's spot):
   ```sql
   SELECT `guid`, `id`, `map`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecsmin`, `spawntimesecsmax`, `wander_distance`, `movement_type` FROM `creature` WHERE `id` = 10181;
   SELECT `c`.`guid`, `c`.`id`, `t`.`name`, `t`.`faction`, ROUND(SQRT(POW(`c`.`position_x` - 1291.6, 2) + POW(`c`.`position_y` - 308.3, 2)), 1) AS `yd`, ROUND(`c`.`position_z`, 1) AS `z` FROM `creature` `c` JOIN `creature_template` `t` ON `t`.`entry` = `c`.`id` WHERE `c`.`map` = 0 AND POW(`c`.`position_x` - 1291.6, 2) + POW(`c`.`position_y` - 308.3, 2) < 3600 ORDER BY `yd`;
   SELECT `guid`, `event` FROM `game_event_creature` WHERE `guid` IN (32039, 31901, 32049);
   ```
   Expected: 32039 as in `cre`; from the fight's spot, Sylvanas at 8 yd, Varimathras at 25.5 yd and no hostile to the Alliance
   other than her within 20 yd; no event row for the three guids.
3. Her quests and their gates (GO1):
   ```sql
   SELECT `entry`, `Title`, `MinLevel`, `QuestLevel`, `RequiredRaces`, `RequiredClasses`, `QuestFlags`, `PrevQuestId`, `NextQuestId`, `ExclusiveGroup`, `RequiredSkill`, `SrcItemId` FROM `quest_template` WHERE `entry` IN (5961, 80727, 80728, 41841, 80800);
   SELECT `id`, `quest` FROM `creature_questrelation` WHERE `id` = 10181;
   SELECT `id`, `quest` FROM `creature_involvedrelation` WHERE `id` = 10181;
   ```
   Expected: no 80800; she gives 5961 and 80728 and ends 41841 and 80727. Which of them a level 60 Orc warrior with none done is
   offered gives GO1's quest count.
4. The dead branch stays dead (GO3, D7):
   ```sql
   SELECT `entry` FROM `quest_template` WHERE 83020 IN (`ReqItemId1`, `ReqItemId2`, `ReqItemId3`, `ReqItemId4`, `SrcItemId`) OR 83024 IN (`ReqItemId1`, `ReqItemId2`, `ReqItemId3`, `ReqItemId4`, `SrcItemId`);
   SELECT `entry`, `item` FROM `creature_loot_template` WHERE `item` IN (83020, 83024);
   SELECT `entry`, `item` FROM `gameobject_loot_template` WHERE `item` IN (83020, 83024);
   SELECT `entry`, `name`, `class`, `max_count`, `bonding` FROM `item_template` WHERE `entry` IN (83020, 83024);
   ```
   Expected: the first three empty; 83020 class 12, bonding 4; 83024 max count 1. A world with a quest or a source here has a live
   branch: this sheet must be redone for it.
5. No rows yet, and nothing else scripts her (D1, D3, the R1 block):
   ```sql
   SELECT `id`, `creature_id` FROM `creature_ai_events` WHERE `creature_id` IN (10181, 2425) OR `id` BETWEEN 1018101 AND 1018199;
   SELECT `id` FROM `creature_ai_scripts` WHERE `id` BETWEEN 1018101 AND 1018199;
   SELECT `entry` FROM `creature_spells` WHERE `entry` = 10181;
   SELECT `guid`, `textid` FROM `npc_gossip` WHERE `guid` = 32039;
   SELECT `entry` FROM `gossip_menu` WHERE `entry` BETWEEN 1018101 AND 1018199;
   SELECT `id` FROM `gossip_scripts` WHERE `id` BETWEEN 1018101 AND 1018199;
   SELECT `condition_entry` FROM `conditions` WHERE `condition_entry` BETWEEN 1018101 AND 1018199;
   SELECT `entry` FROM `broadcast_text` WHERE `entry` BETWEEN 1018101 AND 1018199;
   ```
   Expected: only Varimathras's own events; the rest empty (a world with R1 shows its rows instead).
6. The spells (SY2-SY12):
   ```sql
   SELECT `entry`, `name`, `rangeIndex`, `castingTimeIndex`, `durationIndex`, `effect1`, `effectMiscValue1`, `effectBasePoints1`, `effectApplyAuraName1`, `effectApplyAuraName2`, `startRecoveryCategory`, `startRecoveryTime` FROM `spell_template` WHERE `entry` IN (20463, 20464, 20672, 20733, 20735);
   ```
   Expected: 20463 range 54; 20464 effect 42, misc 6412, base points 2; 20672 duration 27 (3 s), auras 18 and 7; 20733 range 1,
   cast 5 (2 s); 20735 range 4, category 133 at 1500.
7. The factions (4.1):
   ```sql
   SELECT `id`, `faction_id`, `our_mask`, `friendly_mask`, `hostile_mask` FROM `faction_template` WHERE `id` IN (118, 68, 71, 21);
   ```
   Expected: 118, 68 and 71 hostile to the Alliance mask only.
8. The guard texts (SY16):
   ```sql
   SELECT `entry`, `male_text`, `female_text` FROM `broadcast_text` WHERE `entry` = 4484;
   ```
   Expected: "Intruders! Attack the intruders!".
9. The log read (W1, SY15): in each world's last startup log, the module line (the registered line on a C++ world; the disabled
   line or no line on a rows world). Then `grep -c "EnterEvadeIfOutOfCombatArea used for creature entry 10181" Server.log` on a
   C++ world: expected 0 (her case returns before the log line, module defect 1).

## 7. Notes for the first runs, lab questions

1. The seats: Orko (level 60 Orc Warrior) and One. Record their levels and Orko's status of 5961, 80728, 41841 and 80727 in 9.x.
2. Benilla's gossip API: do `GetNumGossipOptions()` and `GetNumGossipAvailableQuests()` return the server's counts? Record the
   default text she shows, her quest titles, and the combat log strings of her spells. Until then every text clause is unverified
   (5.1).
3. Her area id (`.gps` with her selected): 1497 means the Deathguard Elite summon of SY16; another id means `CallNearestGuard`
   (a Royal Dreadguard from 41.8 yd may come instead: then SY16 reads `attack start by 13839`). The Undercity post has a few
   charges and a 10 s cooldown, shared by every civilian in the area; if no guard comes, record "no charge left" (it is the core's,
   not the module's).
4. The fight's spot (1291.6 308.3): its floor height, |dz| to her, and whether it stands on her dais or below it. If the dais
   edge is between, pick another point on the south side 6-10 yd from her and more than 20 yd from Varimathras, and record why.
5. After Fade: where does she stop (SY10, SY11)? Does she come back into melee during the fear's end (the chase restored at f+3)
   before `Clear()` at f+5? If she ends 5-30 yd off, a Shoot may fire at f+7; SY12's window holds either way.
6. The Skeletons and the guard: three per Summon? Do they despawn at her evade or stay up to 240 s? The next fight run waits for
   them (its Setup premise).
7. Varimathras: does he join at her pull, at the guard's arrival, or when her fear runs her north? If he does, DECISIONS 4's
   alternative (`.die` and `.respawn` in Setup and Clean) replaces the spot.
8. Black Arrow's periodic damage on One: record its combat log line (SY14), for a later read.
9. Do not run between 02:00 and 03:00 (event 152, map 0).

## 8. Coverage check (Opus, 2026-11-11)

This is an independent inventory of the module (one name, 221 + 22 lines of C++, the README and the conf) against the world rows
on fork/1181dev 20055beb9. No row for her script exists.

### 8.1 Every row to its card

Read by the cards: W2; SY1-SY9, SY12, SY16; GO1, GO3.

No card:
- M: W1 (a log read, 6.9);
- E: SY10, SY11, SY14, SY15, SY17, SY19, GO2;
- U: W3, SY13, SY18, GO4-GO9.

### 8.2 Module defects and rows defects

Module defects, each fixed on a branch off fork/1181dev. What the cards cannot see is said per item.

1. **Low (core).** `ScriptedAI.cpp:307-335`: the Sylvanas / Varimathras case of `EnterEvadeIfOutOfCombatArea` measures her
   distance to her own current position (`fX, fY, fZ` are read from herself), always 0, so the 120 yd leash never fires and the
   module's call (`uc:139`) is dead. The core's threat-area leash still works. Fix: measure from the home or the combat start
   position (as the case at `:313-314` does with `GetHomePosition()`), or drop the case and the module's call. A core PR on its
   own branch; it also changes Varimathras. Not read (SY15).
2. **Low.** `uc:98`: Fade's `MoveFollow(victim, 30.0f, ...)` runs under her own fear (`MotionMaster.cpp:438-455`) and does
   nothing; the fear's end gives back the chase, and `Clear()` at `uc:78` then drops it, so she stands still for the rest of the
   fight and melees only a player who comes to her. The intent reads as "fall back 30 yd and fight at range". Fix: start the 30 yd
   follow when the faded timer ends instead of at the cast, or keep it as measured (DECISIONS 3). Seen as SY11 / SY12 (eyes and
   Shoot).
3. **Medium (data).** `uc:164`: the gate needs quest 80800, which has no template on either world, and 83020 has no source, so
   the option, the scene and 83024 never happen (GO3-GO7). Fix: the quest data (80800, its giver and ender, the parchment's
   source, likely with the siblings 83021-83023) from the content's owner, or retire the branch. Seen by uc-sylvanas-gossip's
   premise and Parchment step.
4. **Low.** `uc:178` sets `IMMUNE_TO_NPC` and `uc:201-202` removes only `NOT_SELECTABLE | SPAWNING`: after one delivery she stays
   immune to NPCs until she respawns (86400 s). Fix: remove all three flags. Not read (unreachable).
5. **Medium.** `uc:185-203`: the lambdas capture the raw `player` and `c` pointers on the player's `m_Events`. If she is removed
   (despawn, `.npc delete`, a map unload) within 14 s, `c` dangles: a use after free. If the player logs out, his events go with
   him and her `NOT_SELECTABLE | SPAWNING` stay set until she respawns. Fix: capture guids and look both up at each step, or run
   the scene from her own script with the player's guid. Not read (unreachable).
6. **Low.** `uc:178`: `NOT_SELECTABLE | SPAWNING` are set on her for every player for 14 s; nobody else can target or talk to
   her, and a second delivery in the window is cut short by the first one's flag removal. Fix: no global flags, or one scene at a
   time. Not read.
7. **Low.** `uc:180-184` destroys 83020 first; at 14 s `AddItem(83024, 1)` with full bags only says "You don't have any space in
   your bags." (`Player.cpp:24083-24105`), and the reply is lost for good. Fix: check the space before the destroy, or send it by
   mail. Not read.
8. **Trivial.** `uc:186`: the bytes EF BF BD (U+FFFD) stand for the apostrophe of "I've"; the player would see a replacement
   character. Fix: a plain apostrophe. Not read.
9. **Trivial.** `uc:47-49`: "TODO : TIMERS TO CHECK"; the timers are unverified. Fix: check them against a source, then drop the
   note. The cards measure them as they are.
10. **Trivial.** `uc:205-206`: the select closes the window and returns true for every action. No other action exists today. Fix:
    return false outside the one action. Not read.
11. **Doc.** `readme`: "the core gives the creatures their `ai_name`". Her `ai_name` is '' (`w0510:8436`): with the module off
    she is a plain `AggressorAI` until R1 lands. The README should say so and name R1's update. Not read.

Rows defects:

- **R1** (high): D1, D3, and the branch of D7. No rows exist. On a rows world she fights with melee alone: no Skeletons, no Fade,
  no Black Arrow, no Multi-Shot, no Shoot. Fix: a rows wip package (`wip_updates/` per table) with ids from the free block
  **1018101-1018199** (her entry * 100 + n). The block was checked by `git grep -E '\b10181[0-9]{2}\b'` over `sql/`, `modules/`
  and `src/` on fork/1181dev 20055beb9 (no hit), over this worktree's `test-cases/` and over trt's `Claude outputs/d6-wip` and the
  maintainer's the port notes (no hit). It does not overlap Teldrassil's 3568001-3568099, Thunder Bluff's 3057001-3057099 or Balor's
  4169800-4169899, and every id is below 16777215 (mediumint: `creature_ai_events.id`, `gossip_menu.entry`, `gossip_scripts.id`,
  `conditions.condition_entry`). The generator asserts the range. No row needs a SCRIPT_LOADED gate (1.7).
  - `creature_template` 10181: `ai_name` 'EventAI', `gossip_menu_id` 1018130 (`npc_flags` 3 and `script_name` kept).
  - `creature_ai_events` (creature 10181, in combat, repeatable), each with its `creature_ai_scripts` row of the same id. The id
    order keeps the C++ order within one update (Summon before Fade):
    - 1018101: timer 25 s / repeat 25 s, CAST_SPELL 20464 on herself (`uc:85-91`);
    - 1018102: 50 s / 50 s, the Fade script 1018102 (below);
    - 1018103: 15 s / 15 s, CAST_SPELL 20733 on a random hostile (`uc:108-117`);
    - 1018104: 10 s / 10 s, CAST_SPELL 20735 on a random hostile (`uc:119-128`);
    - 1018105: 10 s / 10 s, CAST_SPELL 20463 on the victim (`uc:130-136`).
  - `creature_ai_scripts` 1018102, the Fade (`uc:93-106`, `uc:71-80`):
    - delay 0: COMBAT_HOLD `datalong` 1, `datalong2` 0x1 | 0x2 (pause the events, keep the target), **then** CAST_SPELL 20672 on
      herself, in that order, so the hold's motion clear does not end the fear's run (D3's wip check);
    - delay 5: COMBAT_HOLD `datalong` 0 (release); SET_COMBAT_MOVEMENT 43 off (`uc:78`; D5); CAST_SPELL 20733 on a random hostile;
    - delay 7: CAST_SPELL 20735 on a random hostile; CAST_SPELL 20463 on the victim (`uc:101-104`; D4).
    - The rows 1018106-1018112 hold the extra lines of this script if the table takes one command per row.
  - `conditions`: 1018120 = QUESTTAKEN 9, 80800, `value2` 1 (incomplete); 1018121 = ITEM 2, 83020, 1; 1018122 = ITEM 2, 83024, 1,
    with the reverse-result flag; 1018123 = AND -1 (1018120, 1018121, 1018122).
  - `gossip_menu` 1018130: no text row, so the core sends the default text as the C++ does (`Player.cpp:14406-14415`); a wip
    check that the loader takes a menu with options only, else a row with the default text.
  - `gossip_menu_option` (1018130, 0): `option_icon` 0, `option_text` "Lady Sylvanas, the Revantusk Tribe have sent me with this
    message." (`uc:165`), `option_id` 1 (GOSSIP), `npc_option_npcflag` 1, `action_menu_id` -1 (close), `action_script_id`
    1018140, `condition_id` 1018123.
  - `gossip_scripts` 1018140 (the source her, the target the player; `uc:178-203`):
    - delay 0: MODIFY_FLAGS 4 on `unit_flags`, set 0x02000202; TALK 1018150 to the player (chat type, DECISIONS 2); REMOVE_ITEM
      40, 83020 x1;
    - delay 3: TALK 1018151, EMOTE 1 (`EMOTE_ONESHOT_TALK`); delay 7: TALK 1018152, EMOTE 274 (`EMOTE_ONESHOT_NO`); delay 11:
      TALK 1018153, EMOTE 274;
    - delay 14: TALK 1018154, EMOTE 1, CREATE_ITEM 17, 83024 x1, MODIFY_FLAGS 4 remove 0x02000202 (all three: module defect 4's
      fix).
  - `broadcast_text` 1018150-1018154: the five lines of `uc:179-197`, with a plain apostrophe in 1018151 (module defect 8).
  - Wip checks before the GO review: D2 (an EventAI cast that fails on `IS_CASTING`), D3 (the hold before the fear), D4 (a command
    that resets another event's timer; none found), the menu with options only, `rows_lint` before compile.
  - Proof:
    - uc-sylvanas-fight green on i3 / w1, its R1 `expect_fail` lifted; uc-sylvanas-gossip still green there (GO3 under the
      conditions);
    - on i1 / i2 / w2 still green, with nothing doubled (1.7).

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | SY1 falls on no aggro; SY2-SY5, SY7, SY9, SY12 fall on a missing or early cast (all of them on a rows world today); SY4 falls when Multi-Shot waits a full repeat; SY6 falls on a Shoot in melee; SY8 falls on a cast or a swing in the pause; SY16 falls on no guard; GO1 falls on a missing window or an option; GO3 falls on an option with 83020 (a world where 80800 exists fails its premise instead). SY15's forbid could never fall, so it is not carded |
| 2. GM-set vs played | played: the clicks, the pull by sight, the fight, the walk back. GM-set: the hops, the reads, `.additem 83020` (FALLBACK: 83020 has no source in the world), the Clean hop |
| 3. places a player cannot reach | none: the Royal Quarter is a player's normal ground (an Alliance player walks in through the city); the fight's spot is a lab check of height only (7.4) |
| 4. which world | in the game: her `.npc aiinfo` class (W2) in every Setup; d6 / rows pinned by `depends` |
| 5. shortcut kills | none: she is never killed; nothing is cleared by AoE |
| 6. anchored windows | every window counts from a mark set by the act or by her own cast (`k`, `k2`, `g`, `a`, `b`, `b2`, `s`, `f`, `b3`, `r`) and ends inside its step; the 50 s to Fade is her own timer, read from a, and f is set by her cast, not counted |
| 7. scaled | none: the 50 s are waited out |
| 8. what the cards do not see | the E and U rows (section 3); module defects 1 and 4-11; Fade's path and where she stands (SY10, SY11: shots at f+1, f+6 and r+3) |
| 9. console errors | `forbid_err` from Setup; no `allow` is needed (her dead area check writes nothing); event 152's hour is kept out (5.1) |
| 10. staleness | `depends` = `modules/mod-zone-undercity/`, the R1 update, `trt:crates/trt/` |
| 11. Setup does only its subject | one hop per card, the same-level premise, the world read, the item and quest premises; no AoE clear (no trash in reach, and an AoE would hit her and Varimathras); the fight's spot keeps Varimathras and the guards out of sight |
| 12. the seat | Orko for the Horde content, One for the attack on the Horde's leader (4.1) |

## DECISIONS (for the reviewer; the default first)

1. R1's shape. **Default:** `EventAI` (8.2): the faded pause needs COMBAT_HOLD, and the after-Fade casts need a script on the
   Fade, which a spell list cannot say. W2's rows class becomes `CreatureEventAI`. Alternative: a spell list (as Thunder Bluff's
   Cairne), which leaves D3 open for good.
2. The Revantusk branch in R1. **Default:** port it (the conditions, the option, the scene, the texts), unreachable like the C++
   until 80800 exists, so the C++ can leave the core without losing it; TALK as a whisper (`datalong` 4) to the player, the
   nearest to `MonsterSayToPlayer`. Alternative: leave it out of R1 and record the branch as retired with module defect 3. Either
   way module defect 3 goes to the content's owner.
3. Her standing after the pause (D5, module defect 2). **Default:** keep the measured C++ (she stands still after the pause) and
   match it in R1 with SET_COMBAT_MOVEMENT off. Alternative: fix the C++ first (the 30 yd follow at the pause's end), then R1
   follows the fix and SY12's step is redone.
4. Varimathras in the fight. **Default:** keep him out by the spot 8 yd south of her (25.5 yd from him) and a wire forbid of his
   `attack start` as the premise. Alternative: FALLBACK `.die` on him in Setup and `.respawn` in Clean (he respawns in 86400 s
   otherwise), if lab point 7 shows he joins.
5. D4, the timers after the pause. **Default:** accept the rows' own phase after the first post-Fade casts (Black Arrow f+5,
   Multi-Shot f+7 by the release script); the cards read only those. Alternative: a core command that resets an EventAI event's
   timer, out of scope for a zone.
6. Module defect 1 (core). **Default:** a core PR on its own branch that measures from the home position (it changes Varimathras
   too). Alternative: drop the module's call and leave the core's case.
7. The fight's party. **Default:** One alone (every random-target spell works with one attacker). Alternative: One with Two, to
   read a random pick of Black Arrow and Multi-Shot across two targets; it adds a seat and proves nothing the module branches on.

## Counts

31 mechanic rows: M 15, E 7, U 9. 14 of the 15 M are read by the cards (W2 as the world proof); W1 has none (a log read).

| Class | Rows |
|---|---|
| M (15) | W1, W2, SY1-SY9, SY12, SY16, GO1, GO3 |
| E (7) | SY10, SY11, SY14, SY15, SY17, SY19, GO2 |
| U (9) | W3, SY13, SY18, GO4-GO9 |

D: 12:

| Class | Count | D |
|---|---|---|
| rows wrong | 2 | D1, D3 |
| accepted | 2 | D4, D8 |
| open | 2 | D2, D7 |
| equal on both | 6 | D5, D6, D9, D10, D11, D12 |

Module defects: 11 items: medium 2 (items 3, 5), low 5 (items 1, 2, 4, 6, 7), trivial 3 (items 8-10), doc 1 (item 11). Rows
defects: R1 (high, a rows wip package, ids 1018101-1018199).

Old cards: none of the module's; the run-id hits, the Shadowfang Keep card and Tirisfal Glades are kept untouched.

New cards: 2:

| Folder | Card | Lead |
|---|---|---|
| `Sylvanas-Gossip` | uc-sylvanas-gossip | Orko (Horde) |
| `Sylvanas-Windrunner` | uc-sylvanas-fight | One (Alliance) |
