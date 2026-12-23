# Thunder Bluff (map 1, zone 1638): the audit sheet

Opus 5.5, 2026-11-11 (EPIC10 zone sheet). Same structure as `test-cases/Teldrassil/SHEET.md`, `test-cases/Balor/SHEET.md`,
`test-cases/Orgrimmar/SHEET.md` and `test-cases/Hillsbrad-Foothills/SHEET.md`. the owner’s rule of 2026-11-02: a zone is done
like a dungeon, by its module and not by the flat cards; measure the C++ first, then make the rows identical (rows that differ from
the C++ are a rows defect unless the C++ is proven wrong, A16). Row ids (CA3, HO4 ...) are cited in the quotes of the cards to be
generated; D-numbers are the parity differences of section 1.6.

It covers the whole module `modules/mod-zone-thunder-bluff`: **two** registered names (`tb:175-190`).
- `npc_cairne_bloodhoof` for Cairne Bloodhoof 3057, the High Chieftain, has three hooks:
  - a combat AI `boss_cairne_bloodhoofAI`, with five spell timers and an area check that only logs;
  - a gossip hello that offers the Children's Week hoofprint option while quest 925 is incomplete;
  - a gossip select that makes the player cast Cairne's Hoofprint 23123 (the quest item 18643) and shows text 7014.
- `npc_saern_priderunner` for Saern Priderunner 8664 has a gossip hello only. It shows text 90151 and the quest list when quest
  3581 "Plainsrunning" is complete, text 90150 when it has failed, and nothing at all otherwise.

The sheet also covers the base data the script leans on: both templates and their one spawn each, quests 925 and 3581 and their
relations, the texts 7013 / 7014 / 90150 / 90151, the spells and item 18643, and Cairne's Honor Guards.

**Count:** 33 mechanic rows: M 22, E 4, U 7 (21 M read by the three new cards; W1 is a log read for the lab).
**Cards: 3** new (`tb-` prefix, none exist): tb-hoofprint, tb-saern, tb-cairne-fight. No old card touches the module.
**Rows: none exist.** On a rows world:
- Cairne is an `AggressorAI` (`ai_name` '', not `NO_AGGRO`): plain melee, no spell, no hoofprint option;
- Saern is a `ReactorAI` (`NO_AGGRO`): the core's default dialog.

**D: 12** (rows wrong 4, module wrong 2, accepted 1, open 2, equal on both 3). **Module defects: 8 items** (medium 1, low 1,
trivial 4, doc 2). **Rows defects: 1** (R1, high: the whole module; a rows wip package specified in 8.2, free id block
**3057001-3057099**).

**Lead faction (4.1):**
- tb-hoofprint and tb-saern play **Orko** (Horde: quest 925 is Horde only, Cairne and Saern are Thunder Bluff's, faction 104).
- tb-cairne-fight plays **One** with the companion **Two** (Alliance). The content is an attack on the Horde's High Chieftain:
  faction 104 is hostile to the Alliance only, so no Horde seat can start that fight.

Research only: no run, no MySQL, no lab, no trt.exe. Live-only facts are open checks in section 6; lab questions in section 7.

Sources:

- **C++** = `modules/mod-zone-thunder-bluff/` on fork/1181dev **0005e6066**, read by `git show`. This worktree is tc/tb-sheet off
  fork tc/cards-new-way a8e110c8c. The module's last change is bfc12d0a1. 243 lines in all:
  - `tb` = `src/thunder_bluff.cpp` (192), namespace `mod_zone_thunder_bluff` (`tb:26`):
    - header `tb:17-22`, with `SDComment: Quest support: 925` at `tb:20`;
    - spell enum `tb:35-43`: Cleave 15284, Mortal Strike 16856, Thunderclap 23931 (never cast), Uppercut 22916, Charge 22911,
      War Stomp 16727;
    - `boss_cairne_bloodhoofAI : public ScriptedAI` `tb:45-129`:
      - `Reset` `tb:53-60`: Cleave 10000, Mortal Strike 15000, Uppercut 5000, Charge 20000, War Stomp 0 (off);
      - `SpellHitTarget` `tb:62-66`: a hit by Charge sets War Stomp to 500 ms;
      - `UpdateAI` `tb:68-121`. No victim, no work (`tb:70-71`). Then, in order:
        - Cleave on the victim, again 10 s after a cast that is OK (`tb:73-79`);
        - Mortal Strike on the victim, again after 15 s (`tb:81-87`);
        - Uppercut on the victim, again after 20 s (`tb:89-95`);
        - Charge on `SelectAttackingTarget(ATTACKING_TARGET_RANDOM, 1)`, again after `urand(15000, 25000)` (`tb:97-106`). With no
          target, or a cast that is not OK, the timer stays expired and the check runs again on every update;
        - War Stomp on himself while its timer runs (`tb:108-117`);
        - melee (`tb:119`);
        - `EnterEvadeIfOutOfCombatArea(uiDiff)` (`tb:120`);
    - `GetAI_boss_cairne_bloodhoof` `tb:131-134`;
    - `GossipHello_npc_cairne_bloodhoof` `tb:136-147`:
      - with 925 `QUEST_STATUS_INCOMPLETE` it adds "I know this is rather silly but a young ward who is a bit shy would like your
        hoofprint." (action `GOSSIP_ACTION_INFO_DEF + 1`, `tb:138-139`);
      - if he is a quest giver, `PrepareQuestMenu` (`tb:141-142`);
      - `SEND_GOSSIP_MENU(7013)` (`tb:144`); returns true;
    - `GossipSelect_npc_cairne_bloodhoof` `tb:149-158`: on that action, `pPlayer->CastSpell(pPlayer, 23123, true)` (`tb:153`) and
      `SEND_GOSSIP_MENU(7014)` (`tb:154`). It returns true for every action (`tb:155`, `tb:157`);
    - `#define PLAINSRUNNING_QUEST 3581` and `#define SPIRIT_OF_THE_WIND 16618` (unused) at `tb:160-161`;
    - `GossipHello_npc_saern_priderunner` `tb:163-173`:
      - 3581 COMPLETE: `PrepareQuestMenu` + `SEND_GOSSIP_MENU(90151)` (`tb:165-169`);
      - 3581 FAILED: `SEND_GOSSIP_MENU(90150)` with no quest menu (`tb:170-171`);
      - any other status: nothing is sent. It returns true, so the core sends nothing either (`tb:172`);
    - `AddSC_thunder_bluff` `tb:175-190`:
      - "npc_cairne_bloodhoof": `GetAI`, `pGossipHello`, `pGossipSelect` (`tb:180-184`);
      - "npc_saern_priderunner": `pGossipHello` only, no `GetAI` (`tb:186-189`).
  - `ldr` = `src/mod_zone_thunder_bluff_loader.cpp` (22): the conf `mod-zone-thunder-bluff.Enable`, default true (`ldr:15`). It
    logs one of two lines:
    - "[mod-zone-thunder-bluff] disabled by mod-zone-thunder-bluff.Enable -- no script registered" (`ldr:17`);
    - "[mod-zone-thunder-bluff] Thunder Bluff's scripts registered from the module" (`ldr:21`).
  - `conf` = `conf/mod-zone-thunder-bluff.conf.dist` (12, `Enable = 1` at `conf:12`).
  - `readme` = `README.md` (17). The switch is described at `readme:11-15`: "the core gives the creatures their `ai_name`"
    (`readme:15`). Both `ai_name`s are '' (module defect 8).
- **Core** on fork/1181dev 0005e6066, read by `git show`:
  - `QuestHandler.cpp:86-117` (quest giver hello: `OnGossipHello` first); `:161-190` (the accept; a quest that can complete at once is
    completed at the accept, `:189-190`);
  - `NPCHandler.cpp:371-406` (gossip hello), `:408-...` (gossip select: the script first, else `Player::OnGossipSelect`);
  - `ScriptMgr.cpp:4609-4644` (`OnGossipHello`, `ClearMenus` before the script), `:4683-4726` (`OnGossipSelect`, the same);
  - `Player.cpp`:
    - `:1691-1712`, the timed-quest tick. A timed quest fails at 0 even when it is COMPLETE, unless it has the
      `EXPLORATION_OR_EVENT` special flag;
    - `:14045-14235` (`PrepareGossipMenu`: options by `npc_option_npcflag`; **a GM skips the conditions**);
    - `:14236-14280` (`SendPreparedGossip`). With no GOSSIP npc flag and a quest menu that is not empty, it opens the quest menu
      instead (`:14248-14254`). The text comes from `npc_gossip` by guid, or from the menu when the template has one
      (`:14270-14273`);
    - `:14282-14400` (`OnGossipSelect`: `action_script_id` into `gossip_scripts`; the source is the creature, the target the
      player);
    - `:14406-14450` (`GetGossipTextId`); `:14452-14521` (`PrepareQuestMenu`: a FAILED quest is not listed);
    - `:14523-...` (`SendPreparedQuest`: a single item opens directly);
    - `:14668-14711` (`CanAddQuest`: log space and source item only); `:14712-14790` (`CanCompleteQuest`);
    - `:14932-15012` (`AddQuest`, which starts the timer at `:14963`); `:15398-15430` (`FailQuest`);
  - `Commands/Commands.cpp`:
    - `:4110-4156` (`.quest add`: `AddQuest(nullptr)`, then complete when it can);
    - `:4228-4300` (`.quest status`: "Quest ID: %u - [%s] - Rewarded: %s (%s)" at `:4276`; the status words NONE / COMPLETE /
      INCOMPLETE / FAILED, `QuestDef.h:107-112`);
    - `:2954-2985` (`.aoedamage <damage> <range>`: every unit valid for an AoE within range of the player);
    - `:10715-10745` (`.npc aiinfo`: the AI class by `typeid`);
  - `ScriptedAI.cpp`:
    - `:76-84`, the base `UpdateAI`. It is the only `ScriptedAI` path that runs a spell list, and Cairne's override never calls it;
    - `:294-342`, `EnterEvadeIfOutOfCombatArea`. It runs every 2.5 s with a victim. The map-532 leash does not apply. For an entry
      with no case it does `sLog.outError("EnterEvadeIfOutOfCombatArea used for creature entry %u, but does not have any
      definition.")` and returns false (`:336-338`);
  - `Creature.cpp:3030-3110` (`SelectAttackingTarget`: a position at or past the list's size gives null), `:3558-3559` (the guard
    call at combat start, `SUMMON_GUARD`);
  - `CreatureAISelector.cpp:37-106` (the script's `GetAI` first, then `ai_name`, then by permit); `AggressorAI.cpp:25-32`,
    `:34-57`, `:60-67` (it runs a spell list); `ReactorAI.cpp:26-32`;
  - `ScriptMgr.h:144-148` (`CAST_SPELL` 15), `:1264` (`SF_GENERAL_SWAP_INITIAL_TARGETS` 0x01), `:2247` (`CF_TRIGGERED`),
    `:2269-2280` (`TARGET_T_HOSTILE` 1, `TARGET_T_HOSTILE_RANDOM_NOT_TOP` 5);
  - `Conditions.h` / `Conditions.cpp`: QUESTTAKEN 9 (`value2` 0 any, 1 incomplete, 2 complete; `:316-319`), QUEST_NONE 22 (not
    current and not rewarded, `:404-408`: true for NONE **and** FAILED), SCRIPT_LOADED 62.
- **World** (`sql/` on fork/1181dev 0005e6066, read as files):
  - `w0510` = `database_updates/world/20260510092659_world.sql` (creature_template, REPLACE; no later update touches 3057 or 8664):
    - Cairne Bloodhoof **3057** 'High Chieftain' (`w0510:4560`): level 63, 999300 hp, faction 104, **`npc_flags` 2** (quest
      giver only), **`gossip_menu_id` 0**, scale 1.62, rank 3, damage 1489-1610, detection 20 yd, `unit_flags` 4160 (0x40 | PVP
      0x1000), racial leader, `flags_extra` 557064 (PVP 0x80000 | `CHASE_GEN_NO_BACKING` 0x8000 | `SUMMON_GUARD` 0x8),
      `ai_name` '', `spell_list_id` 0, `script_name` 'npc_cairne_bloodhoof';
    - Saern Priderunner **8664** (`w0510:7954`): level 50, faction 104, `npc_flags` 2, `gossip_menu_id` 0, `unit_flags` 4608
      (PVP | `IMMUNE_TO_NPC`), `flags_extra` 524298 (PVP | `SUMMON_GUARD` | `NO_AGGRO`), `ai_name` '', `script_name`
      'npc_saern_priderunner';
    - Honor Guard 3083 (`w0510:4583`): level 60, 6714 hp, faction 105, detection 18 yd, `ai_name` '' (an `AggressorAI`);
    - Bluffwatcher 3084 (`w0510:4584`): level 55, 6085 hp, faction 105, `GUARD`, `EventAI`, `npc_guard_emote`;
    - Jorn Skyseer 3387 (`w0510:4863`), the giver of 3581, at Camp Taurajo; Orcish Orphan 14444 (`w0510:10148`), the giver and
      ender of 925, summoned by its whistle, with no spawn.
  - `cre` = `base/tw_world_creature.sql:58`:
    - Cairne: guid **26895**, map 1, -1209.64 -112.698 163.882, o 1.5708, respawn 86400 s, still;
    - Saern: guid **26660**, -1408.02 -143.932 159.337, respawn 250 s, still;
    - around Cairne, within 45 yd of him:
      - five Honor Guards 3083, at 6.5 / 6.9 / 15.7 / 15.8 / 25.0 yd (24681, 24679, 24683, 24680, 24684), respawn 250 s;
      - four Bluffwatchers 3084, at 30.6 / 31.0 / 39.5 / 39.9 yd (24704, 24687, 24692, 24701);
      - event-only units: Kwee Q. Peddlefeet 16075, guids 3485 and 2359 (events 8 and 114, `gec:39`), and Thunder Bluff
        Revelers 15719, guids 211999-212002 (events 34 and 38);
    - around Saern, within 37 yd: a quest dummy (60053, faction 35) and Melor Stonehoof 3441, Kon Yelloweyes 5599 and Henen
      Ragetotem 6393 (faction 83, `NO_AGGRO`). Nothing is hostile to a Horde player.
  - `gec` = `base/tw_world_game_event_creature.sql:39`. `gecd` = `base/tw_world_game_event_creature_data.sql:44`: (26660, 8664,
    `spell_start` 26870, event 8). That is base event data, not the module's.
  - `rel` = `database_updates/world/20260507184157_world.sql`:
    - Cairne ends 775, 776, 7061, 40391, 41979, 41981, 41982, 42071 (`rel:1019-1026`) and gives 776, 41980, 41982, 42072
      (`rel:7186-7189`);
    - Saern ends 3581 (`rel:2491`); Jorn gives 3581 (`rel:7309`);
    - 14444 gives 925 (`rel:9459`) and ends it (`rel:3375`).
  - `w0507` = `database_updates/world/20260507165648_world.sql` (quest_template); `w0511` = `20260511154529_world.sql` (text
    updates `w0511:4404` for 925, `:9669` for 3581):
    - **925** "Cairne's Hoofprint" (`w0507:1878`): Children's Week (ZoneOrSort -284), level 10 / 60, **Horde races (434)**,
      PrevQuestId 915, next 5502. It asks for item 18643 x1 (`ReqItemId1`, `ReqSourceId1`), with no source item and no start or
      complete script. The objective reads "Travel to Thunder Bluff to see about getting Cairne Bloodhoof's hoofprint for your
      ward.";
    - **3581** "Plainsrunning" (`w0507:2931`): level 40 / 60, **Tauren only (RequiredRaces 32)**, **LimitTime 390**, PrevQuestId
      3580, **no objective**, QuestFlags 0, SpecialFlags 0, RewSpell 12566, RewSpellCast 12821. It reads "Speak to Saern
      Priderunner to learn the Plainsrunning skill.";
    - 3580 "Plains To Run, Sky To See" (`w0507:2930`): Tauren only, next 3581, RewSpellCast **16618** (Spirit of the Wind),
      ended at Jorn;
    - Cairne's other quests are all Horde (434): 41979-41982 (level 24-28, PrevQuestId 0), 42071 / 42072 (50-56), 775 / 776 (the
      Tauren chain, Prev 773 / 775), 7061 (Winter Veil), 40391.
  - `nt` = `base/tw_world_npc_text.sql:54`: 7013 is broadcast 9667, 7014 is 9671, 90150 is 90150, 90151 is 90151.
  - `ng` = `base/tw_world_npc_gossip.sql:39`: (26895, 7013), so Cairne's default text on a rows world is 7013 already. Saern has
    no row.
  - `gm` = `base/tw_world_gossip_menu.sql:41`: 5851 is text 7013 and has no option; no template uses it.
  - `gmo` = `base/tw_world_gossip_menu_option.sql:52`: menu 0, the defaults by npc flag (the quest giver option, `option_id` 2,
    npcflag 2, adds no line).
  - `bt` = `base/tw_world_broadcast_text.sql:50`:
    - 9667 "Greetings young one, and welcome to Thunder Bluff...";
    - 9671 "Ah, a young warrior to be no doubt! I take it you are participating in Children's Week...";
    - 90150 "Hmm, young one, I sense no Blessing of the Spirit of the Wind within you. ... Did you speak to Jorn Skyseer or you
      were chasing the winds in the Barrens?";
    - 90151 "Imagine yourself racing across the plains...".
  - `st` = `base/tw_world_spell_template.sql`:
    - 23123 Cairne's Hoofprint (`:17926`): CREATE_ITEM 18643, triggered here;
    - 16618 Spirit of the Wind (`:12848`); 12566 / 12821 Plainsrunning (`:9827`, `:10056`); 15284 Cleave (`:11788`);
    - 16727 War Stomp (`:12946`): a stun around himself;
    - 16856 Mortal Strike (`:13067`); 22911 Charge (`:17723`, `rangeIndex` 95, effects 96 / 58 / 6);
    - 22916 Uppercut (`:17728`, a knockback); 23931 Thunderclap (`:18617`).
    - The ranges come from the client's SpellRange store, not from SQL. Charge's minimum range is an assumption (lab point 5).
  - `it` = `database_updates/world/20260505222630_world.sql:12593`: item 18643 "Cairne's Hoofprint", class 12 (quest), max count 1,
    bonding 4.
  - `fac` = `base/tw_world_faction_template.sql:51`: 104 = our 4, friendly 4, **hostile 2** (the Alliance); 105 = hostile 10.

## 1. Inventory

### 1.1 Units, quests, texts (map 1)

| Entry | Name | Facts | Spawn | AI on a C++ world | AI on a rows world |
|---|---|---|---|---|---|
| 3057 | Cairne Bloodhoof | level 63 elite boss, 999300 hp, faction 104 (hostile to the Alliance), quest giver only (2), `SUMMON_GUARD`, detection 20 yd (`w0510:4560`) | 26895 on the Elder Rise, 86400 s (`cre`) | `boss_cairne_bloodhoofAI` | `AggressorAI` (no spell list today) |
| 8664 | Saern Priderunner | level 50, faction 104, quest giver (2), `NO_AGGRO` (`w0510:7954`) | 26660, 250 s (`cre`) | `ReactorAI` (no `GetAI`, `tb:186-189`) | `ReactorAI` |
| 3083 | Honor Guard | level 60, 6714 hp, faction 105 (hostile to the Alliance), aggro 18 yd (`w0510:4583`) | five within 25 yd of Cairne, 250 s | core | core |
| 925 (quest) | Cairne's Hoofprint | Horde, Children's Week, asks for 18643 x1, from and to the Orcish Orphan (`w0507:1878`, `rel`) | | completable at Cairne | **not completable** (no option, no item; R1) |
| 3581 (quest) | Plainsrunning | Tauren only, no objective, 390 s timer, from Jorn to Saern (`w0507:2931`, `rel`) | | complete at the accept, failed at 390 s | the same (core) |
| 7013 / 7014 / 90150 / 90151 | the four texts | `nt:54`, `bt:50` | | sent by the C++ | 7013 by `npc_gossip` (`ng:39`); the rest none (R1) |
| 23123 / 18643 | the hoofprint spell and item | `st:17926`, `it:12593` | | cast at the select | none (R1) |

Out of scope: the orphan's chain (915, 5502 and the whistle), Jorn's 3580, and the event-only units of `cre`. No gameobject,
areatrigger or event of the zone is named by the module.

### 1.2 The way in

Thunder Bluff is map 1; a Horde seat hops in with `.go creature <guid>`. Cairne stands on the Elder Rise with five Honor Guards
round him. Saern stands 201 yd west of him on another rise (-1408.02 -143.932, 4.5 yd lower). Each card hops once to its subject.
tb-saern hops to Cairne first, for the world proof (W2; Saern's class is the same on both worlds), and gives a `setup_reason` for
the second hop.

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the module's startup line | `ldr:17` / `ldr:21` | none (not loaded) or `ldr:17` (Enable 0) | the world log at start: a log read for the lab (6.8) | M | n/a | none |
| W2 | Cairne's AI class tells the worlds apart | `boss_cairne_bloodhoofAI` (`tb:131-134`, `CreatureAISelector.cpp:44-46`) | `EventAI` (`ai_name` 'EventAI' on 3057, update 20261116140000; before it an `AggressorAI`) | `.npc aiinfo` with Cairne selected, the reply waited for; the class is the premise of every C++ / rows expectation and is recorded | M | differs by design (the proof) | all three (Setup) |
| W3 | the module unloaded while running | the made AI stays until he is made again; the gossip hooks stop at once | the rows act from the next hello / creation | none: `module unload` is a console command | U | D11 | none |

### 1.4 Cairne in combat, "CA"

| # | Mechanic | C++ | Rows (today; after R1) | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| CA1 | he aggroes an Alliance player in 20 yd by sight and melees | `ScriptedAI` sight aggro, `tb:119` | `AggressorAI.cpp:34-57`, `:66` | wire `attack start by 3057 on` One g..g+4 after `.gm off` (mark a); `mn 3` of his melee hits on One in the combat log a..a+12 | M | = | tb-cairne-fight |
| CA2 | Uppercut 22916 at 5 s, then every 20 s, on the victim | `tb:57`, `tb:89-95` | event 305703, precise 5000 / 20000 ms (update 20261116140000) | wire `spell 22916 by 3057` a+4..a+7 `mn 1`, and again a+24..a+27 | M | D1 | tb-cairne-fight |
| CA3 | Cleave 15284 at 10 s, then every 10 s | `tb:55`, `tb:73-79` | event 305701, precise 10000 ms (update 20261116140000) | `spell 15284 by 3057` a+9..a+12 and a+19..a+22 | M | D1 | tb-cairne-fight |
| CA4 | Mortal Strike 16856 at 15 s, then every 15 s | `tb:56`, `tb:81-87` | event 305702, precise 15000 ms (update 20261116140000) | `spell 16856 by 3057` a+14..a+17 | M | D1 | tb-cairne-fight |
| CA5 | no Charge while one attacker is on his list | `tb:99` (position 1 of a list of one is null, `Creature.cpp:3030-3110`) | none; after R1 `TARGET_T_HOSTILE_RANDOM_NOT_TOP` finds none either | forbid `start 22911 by 3057` / `spell 22911 by 3057` a..a+28 (the timer is due at a+20) | M | = (D8) | tb-cairne-fight |
| CA6 | the expired Charge fires as soon as a second attacker is on his list, on a random attacker that is not the top one | `tb:97-106` | none; R1 slot 4, target type 5 | `spell 22911 by 3057` t..t+3 after Two's first act on him (mark t; mark c at the Charge) | M | D1, D9 | tb-cairne-fight |
| CA7 | War Stomp 16727 0.5 s after the Charge hits | `tb:62-66`, `tb:108-117` | event 305705 (hit of 22911) arms 305706 at 500 ms, precise (update 20261116140000) | `spell 16727 by 3057` c+0.3..c+1.0 `mn 1`; none before c | M | D1, D2 | tb-cairne-fight |
| CA8 | the next Charge 15-25 s after a Charge | `tb:102` | none; R1 repeat 15-25 s | `spell 22911 by 3057` c+14..c+27 `mn 1`; none in c+1..c+14 | M | D1 | tb-cairne-fight |
| CA9 | in combat the area check logs an error every 2.5 s and never evades | `tb:120`, `ScriptedAI.cpp:294-342` | none (`AggressorAI` has no such call) | console forbid "EnterEvadeIfOutOfCombatArea used for creature entry 3057" in the Errors step's 6 s of fight | M | D3 | tb-cairne-fight |
| CA10 | Thunderclap 23931 | named, never cast (`tb:39`) | none | none: no world casts it, so a forbid could never fall | U | = | none |
| CA11 | an evade resets his timers to the first values | `ScriptedAI` evade -> `Reset` `tb:53-60` | after R1 the spell list restarts from its initial delays | none: a second pull doubles the card for a read of the same timers | E | = | none |
| CA12 | the guard call at combat start on an Alliance player | `Creature.cpp:3558-3559` | the same; EventAI also calls guards on sight before the pull (`CreatureEventAI.cpp:1472-1475`) | none: the Bluffwatchers 30-40 yd off come on both worlds, and the card cannot tell whose call brought one | E | = | none |

### 1.5 The hoofprint and Saern, "HO" and "SA"

| # | Mechanic | C++ | Rows (today; after R1) | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| HO1 | his click opens a gossip window with text 7013 and his quests | `tb:141-144` | today: no GOSSIP flag, so the quest list opens instead when Orko has a quest at him (`Player.cpp:14248-14254`), else a gossip with 7013 (`ng:39`); after R1 (`npc_flags` 3, menu 3057001) a gossip with 7013 | Lua `GossipFrame` shown within 2 s of the click; `GetGossipText()` holds "welcome to Thunder Bluff" (unverified) | M | D4 | tb-hoofprint |
| HO2 | with no 925 in the log there is no hoofprint option | `tb:138` | no option (today none at all; after R1 the condition) | `GetNumGossipOptions()` 0 | M | = | tb-hoofprint |
| HO3 | with 925 incomplete the option is there | `tb:138-139` | **none** (R1: option 0 of 3057001 under condition 3057001) | `GetNumGossipOptions()` 1 within 2 s of the click (the text "a young ward" unverified) | M | D5 | tb-hoofprint |
| HO4 | the select: the player casts 23123 on himself, 18643 lands in the bags, 925 turns COMPLETE | `tb:151-153` | **none** (R1: `gossip_scripts` 3057001) | wire `spell 23123 by player` s..s+2; Lua `GetItemCount(18643)` 1 by s+3; `.quest status 925` "[COMPLETE]" s+1..s+4 | M | D5, D10 | tb-hoofprint |
| HO5 | after the select he shows text 7014 | `tb:154` | **none** (R1: `action_menu_id` 3057002) | `GetGossipText()` holds "young warrior to be" s..s+2 (unverified) | M | D5, D12 | tb-hoofprint |
| HO6 | with 925 complete the option is gone | `tb:138` | none (after R1 the condition's `value2` 1) | a fresh click at s+5: `GetNumGossipOptions()` 0 | M | = | tb-hoofprint |
| HO7 | the item destroyed, 925 falls back to incomplete and the option is back | `tb:138` on the next click | after R1 the same | none: a second round of HO3 / HO4 for no new branch | E | = | none |
| HO8 | any other action is answered with true and no reply | `tb:157` | none | none: his menu offers no other action | U | = | none |
| HO9 | 925 itself: the orphan, the event, 915 before it | not the module (`w0507:1878`) | the same | none: the card puts 925 in the log by FALLBACK `.quest add` | U | = | none |
| SA1 | with 3581 not taken, the click on Saern opens nothing | `tb:163-173` (falls through, returns true) | today the core's default text (`ReactorAI`, menu 0, no quest); after R1 90150 (QUEST_NONE) | the planned behaviour after module defect 2 is fixed: `GetGossipText()` holds "I sense no Blessing" (unverified) within 2 s of the click | M | D6 | tb-saern |
| SA2 | 3581 has no objective: it is COMPLETE as soon as it is in the log | `QuestHandler.cpp:189-190`, `Commands.cpp:4110-4156` | the same (core) | `.quest status 3581` "[COMPLETE]" q..q+2 after `.quest add 3581` (mark q) | M | = | tb-saern |
| SA3 | with 3581 COMPLETE: text 90151 and 3581 in his list | `tb:165-169` | today the reward window opens at once (one quest, no GOSSIP flag, `Player.cpp:14248-14254`, `:14523`); after R1 the C++'s window | `GossipFrame` shown; `GetGossipText()` holds "Imagine yourself racing" (unverified); `GetNumGossipActiveQuests()` 1 | M | D7 | tb-saern |
| SA4 | 390 s after the add, 3581 fails, although it is COMPLETE | `Player.cpp:1691-1712` (SpecialFlags 0) | the same (core) | `.quest status 3581` "[COMPLETE]" at q+380; "[FAILED]" at q+393 (mark f) | M | = | tb-saern |
| SA5 | with 3581 FAILED: text 90150 and no quest | `tb:170-171`; `PrepareQuestMenu` lists no FAILED quest | today the default text; after R1 90150 (QUEST_NONE is true for FAILED) | `GetGossipText()` holds "I sense no Blessing" (unverified); `GetNumGossipActiveQuests()` 0 | M | D7 | tb-saern |
| SA6 | with 3581 rewarded, the click opens nothing | `tb:172` | the default text; after R1 the default text (no condition is true) | none: the seat would have to turn 3581 in and learn the skill for good | E | D6 | none |
| SA7 | the turn-in teaches Plainsrunning (12821 -> 12566) | core (`w0507:2931`) | the same | none: not the module's, and it would spend the seat (SA6) | U | = | none |
| SA8 | Spirit of the Wind 16618 is named and never checked | `tb:161` | none | none: nothing reads it | U | = | none |
| SA9 | Saern's AI: no `GetAI`, so `ReactorAI` on both worlds | `tb:186-189`, `ReactorAI.cpp:26-32` | the same | none: friendly to the seat, and `NO_AGGRO` | U | = | none |

### 1.6 Parity differences (D)

| D | What differs | C++ | Rows | Kind | Seen by |
|---|---|---|---|---|---|
| D1 | Cairne's five spells | `tb:53-117` | **none**: an `AggressorAI` with no spell list | **rows wrong**, R1 | CA2-CA4, CA6-CA8 |
| D2 | the War Stomp moment | 500 ms after the Charge **hits** (`tb:62-66`) | R1: the Charge slot's `scriptId` runs a `generic_scripts` CAST 16727 with delay 1 s (the script `delay` column counts whole seconds) after the **cast** | **accepted** (DECISIONS 2): no row hears a spell hit; the window CA7 holds both | CA7 |
| D3 | the error line every 2.5 s in combat | `tb:120` | none | **module wrong**, module defect 1 | CA9 |
| D4 | the first dialog | always a gossip window with 7013 and his quests | today the quest list alone when the seat has a quest at him (`npc_flags` 2) | **rows wrong**, R1 (`npc_flags` 3, menu 3057001) | HO1 |
| D5 | the hoofprint option, the cast, the item, 7014 | `tb:136-158` | **none**: 925 can never be completed at Cairne | **rows wrong**, R1 | HO3-HO5 |
| D6 | Saern's click with 3581 not taken (or rewarded) | nothing at all | the default text today; 90150 after R1 | **module wrong**, module defect 2 (DECISIONS 3): the click must answer; after the fix both show 90150 | SA1, SA6 |
| D7 | Saern's dialogs for COMPLETE and FAILED | 90151 with the quest; 90150 | the reward window at once; the default text | **rows wrong**, R1 | SA3, SA5 |
| D8 | the Charge's target | position 1 at random, never the top | `TARGET_T_HOSTILE_RANDOM_NOT_TOP` 5 | **equal on both** | CA5, CA6 |
| D9 | the Charge with no valid target or a cast that is not OK | retried on every update until it can (`tb:97-106`) | how a spell list slot retries is not read here | **open**: a wip check of `UpdateSpellsList` before R1's GO | CA6 |
| D10 | who casts 23123 | the player on himself, triggered (`tb:153`) | R1: CAST_SPELL 15 with `SF_GENERAL_SWAP_INITIAL_TARGETS` and `CF_TRIGGERED` (the player the source, himself the target) | **equal on both** by R1's spec; the loader check of that flag pair is a wip check | HO4 |
| D11 | the module unloaded at run time | the module's AI and hooks | the rows act from the next hello / creation | **equal on both** by design | W3 |
| D12 | the window after the select | 7014 alone (`ClearMenus` before the select, `ScriptMgr.cpp:4683-4726`) | R1's `action_menu_id` 3057002 sends 7014; whether `PrepareGossipMenu` lists his quests again under it is not read here | **open**: a wip check (if it lists them, the read is still 7014) | HO5 |

### 1.7 Under the loaded module (what the R1 rows do on a C++ world)

| R1 writes (8.2) | Acts on a C++ world? | Why |
|---|---|---|
| `creature_template` 3057 `spell_list_id` 3057001 | no | Cairne's `UpdateAI` override never calls `UpdateSpellsList` (only the base `ScriptedAI::UpdateAI` does, `ScriptedAI.cpp:76-84`) |
| `creature_spells` 3057001 and `generic_scripts` 3057020 | no | no spell list runs (above), so the slot script never runs |
| `npc_flags` 3 (GOSSIP added) on 3057 and 8664 | yes: the client sends a gossip hello instead of a quest giver hello | both reach `OnGossipHello`, so the script answers the same (`NPCHandler.cpp:371-406`, `QuestHandler.cpp:86-117`) |
| `gossip_menu_id` 3057001 / 3057010, the menus, the option, `gossip_scripts` 3057001, the conditions | no | the scripts send their own menus and return true for hello and select, so `PrepareGossipMenu` and `Player::OnGossipSelect` never run |

Verdict: nothing doubles, and no row needs a SCRIPT_LOADED gate. R1 changes no AI, so W2 stays the proof after it.

## 2. Existing cards (read)

None touches the module. I searched trt `Claude outputs/karty/test/*.toml` (433 files) and `test-cases/**` (this worktree). The
search terms were Cairne, Saern, Priderunner, Bloodhoof, `npc_cairne`, `npc_saern`, 3057, 8664, 26895, 26660, 925, 3581, 18643,
23123, 7013, 7014, 90150, 90151, Plainsrunning, Hoofprint and Thunder Bluff:
- `karty/test/a30-d6.toml`, `a30w1-arachnid.toml`, `a30w1c-arachnid.toml`: `walk_to [3135.0, -3580.0]`. These are Naxxramas
  coordinates, not the module's units. **Keep**, untouched.
- `test-cases/Mulgore/` (`mu_cards.py`, `Plains-Vision`, `Skorn-Whitecloud`, its SHEET and REVIEW) names the Thunder Bluff guards
  (Bluffwatcher 3084) and Bloodhoof Village as the neighbours of another module (mod-zone-mulgore). **Keep**, untouched.

Nothing to rewrite or delete.

## 3. Gap classes (every E and U line)

- **E** (4):
  - CA11 (a second pull for the same timers);
  - CA12 (the guards come on both worlds, and whose call brought one cannot be told);
  - HO7 (a second hoofprint round);
  - SA6 (the rewarded branch spends the seat).
- **U** (7): W3 (a console command), CA10 (a forbid that cannot fall), HO8 (no such action), HO9 (not the module), SA7 (core, and it
  spends the seat), SA8 (dead define), SA9 (`ReactorAI` on both).
- **M without a card** (1): W1, a log read for the lab (6.8).

## 4. Party

- tb-hoofprint and tb-saern: **Orko** alone (`group = false`; a Horde lead plays alone, the bots are Alliance). Orko is level 60,
  so he meets no hostile in Thunder Bluff.
- tb-cairne-fight: **One** with the companion **Two** in a group (`[env] party = ["Two"]`). Two is the second unit on Cairne's
  threat list (CA6).
- `.god on` in every Setup. GM is used only for the hops, the reads, the AoE clear and the FALLBACK quest moves. Every
  dialog read is made with **GM off**: a GM skips the gossip conditions (`Player.cpp:14045-14235`), so with GM on, a rows world
  after R1 would show the option whatever the quest status is.

### 4.1 Character and faction

The rule: the lead is of the content's faction. For a Horde player the masks of `fac:51` are 4; for an Alliance player, 2.

| Unit / quest | Gate | For Orko (Horde) | For One (Alliance) | Cite |
|---|---|---|---|---|
| Cairne 3057 (faction 104) | hostile 2 | friendly: gossip and quests | hostile: no gossip; he can be attacked | `w0510:4560`, `fac:51` |
| Saern 8664 (faction 104) | hostile 2 | friendly: gossip | hostile | `w0510:7954` |
| Honor Guards 3083, Bluffwatchers 3084 (105) | hostile 10 | friendly | hostile: they attack by sight in 18 yd | `w0510:4583-4584` |
| 925 | RequiredRaces 434 | a Horde quest; FALLBACK `.quest add`, because the orphan, the event and 915 are not the module | refused | `w0507:1878` |
| 3581 | RequiredRaces 32 | an Orc cannot take it from Jorn; FALLBACK `.quest add` (`CanAddQuest` skips race, `Player.cpp:14668-14711`). Saern's hook reads only the status | refused, and Saern is hostile | `w0507:2931` |

Per card:
- **tb-hoofprint. Lead faction: Orko** (Horde). 925 is a Horde quest, and Cairne talks only to the Horde. Rogo would do the same;
  Orko is the default Horde lead.
- **tb-saern. Lead faction: Orko** (Horde). Saern is a Thunder Bluff NPC, friendly only to the Horde, and his hook reads a Horde
  quest. No seat is a Tauren, so the quest comes by FALLBACK `.quest add`; the hook reads the status alone (`tb:165`, `tb:170`).
- **tb-cairne-fight. Lead faction: One** (Alliance) with Two (Alliance). The content is a fight with the Horde's High Chieftain.
  Faction 104 is hostile to the Alliance only, so a Horde seat cannot attack him (the Hillsbrad HG4 lesson). Pali would do the same
  as One; One is the default Alliance lead.

## 5. Card plan (3 cards)

| Card | Folder | Lead | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|---|
| tb-hoofprint | `Hoofprint` | Orko | i1 / i2 / w2 | i3 / w1 | Setup; Without; Add; Hoofprint; After; Clean | W2, HO1-HO6 | about 1 min |
| tb-saern | `Saern-Priderunner` | Orko | i1 / i2 / w2 | i3 / w1 | Setup; None; Complete; Lapse; Failed; Clean | W2 (Cairne's), SA1-SA5 | about 7.5 min |
| tb-cairne-fight | `Cairne-Bloodhoof` | One + Two | i1 / i2 / w2 | i3 / w1 | Setup; Alone; Pair; Errors; Clean | W2, CA1-CA9 | about 2 min |

There is one card per mechanic group for both modes, and no `-cpp` twin. A card tells the modes apart by W2's class, read in its
Setup.

`expect_fail` per world. Each one names its defect and is lifted when the fix is applied and its run is green:

| Card | i1 / i2 / w2 (C++) | i3 / w1 (rows) |
|---|---|---|
| tb-hoofprint | none | `["Hoofprint"]` (R1: HO3-HO5); Without and After are green today |
| tb-saern | `["None"]` (module defect 2: the click is silent) | `["None", "Complete", "Failed"]` (R1); Lapse is green (core) |
| tb-cairne-fight | `["Errors"]` (module defect 1) | `["Alone", "Pair"]` (R1: CA2-CA4, CA6-CA8); Errors is green |

Expected:
- **C++ today:** green, except the expect-failed steps above.
- **Rows today:** red where listed; the rest green.
- **After R1 and the module fixes 1 and 2:** green on both.

No `expect_fail` sits on a step that is "nelze posoudit" by its premise. The premises (W2's class, the quest status before a read,
GM off) are separate checks.

**Split across worlds:** yes. Each card is one file, run on a C++ world and on a rows world; map 1 is per world, so the runs share
nothing. **Within one world:**
- tb-hoofprint and tb-saern both read Cairne (W2) but change nothing on him, so they may run together;
- tb-cairne-fight must not run while another card stands at Cairne. His fight and its guard call reach everyone on the Elder
  Rise, and its AoE clear kills the Honor Guards for 250 s.

**Cut into sub-cards:**
- the fight is one card: every timer counts from one pull, and Pair needs Alone's expired Charge;
- Saern's FAILED branch stays in tb-saern: the 390 s wait is real time, and splitting it would only repeat the add (DECISIONS 4).

### 5.1 Card spec

Build them with a generator `test-cases/Thunder-Bluff/tb_cards.py`, in the style of `test-cases/Orgrimmar/og_cards.py` and
`test-cases/Teldrassil/td_cards.py` (the `.npc aiinfo` read waited for, the marks and the `within` windows, the gossip reads).

Each card's `[card]`:
- `dungeon = "Thunder Bluff"`, `family = "tb"`, `suites = ["Thunder-Bluff"]`, `covers = ["modules/mod-zone-thunder-bluff/"]`;
- `depends` = `core:modules/mod-zone-thunder-bluff/`, the rows update `rows:<stamp of tb-rows>` (once R1 has its dated update),
  and `trt:crates/trt/`;
- the setup lists: tb-hoofprint `[setup] quests_absent = [925]`, tb-saern `[setup] quests_absent = [3581]`;
- a header comment that names:
  - the C++ run (i1 / i2 / w2) and the rows run (i3 / w1);
  - the world proof (W2);
  - the `expect_fail`s with their defects;
  - the lead faction line;
- `trash`: tb-hoofprint and tb-saern `n/a` (no hostile to a Horde seat, `trash_why`); tb-cairne-fight `clear` (the five Honor
  Guards, by AoE).

Quotes cite the row ids. English text. No task ids in code comments.

Rules every card keeps:
- **Setup = the shortest legal way to the subject:**
  - `.gm on`, `.god on`, one `.go creature <guid>` (or `.go xyz` for the fight), wait 8 s;
  - `.gps` and the same-level premise (|dz| < 3, within 15 yd of the subject);
  - `TargetByName` (a frame late, then re-read), then `.npc aiinfo` with the class as the W2 premise;
  - the quest premises, then `ClearTarget()` and `.gm off`.
  - `forbid_err` from Setup.
- **A hop that lands on a hostile pulls it in the Setup** (even a low-level mob pulls a level 60 in 5 yd). The two Horde cards land
  on friendly ground only. The fight card lands under `.gm on`, clears the Honor Guards by AoE first, and lets Cairne pull only
  after `.gm off` (mark g).
- **GM off before every dialog read, and every wire `seen` window starts at least 2 s after `.gm off`.** A GM in GM mode is sent
  what a player is not (`GameObject.cpp:1278-1284`), and the client drops it only at the next visibility pass (about 2 s).
- **A quest's server state is read by `.quest status <id>` ("Quest ID: N - [COMPLETE]", `Commands.cpp:4276`).** Never use
  `.quest complete` as a premise: it leaves spell-cast counters at 0. `.quest add` is the FALLBACK way in for both quests (4.1).
  Its effect is read back by `.quest status` (925 "[INCOMPLETE]", 3581 "[COMPLETE]").
- **The client is benilla.** These are assumptions, each read marked unverified until a first run records it (lab point 2):
  - the gossip text substrings ("welcome to Thunder Bluff", "young warrior to be", "Imagine yourself racing", "I sense no
    Blessing");
  - the option's title and the quest title "Plainsrunning";
  - the speaker strings in the combat log.

  The judged reads are the option and quest counts, `.quest status`, `GetItemCount(18643)` and the wire `spell <id> by <entry>`
  records.
- **A chat `forbid` needs a chat line inside its window.** Each such window carries a `.gps` reply as its own premise, so an empty
  chat log cannot pass as green.
- **Played where a player can:**
  - the dialogs by `{ click = <guid> }`, then `SelectGossipOption(1)` and `CloseGossip()`;
  - the fight by `AttackTarget()` and Two's own act (lab point 4).

  The quests stay in the log until Clean; nothing is turned in (SA6, SA7).
- **Every window hangs on a mark set by the act and ends inside its step** (`k`, `s`, `q`, `f`, `g`, `a`, `t`, `c`, `e`). Lua
  clocks are cleared per step, and each step has its own premise.
- Do not run between 02:00 and 03:00 (event 152's console errors redden `forbid_err`).

Per card:

- **tb-hoofprint** (Cairne 26895). Lead faction: Orko (Horde). 925 is Horde only, and Cairne talks to the Horde alone.
  - **Setup.** `.go creature 26895`; the same-level premise; `.npc aiinfo` (W2); `.quest status 925` "[NONE]" and
    `GetItemCount(18643)` 0. If 18643 is in the bags, FALLBACK `.additem 18643 -1`, then read it again.
  - **Without.** GM off. Click Cairne (mark k). `GossipFrame` shown k..k+2 (HO1, C++ only: on a rows world today the quest list may
    open, D4). `GetNumGossipOptions()` 0 (HO2). `CloseGossip()`.
  - **Add.** FALLBACK `.quest add 925` with Orko selected. `.quest status 925` "[INCOMPLETE]" (premise).
  - **Hoofprint.** Click Cairne. `GetNumGossipOptions()` 1 (HO3). `SelectGossipOption(1)` (mark s). Then read:
    - wire `spell 23123 by player` s..s+2;
    - `GetItemCount(18643)` 1 by s+3;
    - `.quest status 925` "[COMPLETE]" s+1..s+4 (HO4);
    - `GetGossipText()` holds "young warrior to be" s..s+2 (HO5).
    - `CloseGossip()`.
  - **After.** Click again at s+5. `GossipFrame` shown, `GetNumGossipOptions()` 0 (HO6). `CloseGossip()`.
  - **Clean.** FALLBACK `.quest remove 925` and `.additem 18643 -1`; `.quest status 925` "[NONE]", `GetItemCount(18643)` 0.
- **tb-saern** (Saern 26660; Cairne 26895 for W2). Lead faction: Orko (Horde). Saern is Thunder Bluff's, and his hook reads a
  Horde quest. The FALLBACK add replaces Jorn's Tauren-only offer.
  - **Setup.** `.go creature 26895`, `.npc aiinfo` (W2). Then `.go creature 26660` (`setup_reason`: Saern's class is the same on
    both worlds, so the proof is Cairne's) and the same-level premise. `.quest status 3581` "[NONE] - Rewarded: No". A
    "Rewarded: Yes" ends the run as "nelze posoudit": the seat is spent.
  - **None.** GM off. Click Saern (mark k). `GossipFrame` shown k..k+2, and `GetGossipText()` holds "I sense no Blessing" (SA1).
    The C++ is red today (module defect 2) and the rows are red today (default text): both are expect-failed. `CloseGossip()`
    when shown.
  - **Complete.** FALLBACK `.quest add 3581` (mark q). `.quest status 3581` "[COMPLETE]" q..q+2 (SA2). Click Saern:
    `GossipFrame` shown, "Imagine yourself racing", `GetNumGossipActiveQuests()` 1 (SA3). `CloseGossip()`, no turn-in.
  - **Lapse.** Wait. `.quest status 3581` "[COMPLETE]" at q+380 (it has not failed early). "[FAILED]" at q+393, mark f (SA4).
  - **Failed.** Click Saern at f+1. "I sense no Blessing", `GetNumGossipActiveQuests()` 0 (SA5). `CloseGossip()`.
  - **Clean.** FALLBACK `.quest remove 3581`; "[NONE]".
- **tb-cairne-fight** (Cairne 26895). Lead faction: One (Alliance), with Two. Only the Alliance can attack the Horde's High
  Chieftain (faction 104, hostile 2).
  - **Setup.**
    - `.gm on`, `.god on` (and for Two, lab point 4).
    - `.go xyz -1209.64 -108.7 163.882` (4 yd in front of him, o 1.5708); the same-level premise.
    - `.npc aiinfo` (W2).
    - FALLBACK clear `.aoedamage 7000 30`: the five Honor Guards (6714 hp, at most 25 yd from him) die. Premise: five Honor Guard
      deaths in the combat log within 2 s (lab point 3). Cairne takes 7000 of 999300 and cannot fight a GM. Wait 10 s for his
      evade, then `.npc info` shows his health full (premise).
    - Two is pinned 15 yd south of One by `.bot stay Two` (beyond the 8 yd a Charge may need, lab point 5).
  - **Alone.** `.gm off` (mark g). Only One goes in: `AttackTarget()`. Read:
    - CA1: wire `attack start by 3057 on` One g..g+4 (mark a), and melee hits on One;
    - CA2: Uppercut a+4..a+7 and a+24..a+27;
    - CA3: Cleave a+9..a+12 and a+19..a+22;
    - CA4: Mortal Strike a+14..a+17;
    - CA5: no Charge a..a+28.
  - **Pair.** At a+29 Two acts on Cairne (a heal on One or its attack, lab point 4; mark t at the act's wire record). Read:
    - CA6: a Charge t..t+3 (mark c);
    - CA7: War Stomp c+0.3..c+1.0, none before c;
    - CA8: the next Charge c+14..c+27, none in c+1..c+14.
  - **Errors.** The fight goes on for 6 s (mark e at the step's start). Console forbid of "EnterEvadeIfOutOfCombatArea used for
    creature entry 3057" in e..e+6 (CA9). A `.gps` reply inside the window is the premise that the console was read.
  - **Clean.** `.gm on`. Two follows (`.bot follow Two`), and One hops 60 yd east (FALLBACK). Wire: Cairne leaves combat within
    15 s; his health is full by `.npc info`. The Honor Guards come back after 250 s (`cre`).

## 6. Open checks (the lab, read-only)

Eight points: seven SELECT groups and one log read. Run each on the world DB of i2 (C++) and i3 (rows), and on w1 / w2 if they
are to run these cards. Answer per world in the port notes, then add a section 9.x here.
Points 2 and 5 decide whether a world can run the cards at all.

1. The two units as each world has them (W2, 1.1):
   ```sql
   SELECT `entry`, `name`, `level_min`, `health_max`, `faction`, `npc_flags`, `unit_flags`, `gossip_menu_id`, `spell_list_id`, `detection_range`, `ai_name`, `script_name`, `flags_extra` FROM `creature_template` WHERE `entry` IN (3057, 8664, 3083, 3084);
   ```
   Expected: 3057 = 63, 999300, 104, 2, 4160, 0, 0, 20, '', `npc_cairne_bloodhoof`, 557064; 8664 = 50, 104, 2, 4608, 0, 0, '',
   `npc_saern_priderunner`, 524298; 3083 = 60, 6714, 105, '' (until R1 the first two have `npc_flags` 2 and no menu).
2. The spawns and what stands round Cairne (1.2, the fight's clear):
   ```sql
   SELECT `guid`, `id`, `map`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecsmin`, `spawntimesecsmax`, `wander_distance`, `movement_type` FROM `creature` WHERE `id` IN (3057, 8664);
   SELECT `c`.`guid`, `c`.`id`, `t`.`name`, `t`.`faction`, ROUND(SQRT(POW(`c`.`position_x` + 1209.64, 2) + POW(`c`.`position_y` + 112.698, 2)), 1) AS `yd` FROM `creature` `c` JOIN `creature_template` `t` ON `t`.`entry` = `c`.`id` WHERE `c`.`map` = 1 AND POW(`c`.`position_x` + 1209.64, 2) + POW(`c`.`position_y` + 112.698, 2) < 2025 ORDER BY `yd`;
   SELECT `guid`, `event` FROM `game_event_creature` WHERE `guid` IN (26895, 26660, 24679, 24680, 24681, 24683, 24684);
   ```
   Expected: 26895 and 26660 as in `cre`; the 16 rows within 45 yd listed under `cre` in Sources, Cairne included; no event row for the first seven guids.
3. The quests and the relations (4.1, HO1):
   ```sql
   SELECT `entry`, `Title`, `MinLevel`, `QuestLevel`, `RequiredRaces`, `QuestFlags`, `SpecialFlags`, `PrevQuestId`, `LimitTime`, `ReqItemId1`, `ReqItemCount1`, `SrcItemId`, `StartScript`, `CompleteScript` FROM `quest_template` WHERE `entry` IN (925, 3581, 775, 776, 7061, 40391, 41979, 41980, 41981, 41982, 42071, 42072);
   SELECT `id`, `quest` FROM `creature_questrelation` WHERE `id` IN (3057, 8664);
   SELECT `id`, `quest` FROM `creature_involvedrelation` WHERE `id` IN (3057, 8664);
   ```
   Expected 925: 10, 60, 434, 0, 0, 915, 0, 18643, 1, 0, 0, 0. Expected 3581: 40, 60, 32, 0, 0, 3580, 390, 0. Which of Cairne's
   quests a level 60 Orc warrior with none of them done is offered decides whether HO1 opens a quest list on a rows world today
   (D4).
4. The texts and the gossip (HO1, HO5, SA1-SA5):
   ```sql
   SELECT `ID`, `BroadcastTextID0` FROM `npc_text` WHERE `ID` IN (7013, 7014, 90150, 90151);
   SELECT `guid`, `textid` FROM `npc_gossip` WHERE `guid` IN (26895, 26660);
   SELECT `entry`, `text_id`, `condition_id` FROM `gossip_menu` WHERE `entry` = 5851 OR `text_id` IN (7013, 7014, 90150, 90151);
   ```
   Expected: 9667 / 9671 / 90150 / 90151; (26895, 7013) only; (5851, 7013, 0) only.
5. No rows yet, and nothing else scripts the units or the quests (D1, D5, D7):
   ```sql
   SELECT `entry` FROM `creature_spells` WHERE `entry` IN (3057, 3057001);
   SELECT `id`, `creature_id` FROM `creature_ai_events` WHERE `creature_id` IN (3057, 8664);
   SELECT `id` FROM `gossip_scripts` WHERE `id` BETWEEN 3057001 AND 3057099;
   SELECT `condition_entry` FROM `conditions` WHERE `condition_entry` BETWEEN 3057001 AND 3057099;
   SELECT `entry` FROM `gossip_menu` WHERE `entry` BETWEEN 3057001 AND 3057099;
   SELECT `id` FROM `generic_scripts` WHERE `id` BETWEEN 3057001 AND 3057099;
   ```
   Expected: all empty (a world with R1 shows its rows instead).
6. The spells and the item (CA2-CA8, HO4):
   ```sql
   SELECT `entry`, `name`, `rangeIndex`, `castingTimeIndex`, `effect1`, `effectItemType1`, `recoveryTime` FROM `spell_template` WHERE `entry` IN (15284, 16727, 16856, 22911, 22916, 23123, 23931);
   SELECT `entry`, `name`, `class`, `max_count`, `bonding` FROM `item_template` WHERE `entry` = 18643;
   ```
   Expected: 22911 `rangeIndex` 95; 23123 effect 24, item 18643; 18643 class 12, max count 1, bonding 4.
7. The factions (4.1):
   ```sql
   SELECT `id`, `faction_id`, `our_mask`, `friendly_mask`, `hostile_mask` FROM `faction_template` WHERE `id` IN (104, 105);
   ```
   Expected: 104 = 81 / 4 / 4 / 2; 105 = 81 / 5 / 4 / 10.
8. The log read (W1, CA9): in each world's last startup log, the module line (`ldr:21` on a C++ world; `ldr:17` or no line on a
   rows world). Then `grep -c "EnterEvadeIfOutOfCombatArea used for creature entry 3057" Server.log` on a C++ world that has seen
   a fight with him (expected: many, or none if no fight was ever had).

## 7. Notes for the first runs, lab questions

1. The seats: Orko (level 60 Orc Warrior) for the Horde cards; One and Two for the fight. Record their levels and their 925 / 3581
   status in 9.x.
2. Benilla's gossip API: do `GetGossipText()`, `GetNumGossipOptions()`, `GetNumGossipActiveQuests()` and `SelectGossipOption(1)`
   exist and return the server's strings? Record the exact texts of 7013, 7014, 90150 and 90151, and the option's title. Until
   then every text clause is unverified (5.1).
3. The fight's clear: does `.aoedamage 7000 30` under `.gm on` kill all five Honor Guards from 4 yd in front of Cairne, and does
   Cairne evade at once (he cannot fight a GM)? Record the combat log lines of their deaths. If he stays in combat, add a
   FALLBACK evade (`.gm on` with One 60 yd off) before Alone.
4. Two: can `.god on` be given to the bot (with Two selected)? If not, record its health through the fight. Which act puts Two on
   Cairne's list from 15 yd: a heal on One, or a ranged attack? Record the wire record that marks t. Do the Bluffwatchers that the
   guard call brings (CA12) reach Two?
5. Charge's range: 22911 has `rangeIndex` 95. Is there a minimum range (the 8 yd of a player's Charge)? If Two's 15 yd is wrong,
   move the pin and record why.
6. The rows dialog today (D4): what opens at Orko's click on Cairne, a quest list or a gossip window? This answers open check 3 in
   the game.
7. Uppercut is a knockback: if One lands more than 5 yd off, he walks back by `AttackTarget()`. Record whether Cairne's own chase
   (`CHASE_GEN_NO_BACKING`) holds the timers.
8. The 390 s timer: if a world's `.quest status` reads "[FAILED]" earlier or later than q+380..q+393, widen the window and say
   so.

## 8. Coverage check (Opus, 2026-11-11)

This is an independent inventory of the module (2 names, 192 + 22 lines of C++, the README and the conf) against the world rows on
fork/1181dev 0005e6066. No row for either unit's script exists.

### 8.1 Every row to its card

Read by the cards: W2; CA1-CA9; HO1-HO6; SA1-SA5.

No card:
- M: W1 (a log read, 6.8);
- E: CA11, CA12, HO7, SA6;
- U: W3, CA10, HO8, HO9, SA7, SA8, SA9.

### 8.2 Module defects and rows defects

Module defects, each fixed on a branch off fork/1181dev. What the cards cannot see is said per item.

1. **Medium.** `tb:120` calls `EnterEvadeIfOutOfCombatArea` for an entry that has no case (`ScriptedAI.cpp:294-342`). In combat it
   writes "EnterEvadeIfOutOfCombatArea used for creature entry 3057, but does not have any definition." to the error log every 2.5
   s, which reddens every `forbid_err` near him on a C++ world, and it never leashes him. Fix: drop the call (the core's own evade
   stays), or add a 3057 case with a home-distance leash (DECISIONS 6). Seen by tb-cairne-fight's Errors step.
2. **Low.** `tb:163-173`: with 3581 not taken (or rewarded) Saern's click opens nothing, and the player has no hint where the quest
   comes from. Fix: show 90150 when the status is NONE or FAILED and the quest is not rewarded (the text asks "Did you speak to Jorn
   Skyseer"); return false otherwise, so the core sends its default dialog. R1 matches this. Seen by tb-saern's None step.
3. **Trivial.** `tb:39`: `SPELL_THUNDERCLAP` 23931 is named and never cast. Fix: drop it. Not read.
4. **Trivial.** `tb:161`: `SPIRIT_OF_THE_WIND` 16618 is named and never used. The text 90150 speaks of the blessing, but the hook
   reads only the quest status. Fix: drop it. Not read.
5. **Trivial.** `tb:97-106`: the Charge timer is not reset when no target is found or the cast fails. It retries on every update
   and fires the moment a second attacker joins (CA6 reads this as it is). Fix, if wanted: a retry in 1-2 s. Kept as the measured
   behaviour.
6. **Trivial.** `tb:149-158`: the select returns true for every action, so an unknown action closes nothing and sends nothing. No
   other action exists today. Fix: return false outside the one action. Not read.
7. **Doc.** `tb:20`: the header says "Quest support: 925". It omits 3581 and the combat AI. Fix: name both. Not read.
8. **Doc.** `readme:15`: "the core gives the creatures their `ai_name`". Both `ai_name`s are '' (`w0510:4560`, `:7954`). With the
   module off, Cairne is a plain `AggressorAI` and Saern a `ReactorAI`, and 925 cannot be completed until R1 exists. The README
   should say so and name R1's update once it lands. Not read.

Rows defects:

- **R1** (high): D1, D4, D5, D7. No rows exist. On a rows world Cairne fights with melee alone; 925 is offered by the orphan,
  taken, and can never be completed at Cairne (the Children's Week chain to 5502 is cut); Saern's dialogs are the core's defaults.
  Fix: a rows wip package (`wip_updates/` per table) with ids from the free block **3057001-3057099**. The block was checked by
  `git grep -E '30570[0-9][0-9]'` over `sql/`, `modules/` and `src/` on fork/1181dev 0005e6066 (no hit), and against the flattened
  world rows of every base and update file (no hit). It does not overlap Teldrassil's 3568001-3568099 or Balor's 4169800-4169899,
  and every id is below 16777215 (mediumint: `gossip_menu.entry`, `gossip_scripts.id`, `generic_scripts.id`,
  `conditions.condition_entry`; `creature_spells.entry` is int). The generator asserts the range. No row needs a SCRIPT_LOADED
  gate (1.7).
  - `creature_template` 3057: `npc_flags` 3, `gossip_menu_id` 3057001, `spell_list_id` 3057001 (`ai_name` and `script_name`
    kept).
  - `creature_template` 8664: `npc_flags` 3, `gossip_menu_id` 3057010 (`script_name` kept).
  - `conditions`:
    - 3057001 = QUESTTAKEN 9, 925, `value2` 1 (incomplete);
    - 3057002 = QUESTTAKEN 9, 3581, `value2` 2 (complete);
    - 3057003 = QUEST_NONE 22, 3581 (not current and not rewarded: NONE or FAILED).
  - `creature_spells` 3057001 "Cairne Bloodhoof". Delays are in whole seconds; `castTarget` is 1 (the victim) unless named:
    - slot 1 Cleave 15284, initial 10-10, repeat 10-10;
    - slot 2 Mortal Strike 16856, 15-15 / 15-15;
    - slot 3 Uppercut 22916, 5-5 / 20-20;
    - slot 4 Charge 22911, `castTarget` 5 (`TARGET_T_HOSTILE_RANDOM_NOT_TOP`), 20-20 / 15-25, `scriptId_4` 3057020.
  - `generic_scripts` 3057020: CAST_SPELL 15, `datalong` 16727, `datalong2` `CF_TRIGGERED`, delay 1, the source and the target
    Cairne (`tb:112`; D2).
  - `gossip_menu`:
    - 3057001 = text 7013, condition 0 (`tb:144`);
    - 3057002 = text 7014 (`tb:154`);
    - 3057010 = text 90151 under 3057002 (`tb:165-169`), and text 90150 under 3057003 (`tb:170-171`, and module defect 2's fix).
      No row for the rewarded case, so the core's default text is sent.
  - `gossip_menu_option` (3057001, 0):
    - `option_icon` 0 and `option_text` "I know this is rather silly but a young ward who is a bit shy would like your
      hoofprint." (`tb:139`);
    - `option_id` 1 (GOSSIP), `npc_option_npcflag` 1;
    - `action_menu_id` 3057002, `action_script_id` 3057001, `condition_id` 3057001.
  - `gossip_scripts` 3057001: CAST_SPELL 15, `datalong` 23123, `datalong2` `CF_TRIGGERED`, `data_flags`
    `SF_GENERAL_SWAP_INITIAL_TARGETS` 0x01, so the player is the caster. That the target is then the player himself is a wip check:
    `CF_SELF_FOR_TARGET` if needed (`tb:153`; D10).
  - Wip checks before the GO review: D9 (a slot's retry) and D12 (quests under 7014); `rows_lint` before compile.
  - Proof:
    - tb-hoofprint, tb-saern and tb-cairne-fight green on i3 / w1, their R1 `expect_fail`s lifted;
    - on i1 / i2 / w2 still green, with nothing doubled (1.7).

Data note, no defect: the base `game_event_creature_data` row (26660, event 8, `spell_start` 26870) dresses Saern for an event. It
is the event's, not the module's.

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | HO2 / HO6 fall if the option shows without 925 incomplete; HO3-HO5 fall without the option, the cast, the item or COMPLETE; SA1 / SA3 / SA5 fall on the wrong text or quest count; SA4 falls on an early or a missing fail; CA2-CA8 fall on a missing or early cast; CA5 falls on a Charge with one attacker; CA9 falls on the error line. CA10's forbid could never fall, so it is not carded |
| 2. GM-set vs played | played: the clicks, the selects, the pull, the fight, Two's act. GM-set: the hops, the reads, `.quest add` / `.quest remove` (FALLBACK; 925's orphan chain and 3581's Tauren chain are not the module), the AoE clear, the item cleanup |
| 3. places a player cannot reach | none: the Elder Rise and Saern's rise are a player's normal ground |
| 4. which world | in the game: Cairne's `.npc aiinfo` class (W2) in every Setup; d6 / rows pinned by `depends` |
| 5. shortcut kills | none of the subject: Cairne is never killed; the Honor Guards are cleared by AoE as trash |
| 6. anchored windows | every window counts from a mark set by the act (`k`, `s`, `q`, `f`, `g`, `a`, `t`, `c`, `e`) and ends inside its step |
| 7. scaled | none: the 390 s are waited out (DECISIONS 4) |
| 8. what the cards do not see | the E and U rows (section 3); module defects 3, 4, 6, 7, 8; D2's half second; the Uppercut and Charge motion (eyes, a shot per Pair) |
| 9. console errors | `forbid_err` from Setup; CA9's line is read by its own step, expect-failed on C++ until module defect 1 is fixed |
| 10. staleness | `depends` = `modules/mod-zone-thunder-bluff/`, the R1 update, `trt:crates/trt/` |
| 11. Setup does only its subject | one hop per card (tb-saern two, with `setup_reason`), the same-level premise, the world read, the quest premise; the fight's AoE clear first, from where Cairne's pull is not yet possible (GM on) |
| 12. the seat | Orko for the Horde content, One with Two for the attack on the Horde leader (4.1) |

## DECISIONS (for the reviewer; the default first)

1. R1's shape. **Default:** the package of 8.2: a spell list plus gossip menus, `npc_flags` 3 and conditions, with no AI change and
   no gate. Alternative: `EventAI` for Cairne (timers in events). It would change W2's rows class and needs SCRIPT_LOADED gates for
   nothing a spell list cannot do.
2. D2, the War Stomp moment. **Default:** accept the rows' "1 s after the Charge's cast" (no row hears a spell hit), with CA7's
   window wide enough for both. Alternative: a core change (a spell-hit hook for spell lists), out of scope for a zone.
3. D6, Saern's silent click. **Default:** module defect 2 is fixed (90150 for NONE and FAILED, the default dialog when rewarded), R1
   matches it, and tb-saern expects the fixed behaviour (C++ expect-failed until then). Alternative: keep the C++ silent and accept
   D6. That leaves a difference open, and the rows cannot be silent.
4. tb-saern's FAILED branch. **Default:** one card, real time (about 7.5 min). Alternative: a lab overlay with a short `LimitTime`
   (`tested-scaled`), with the full 390 s proven once.
5. The fight's lead. **Default:** One with Two (Alliance), the content's faction for an attack on the Horde leader. Alternative: no
   fight card (CA1-CA9 left uncarded, as Hillsbrad's HG4). The whole combat AI and module defect 1 would then go unmeasured.
6. Module defect 1's fix. **Default:** drop the `EnterEvadeIfOutOfCombatArea` call (`tb:120`); the core's evade stays. Alternative:
   a 3057 case with a home-distance leash (for example 60 yd), and an R1 match by a spell list leash, if there is one.
7. The hoofprint's caster in R1. **Default:** the player casts on himself (swap flag, `CF_SELF_FOR_TARGET` if the wip check needs
   it). Alternative: Cairne casts 23123 on the player. The item lands the same way, but the wire record reads "by 3057", and that
   would be a D.

## Counts

33 mechanic rows: M 22, E 4, U 7. 21 of the 22 M are read by the cards (W2 as the world proof); W1 has none (a log read).

| Class | Rows |
|---|---|
| M (22) | W1, W2, CA1-CA9, HO1-HO6, SA1-SA5 |
| E (4) | CA11, CA12, HO7, SA6 |
| U (7) | W3, CA10, HO8, HO9, SA7, SA8, SA9 |

D: 12:

| Class | Count | D |
|---|---|---|
| rows wrong | 4 | D1, D4, D5, D7 |
| module wrong | 2 | D3, D6 |
| accepted | 1 | D2 |
| open | 2 | D9, D12 |
| equal on both | 3 | D8, D10, D11 |

Module defects: 8 items: medium 1 (item 1), low 1 (item 2), trivial 4 (items 3-6), doc 2 (items 7, 8). Rows defects: R1 (high, a
rows wip package, ids 3057001-3057099).

Old cards: none of the module's; the three coordinate hits and the Mulgore cards are kept untouched.

New cards: 3:

| Folder | Card | Lead |
|---|---|---|
| `Hoofprint` | tb-hoofprint | Orko (Horde) |
| `Saern-Priderunner` | tb-saern | Orko (Horde) |
| `Cairne-Bloodhoof` | tb-cairne-fight | One + Two (Alliance) |
