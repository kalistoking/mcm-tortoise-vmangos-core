# Ironforge (map 0, zone 1537): the audit sheet

Opus 5.5, 2026-11-14 (EPIC10 zone sheet). Same structure as `test-cases/Thunder-Bluff/SHEET.md`,
`test-cases/Loch-Modan/SHEET.md` and `test-cases/Silverpine-Forest/SHEET.md`. the owner’s rule of 2026-11-02: a zone is
done like a dungeon, by its module and not by the flat cards; measure the C++ first, then make the rows identical (rows that
differ from the C++ are a rows defect unless the C++ is proven wrong, A16). Row ids (MA3, BS6 ...) are cited in the quotes of
the cards to be generated; D-numbers are the parity differences of section 1.6.

It covers the whole module `modules/mod-zone-ironforge`: **three** registered names (`if:349-370`).
- `boss_magni_bronzebeard` for King Magni Bronzebeard 2784 has two hooks:
  - a combat AI `boss_magni_bronzebeardAI`: five spell timers (Storm Bolt in pairs, Knock Away with a threat cut, Avatar,
    Thunder Clap, Charge), Lay on Hands on a killing blow, and an area check that only logs;
  - a quest-rewarded hook: on the turn-in of 40489 "Assaulting Hateforge" he says broadcast 66155 and talks.
- `npc_tinker_mekkatorque` for High Tinker Mekkatorque 7937 has a gossip hello and select:
  - option 1 needs quest 80750 incomplete. **Quest 80750 does not exist**, so the option is dead on every world;
  - option 2 is the rows' own option (condition 83029, `gossip_scripts` 4144901), so it is the same on both worlds;
  - text 60002 and his quest list.
- `npc_blacksmithing_specialisations` for Myolor Sunderfury 11145 (Ironforge) and Krathok Moltenfist 11176 (Orgrimmar) has a
  gossip hello and select: text 3937 or 3953, and the armorsmith / weaponsmith switch. The switch wipes Blacksmithing, resets
  the other specialisation's quests and gives the skill back 1 s later.

The sheet also covers the base data the script leans on: the four templates and their spawns, Magni's guards, quests 40489,
5283 / 5284 / 5301 / 5302, 40371 / 40374, the texts 3937 / 3953 / 60002 and broadcast 66155, the conditions and gossip rows of
Mekkatorque's option, the spells, and the EventAI rows that already exist for Magni.

**Count:** 39 mechanic rows: M 22, E 8, U 9 (21 M read by the five new cards; W1 is a log read for the lab).
**Cards: 5** new (`if-` prefix, none exist): if-magni-fight, if-hateforge-turnin, if-mekkatorque, if-myolor, if-krathok. No old
card touches the module.
**Rows today.** On a rows world:
- Magni is a `CreatureEventAI` (`ai_name` 'EventAI' from `sh:33-36`) with one rule: a Knock Away hit cuts 25% threat
  (`sh:44`, `sh:108`). Nothing casts Knock Away, so he fights with melee alone, and a killing blow kills him;
- the 40489 turn-in is silent;
- Mekkatorque's dialog is the same as on C++ (the rows already hold it);
- the two blacksmiths show the core's default text and no option. The switch cannot be written as rows (no script command
  can wipe a skill and relearn its ranks).

**D: 14** (rows wrong 4, module wrong 1, accepted 3, open 1, equal on both 5). **Module defects: 11 items** (high 1, medium 3,
low 3, trivial 2, doc 2). **Rows defects: 1** (R1, high: Magni's fight, the turn-in line, the blacksmith texts; a rows wip
package specified in 8.2, free id block **5200001-5200099**).

**Lead faction (4.1):**
- if-hateforge-turnin, if-mekkatorque and if-myolor play **One** (Alliance: Ironforge's king, Gnomeregan's king and the
  Ironforge blacksmith; 40489 and 5284 are Alliance quests).
- if-krathok plays **Orko** (Horde: Krathok stands in Orgrimmar, faction 29, and the Horde quests 5301 / 5302 are his side).
- if-magni-fight plays **Orko** with the companion **Rogo** (Horde). The content is an attack on the Alliance's king: faction 55
  is hostile to the Horde only, so no Alliance seat can start that fight.

Research only: no run, no MySQL, no lab, no trt.exe. Live-only facts are open checks in section 6; lab questions in section 7.

Sources:

- **C++** = `modules/mod-zone-ironforge/` on fork/1181dev **cd020242e**, read by `git show`. This worktree is tc/if-sheet off
  fork tc/cards-new-way b9f670059. The module's last change is bfc12d0a1. 411 lines in all:
  - `if` = `src/ironforge.cpp` (372), namespace `mod_zone_ironforge` (`if:25`). The header has no SDComment
    (`if:17-21`, "SD%Complete: 100"):
    - `DoAfterTime` `if:29-33`: a lambda on the creature's event queue;
    - `GossipHello_npc_tinker_mekkatorque` `if:39-52`:
      - option 1 "Mekkatorque, I bring word from the high elves about important matters." when the player has no 83019 and
        `GetQuestStatus(80750) == QUEST_STATUS_INCOMPLETE` (`if:41-42`);
      - option 2 "Apologies, my liege, but I seem to have misplaced your letter to the Quel'dorei..." when
        `IsConditionSatisfied(83029, ..., CONDITION_FROM_GOSSIP_OPTION)` (`if:44-45`). The C++ asks the condition itself, so a
        GM gets no skip here;
      - `PrepareQuestMenu` when he is a quest giver (`if:47-48`); `SEND_GOSSIP_MENU(60002)` (`if:50`); returns true;
    - `GossipSelect_npc_tinker_mekkatorque` `if:54-87`:
      - action 1 (`if:56-79`): sets `NOT_SELECTABLE | SPAWNING | IMMUNE_TO_NPC` on him (`if:58`), says "As someone who has
        lost their home, I can deeply empathize with the elves." to the player (`if:59`), destroys one 83015 and saves the
        inventory (`if:61-65`), emotes (`if:67`). 3 s later a lambda that holds the raw player pointer says "You can count on
        the gnomes to support the high elven ascension into the Alliance!", emotes, gives 83019, and clears `NOT_SELECTABLE`
        and `SPAWNING` only (`if:69-78`). `IMMUNE_TO_NPC` stays;
      - action 2 (`if:80-83`): `ScriptsStart(sGossipScripts, 4144901, him, the player)`;
      - `CLOSE_GOSSIP_MENU` and true for every action (`if:85-86`);
    - spell enum `if:89-97`: Storm Bolt 20685, Knock Away 20686, Avatar 19135, Thunder Clap 23931, Lay on Hands 17233, Charge
      22911;
    - `QuestRewarded_boss_magni_bronzebeard` `if:99-110`: for 40489, `MonsterSay(66155)` and `EMOTE_ONESHOT_TALK`
      (`if:103-107`). It returns false for every quest (`if:109`);
    - `boss_magni_bronzebeardAI : public ScriptedAI` `if:112-219`:
      - `Reset` `if:120-129`: Storm Bolt 10000, Knock Away 20000, Avatar 25000, Thunder Clap 15000, Charge 10000; the Lay on
        Hands flag and the Storm Bolt flag false;
      - `DamageTaken` `if:131-139`: on a hit at or over his health while Lay on Hands is unused, he casts it on himself (the
        flag is set only on `CAST_OK`) and the hit is cut to `GetHealth() - 1`;
      - `SpellHitTarget` `if:141-146`: each unit his Knock Away hits loses 25% of its threat, if it has any;
      - `UpdateAI` `if:148-209`. No victim, no work (`if:150-151`). Then, in order:
        - Storm Bolt (`if:153-173`): first on `SelectAttackingTarget(ATTACKING_TARGET_RANDOM, 1)`; on `CAST_OK` the timer
          goes to 0 and the flag is set; then on the victim, and only on `CAST_OK` the flag clears and the timer is 10 s.
          With one attacker the first target is null, so nothing is cast and the check runs on every update;
        - Knock Away on himself, again 20 s after a cast that is OK (`if:175-181`);
        - Avatar on himself, again after 25 s (`if:183-189`);
        - Thunder Clap on himself, again after 15 s (`if:191-197`);
        - Charge on the victim, first at 10 s, again 5 s after a cast that is OK (`if:199-205`). A failed cast keeps the
          timer expired;
        - melee (`if:207`); `EnterEvadeIfOutOfCombatArea(uiDiff)` (`if:208`);
    - `GetAI_boss_magni_bronzebeard` `if:221-224`;
    - enum `if:229-244`: Armorsmith 9788, Weaponsmith 9787, the NPCs 11145 / 11176, the texts 3937 / 3953, the quests 5283 /
      5301 (armorsmith, Alliance / Horde) and 5284 / 5302 (weaponsmith);
    - `GossipHello_npc_blacksmithing_specialisations` `if:246-263`:
      - "I wish to become an armorsmith." when 5284 or 5302 is rewarded, Blacksmithing is at least 225, the player knows 9787
        and not 9788 (`if:248-251`);
      - "I wish to become an weaponsmith." in the mirror case (`if:253-256`);
      - `PrepareQuestMenu` when a quest giver (`if:258-259`); menu 3937 for Myolor, else 3953 (`if:261`); returns true;
    - `GossipSelect_npc_blacksmithing_specialisations` `if:265-347`:
      - `RemoveQuest` lambda (`if:267-272`): out of the log, status NONE, `m_rewarded` false;
      - `GetKnownItemRecipes` (`if:274-301`): the Blacksmithing recipes the player knows that an item teaches (item
        `RequiredSkill` 164, no `RequiredSpell`, `Spells[0]` a LEARN_SPELL);
      - action 1, armorsmith (`if:303-322`): saves the skill and its max, `SetSkill(164, 0, 0)` (`if:309`), `RemoveQuest`
        5284 and 5302, and 1000 ms later on the player's event queue (`if:312-321`): learns 2018, 3100, 3538, 9785, sets the
        skill back (`if:318`) and relearns the item recipes;
      - action 2, weaponsmith (`if:324-343`): the mirror, with 5283 and 5301;
      - `CLOSE_GOSSIP_MENU`, true (`if:345-346`);
    - `AddSC_ironforge` `if:349-370`:
      - "npc_blacksmithing_specialisations": `pGossipHello`, `pGossipSelect` (`if:353-357`);
      - "npc_tinker_mekkatorque": `pGossipHello`, `pGossipSelect` (`if:359-363`);
      - "boss_magni_bronzebeard": `pQuestRewardedNPC`, `GetAI` (`if:365-369`).
  - `ldr` = `src/mod_zone_ironforge_loader.cpp` (22): the conf `mod-zone-ironforge.Enable`, default true (`ldr:15`). It logs
    one of two lines:
    - "[mod-zone-ironforge] disabled by mod-zone-ironforge.Enable -- no script registered" (`ldr:17`);
    - "[mod-zone-ironforge] Ironforge's scripts registered from the module" (`ldr:21`).
  - `conf` = `conf/mod-zone-ironforge.conf.dist` (`Enable = 1` at `conf:12`).
  - `readme` = `README.md` (17). "the core gives the creatures their `ai_name`" (`readme:15`). Only Magni has one, and it is
    the one-rule `EventAI` of `sh` (module defect 10).
- **Core** on fork/1181dev cd020242e, read by `git show`:
  - `CreatureAISelector.cpp:37-70`: the script's `GetAI` first, then `ai_name`;
  - `ScriptedAI.cpp`:
    - `:77-84`, the base `UpdateAI`, the only `ScriptedAI` path that runs a spell list. Magni's override never calls it;
    - `:294-342`, `EnterEvadeIfOutOfCombatArea`: every 2.5 s with a victim. For an entry with no case it logs
      "EnterEvadeIfOutOfCombatArea used for creature entry %u, but does not have any definition." (`:337`) and never evades;
  - `Spell.cpp:3683-3710` (`Spell::prepare`): a spell that is not triggered is made the current spell and cast at the caster's
    next spell update, even with no cast time (the "execute NOW" line is commented out at `:3698-3699`). So Lay on Hands
    heals **after** `DamageTaken` has cut the hit to 1 health, and he ends at full health;
  - `ScriptMgr.cpp:4925-4945` (`OnQuestRewarded`: `ClearMenus`, the script's `pQuestRewardedNPC`; true ends it);
    `Player.cpp:15309-15320`: when the hook returns false, the quest's `CompleteScript` runs from `quest_end_scripts` with the
    ender as the source and the player as the target;
  - `Player.cpp:7155-7240` (`SetSkill`). With 0 it calls `UpdateSkillTrainedSpells(id, 0)` and sets **every** quest whose
    `RequiredSkill` is the skill to NONE with `QUEST_DELETED` (`:7206-7227`), so its rewarded mark goes at the next save;
    `:7358-7398` (`UpdateSkillTrainedSpells`): with 0, "wipe all dependent spells regardless of training method" (`:7369`);
  - `CreatureEventAI.h:75-76` (EVENT_T_SPELL_HIT_TARGET 36, EVENT_T_DAMAGE_TAKEN 37: HealthPct, mode, repeat), `:97-101`
    (DAMAGE_TAKEN_REACT 0, CLAMP 1: "the hit stops at the percent (0: at 1 health)", ABSORB 2), `:106-117` (EFLAG_REPEATABLE
    0x01, EFLAG_CHECK_RESULT 0x08 "will not go on cooldown if script actions fail", EFLAG_PRECISE 0x80);
    `CreatureEventAI.cpp:1517-1577` (`DamageTaken`, the clamp at `:1559`), `:1579-` (`SpellHitTarget`), `:1702` (it runs a
    spell list too);
  - `Conditions.h:273-276`: SCRIPT_LOADED 62, "rows standing in for a module's C++ can wait for it to go (reversed)";
  - `Commands/Commands.cpp`:
    - `:498-545` (`.setskill <id> <value> [max]`: the selected player must already have the skill, else the error reply);
    - `:2954-2984` (`.aoedamage <damage> <range>`: every valid AoE target in range, by `DealDamage`, no AI hook);
    - `:2986-3045` (`.damage <n>` on the selection: it calls `AI()->DamageTaken(player, damage)` itself, then `DealDamage`);
    - `:4110-4157` (`.quest add`: `CanAddQuest`, `AddQuest`, then complete when it can); `:4158-` (`.quest remove`: status
      NONE, `m_rewarded` false);
    - `:4228-4300` (`.quest status`: "Quest ID: %u - [%s] - Rewarded: %s (%s)" at `:4276`);
    - `:4306-4330` (`.quest complete`: `FullQuestComplete`); **no GM command sets a quest rewarded**;
    - `:4979-5000` (`.respawn`: with a dead creature selected, it respawns that creature).
- **World** (`sql/` on fork/1181dev cd020242e, read as files):
  - `w0510` = `database_updates/world/20260510092659_world.sql` (creature_template, REPLACE):
    - King Magni Bronzebeard **2784** "Lord of Ironforge" (`w0510:4345`): level 63, 999300 hp, faction 55, `npc_flags` 3,
      `gossip_menu_id` 61481, rank 3, detection 20 yd, `unit_flags` 4160, `flags_extra` 557064 (PVP | `CHASE_GEN_NO_BACKING` |
      `SUMMON_GUARD`), racial leader, `spell_id1-3` 19135 / 20685 / 20686, `spell_list_id` 0, `ai_name` '' here,
      `script_name` 'boss_magni_bronzebeard';
    - High Tinker Mekkatorque **7937** "King of Gnomes" (`w0510:7645`): level 63, 666200 hp, faction 64, `npc_flags` 3,
      `gossip_menu_id` 41449, `flags_extra` 557064, `ai_name` '', `script_name` 'npc_tinker_mekkatorque';
    - Myolor Sunderfury **11145** (`w0510:8916`): level 53, faction 55, `npc_flags` 3, **`gossip_menu_id` 0**, `unit_flags`
      4608, `flags_extra` 524290, `ai_name` '', `script_name` 'npc_blacksmithing_specialisations';
    - Ironus Coldsteel 11146 "Special Weaponsmith" (`w0510:8917`): faction 55, `npc_flags` 19, menu 3201, no script;
    - Krathok Moltenfist **11176** (`w0510:8928`): level 53, faction 29, `npc_flags` 3, **`gossip_menu_id` 0**, the same
      script; Borgosh Corebender 11178 (`w0510:8930`);
    - Ironforge Guard 5595 (`w0510:6454`): level 55, 5134-5737 hp, faction 57, detection 18 yd, `EventAI`, `npc_guard_emote`;
    - Senator Barin Redstone 1274 (`w0510:3168`) and Royal Historian Archesonus 8879 (`w0510:8002`): faction 55, `flags_extra`
      524298 (`NO_AGGRO`), `unit_flags` 4608;
    - Har'gesh Doomcaller 60737 (`w0510:12544`), the kill of 40489, in Hateforge Quarry (another module).
  - `sh` = `database_updates/world/20261020143700_world.sql` (a census of SpellHitTarget hooks as rows): `ai_name` 'EventAI'
    for 2784 where it was '' (`sh:33-36`); `creature_ai_events` 9026001 = 2784, type 36, spell 20686, repeatable, action
    9026001 (`sh:44`); `creature_ai_scripts` 9026001 = MODIFY_THREAT 29, -25% on the hit unit (`sh:108`). Loaded, the module's
    `GetAI` wins and these rows are not read (`sh:9-12`).
  - `cre` = `base/tw_world_creature.sql`:
    - Magni: guid **2088**, map 0, -4865.73 -1022.67 505.798, o 5.42797, respawn 86400 s, still;
    - around the fight spot (-4863.11 -1025.69, 4 yd in front of him): Kwee Q. Peddlefeet 16075 (guids 2356 and 3489, events
      111 and 8 by `gec`), Archesonus 1753 at 9.0 yd, Barin 2087 at 9.5 yd; Ironforge Guards 1757 and 2027 at 18 yd, 2025 and
      2086 at 25 yd, 2028 and 2081 at 35 yd from Magni (respawn 300 s); 2085 and 2024 at 38 yd. All guards stand on the floor
      at z 502.2, 3.5 yd under the dais;
    - Mekkatorque: guid **2575772**, -4851.31 609.855 386.639 (the Gnomeregan Reclamation Facility, Dun Morogh), 300 s.
      Within 30 yd: Castpipe 7950 (faction 875), Overspark 7944 (64), Gnoarn 6569 (55); none is hostile to the Alliance;
    - Myolor: guid **2010**, -4787.71 -1122.46 498.89 (the Great Forge), 430 s. Ironus Coldsteel 11146 (guid 2029) at 15.8 yd,
      Grumnus Steelshaper 5164 (2030) at 15.7 yd, four more smiths within 8 yd;
    - Krathok: guid **3428**, map 1, 2055.53 -4802.11 22.4662, 300 s. Okothos Ironrager 11177 (3429) at 7.1 yd, Borgosh
      Corebender 11178 (3430) at 8.6 yd.
  - `gec` = `base/tw_world_game_event_creature.sql:52`.
  - `rel` = `database_updates/world/20260507184157_world.sql`:
    - Magni ends 683, 700, 4361, 4363, 7063, 8484, 40487, **40489** (`rel:890-897`) and gives 686, 4341, 4362, 40488
      (`rel:7047-7050`); 40489 is given by 60869 (`rel:10781`);
    - Mekkatorque gives and ends 2929 "The Grand Betrayal" (`rel:2351`, `rel:8514`);
    - 5283 at Grumnus 5164 (`rel:1654`, `:7839`), 5284 at Ironus 11146 (`rel:2933`, `:9048`), 5301 at Okothos 11177
      (`rel:2934`, `:9049`), 5302 at Borgosh 11178 (`rel:2935`, `:9050`);
    - **11145 and 11176 give and end nothing.** 40371-40375 have no giver and no ender.
  - `w0507` = `database_updates/world/20260507165648_world.sql` (quest_template, REPLACE):
    - **40489** "Assaulting Hateforge" (`w0507:5807`): level 45 / 57, Alliance (589), kill 60737 x1, three choice rewards
      60694-60696, **no `CompleteScript`**; PrevQuestId 40488 and the texts at `q0516:9000-9003`, `w0511:23723-23727`;
    - 5283 / 5284 (`w0507:2714`, `:3458-3461`): Alliance, `RequiredSkill` 164 at 200, ExclusiveGroup 5283, 4 x 7937
      (armor) or 4 x 3853 (weapon), `RewSpellCast` 9790 / 9789; 5301 / 5302 the same for the Horde (434);
    - 40371 "[DEPRECATED] A Diplomatic Mission" and 40374 "[DEPRECATED] Appealing to the Alliance: Gnomes" (`w0507:5689`,
      `:5692`; `q0516:6917-6921`, `:8687-8691`; 40374's reward 83019 at `q0604:182-196`);
    - **80750 is no quest** (no row in base or any update; 80750 is the item "Thornfist").
  - `it` = `database_updates/world/20260505222630_world.sql`: 83015 "Sealed Missive to Gnomeregan" (`it:21668`), 83019 "Sealed
    Response from Gnomeregan" (`it:21672`).
  - `cond` = `base/tw_world_conditions.sql:45`: 83029 = (-1 AND, 83015, 83019); 83015 = (8 QUESTREWARDED, 40371, flags 1:
    **not** rewarded); 83019 = (8, 40374: rewarded).
  - `gm` = `base/tw_world_gossip_menu.sql:41`: (41449, 60002), (61481, 61481).
  - `gmo` = `base/tw_world_gossip_menu_option.sql:52`: (41449, 0) "Apologies, my liege..." `option_id` 1, npcflag 1,
    `action_menu_id` -1, `action_script_id` 4144901, `condition_id` 83029; (61481, 0) the same text with script 6148101 and
    condition 83027 (Magni's own rows gossip, not the module's).
  - `gs` = `base/tw_world_gossip_scripts.sql:58`: 4144901 = CREATE_ITEM 17, 83019 x1.
  - `nt` = `base/tw_world_npc_text.sql:54`: 3937 is broadcast 6475, 3953 is 6488, 60002 is 60002.
  - `bt` = `base/tw_world_broadcast_text.sql:49-50`:
    - 6475 "Greetings, $n. I am Myolor Sunderfury, keeper of the Great Forge.";
    - 6488 "When the work of a blacksmith reaches your level of expert craftsmanship, I present them with a choice. ...";
    - 60002 "Welcome to the Gnomeregan Reclamation Facility! I am High Tinker Gelbin Mekkatorque, King of Gnomeregan. ...";
    - 66155 "Good fortunes to you, and your own, you walk this world with dignity and honor, I hope others will follow in
      your example.".
  - `st` = `base/tw_world_spell_template.sql`: 20685 Storm Bolt (`castingTimeIndex` 4, `rangeIndex` 5, damage and a stun);
    20686 Knock Away (instant, an area of 13 yd round him, knockback 98, a script effect); 19135 Avatar (self, +50%); 23931
    Thunderclap (13 yd round him, damage and a slow); 17233 Lay on Hands (instant, HEAL_MAX_HEALTH on himself); 22911 Charge
    (`rangeIndex` 95, 8-25 yd); 9787 / 9788 the specialisations; 9789 / 9790 teach them (LEARN_SPELL); 2018, 3100, 3538, 9785
    the Blacksmithing ranks.
  - `fac` = `base/tw_world_faction_template.sql:51`: 55 = friendly 2, **hostile 4** (the Horde); 57 = hostile 12; 64 = hostile
    4; 875 = hostile 4; 29 = friendly 4, **hostile 2** (the Alliance); 35 = friendly to all.
  - Free ids: `git grep -E '\b52000[0-9][0-9]\b'` over `sql/`, `modules/` and `src/` on fork/1181dev cd020242e: no hit. Over
    `test-cases/` on fork/tc/cards-new-way: no hit.

## 1. Inventory

### 1.1 Units, quests, texts

| Entry | Name | Facts | Spawn | AI on a C++ world | AI on a rows world |
|---|---|---|---|---|---|
| 2784 | King Magni Bronzebeard | level 63 boss, 999300 hp, faction 55 (hostile to the Horde), gossip and quests, `SUMMON_GUARD` (`w0510:4345`) | 2088 on the throne dais, 86400 s (`cre`) | `boss_magni_bronzebeardAI` | `CreatureEventAI`, one rule (`sh`) |
| 7937 | High Tinker Mekkatorque | level 63, faction 64, gossip and quests (`w0510:7645`) | 2575772, Dun Morogh, 300 s | the `ai_name` '' default (no `GetAI`) | the same |
| 11145 | Myolor Sunderfury | level 53, faction 55, gossip, no menu (`w0510:8916`) | 2010, the Great Forge, 430 s | default | default |
| 11176 | Krathok Moltenfist | level 53, faction 29, gossip, no menu (`w0510:8928`) | 3428, Orgrimmar, 300 s | default | default |
| 5595 | Ironforge Guard | level 55, 5737 hp, faction 57, `EventAI` (`w0510:6454`) | six within 35 yd of Magni, 300 s | core | core |
| 40489 (quest) | Assaulting Hateforge | Alliance, kill 60737, ended at Magni (`w0507:5807`, `rel:897`) | | the turn-in line | silent (R1) |
| 5283 / 5284 / 5301 / 5302 | the specialisation quests | `RequiredSkill` 164 at 200, teach 9788 / 9787 (`w0507`) | | read by the hello | not read (no option) |
| 40371 / 40374 | the deprecated gnome chain | no giver, no ender (`rel`) | | read by option 2's condition | the same |
| 3937 / 3953 / 60002 / 66155 | the texts | `nt:54`, `bt:49-50` | | sent by the C++ | 60002 only (`gm:41`) |

Out of scope: Magni's own rows gossip 61481 and its option (not the module, the same on both worlds), his other quests, and
the event-only Kwee Q. Peddlefeet. No gameobject, areatrigger or event of the zone is named by the module.

### 1.2 The way in

Ironforge is map 0. A seat hops in with `.go creature <guid>` or `.go xyz`. Magni stands on the throne dais in the Royal
Quarter, 3.5 yd above the hall floor where his guards stand. Myolor stands at the Great Forge, 150 yd south-east of him.
Mekkatorque stands 1630 yd west, in Dun Morogh. Krathok stands in Orgrimmar (map 1). Every card proves its world on Magni
(W2), so the cards for Mekkatorque, Myolor and Krathok hop twice and give a `setup_reason` for the second hop.

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the module's startup line | `ldr:21` / `ldr:17` | none (not loaded) or `ldr:17` (Enable 0) | the world log at start: a log read for the lab (6.8) | M | n/a | none |
| W2 | Magni's AI class tells the worlds apart | `boss_magni_bronzebeardAI` (`if:221-224`, `CreatureAISelector.cpp:37-70`) | `CreatureEventAI` (`sh:33-36`), today and after R1 | `.npc aiinfo` with Magni selected, the reply waited for; the class is the premise of every C++ / rows expectation and is recorded | M | differs by design (the proof) | all five (Setup) |
| W3 | the module unloaded while running | the made AI stays until he is made again; the gossip and reward hooks stop at once | the rows act from the next hello, turn-in or creation | none: `module unload` is a console command | U | D13 | none |

### 1.4 Magni in combat, "MA"

Times count from his first attack on the lead (mark a). "R1" names the EventAI rule of 8.2 that would do the same on a rows
world.

| # | Mechanic | C++ | Rows (today; after R1) | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| MA1 | he aggroes a Horde player in 20 yd and melees | `ScriptedAI` sight aggro, `if:207` | `CreatureEventAI` melee | wire `attack start by 2784 on player [` g..g+4 after `.gm off` (mark a); `mn 3` of his melee hits on Orko a..a+12 | M | = | if-magni-fight |
| MA2 | Thunder Clap 23931 at 15 s, then every 15 s | `if:124`, `if:191-197` | none; R1 rule 5200004 | wire `spell 23931 by 2784` a+14..a+17 and a+29..a+32 | M | D1 | if-magni-fight |
| MA3 | Knock Away 20686 at 20 s, then every 20 s | `if:123`, `if:175-181` | none; R1 rule 5200002 | `spell 20686 by 2784` a+19..a+22 (mark k) | M | D1 | if-magni-fight |
| MA4 | each unit Knock Away hits loses 25% of its threat | `if:141-146` | `sh:44`, `sh:108` (the same; live once R1 casts Knock Away) | none judged: threat moves with every hit, so a `.list threat` before and after k is recorded only | E | D12 | none |
| MA5 | Avatar 19135 at 25 s, then every 25 s | `if:125`, `if:183-189` | none; R1 rule 5200003 | `spell 19135 by 2784` a+24..a+27 | M | D1 | if-magni-fight |
| MA6 | no Charge while the victim stands in melee (under the 8 yd minimum) | `if:199-205`, the minimum by `rangeIndex` 95 | none; after R1 the same cast check | forbid `spell 22911 by 2784` a..k (Orko in melee; the timer is due from a+10) | M | = (D14) | if-magni-fight |
| MA7 | the expired Charge fires on the victim as soon as he is 8-25 yd off, then every 5 s | `if:199-205` | none; R1 rule 5200005 with CHECK_RESULT | `spell 22911 by 2784` k..k+3 when Orko's distance to him is at least 8 yd at k+0.5 (`when`, else n/a) | M | D1, D14 | if-magni-fight |
| MA8 | no Storm Bolt while one attacker is on his list | `if:153-173` (position 1 of a list of one is null) | none; after R1 `TARGET_T_HOSTILE_RANDOM_NOT_TOP` finds none either | forbid `spell 20685 by 2784` and `start 20685 by 2784` a..a+32 (the timer is due from a+10) | M | = | if-magni-fight |
| MA9 | Storm Bolt in a pair once a second attacker is on his list: first on a random attacker that is not the top one, then on the victim | `if:153-173` | none; R1 rule 5200001 and its script | `spell 20685 by 2784` t..t+3 after Rogo's opener (mark t; mark b1 at the first), a second b1+0.8..b1+3.5 (mark b2) | M | D1, D2 | if-magni-fight |
| MA10 | the next pair 10 s after the second bolt | `if:160-163` | none; R1 repeat 11 s | forbid a third `spell 20685 by 2784` b2+1..b2+9; the next one recorded | M | D1, D2 | if-magni-fight |
| MA11 | a killing blow: Lay on Hands 17233, the hit cut to 1 health, then healed to full at his next spell update | `if:131-139`, `Spell.cpp:3683-3710` | **none: he dies** (respawn 86400 s); R1 rule 5200006 (DAMAGE_TAKEN, CLAMP) | FALLBACK `.damage 999300` on him (mark l): `spell 17233 by 2784` l..l+2; his health at least 95% at l+2 and l+4 (Lua `UnitHealth` / `UnitHealthMax` of the target) | M | D3 | if-magni-fight |
| MA12 | a killing blow while Lay on Hands cannot be cast (he is casting Storm Bolt): the hit is cut to 1 health, the flag stays false, and the next killing blow is cut again | `if:133-137` | after R1 the rule fires once and is spent | none: the lethal hit would have to land inside a 1 s cast; the Last stand step has a premise against it | U | D4 | none |
| MA13 | Lay on Hands once per life: the second killing blow kills | `if:133` | after R1 the rule is not repeatable | none: on a C++ world he would stay dead for 86400 s without the `.respawn`, and the read adds nothing to MA11 | U | = | none |
| MA14 | in combat the area check logs an error every 2.5 s and never evades | `if:208`, `ScriptedAI.cpp:294-342` | none (`CreatureEventAI` has no such call) | recorded only: the console line "EnterEvadeIfOutOfCombatArea used for creature entry 2784" in the Errors step's 6 s (module defect 1) | M | D5 | if-magni-fight |
| MA15 | an evade resets his timers and the Lay on Hands flag | `ScriptedAI` evade -> `Reset` `if:120-129` | after R1 the EventAI events restart from their initial timers | none: a second pull doubles the card for the same reads | E | = | none |
| MA16 | the guard call at combat start on a Horde player | `SUMMON_GUARD` (`w0510:4345`), core | the same | none: the far guards (38 yd) come on both worlds, and the card cannot tell whose call brought one | E | = | none |

### 1.5 The turn-in, Mekkatorque and the blacksmiths, "MQ", "MK", "BS"

| # | Mechanic | C++ | Rows (today; after R1) | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| MQ1 | the 40489 turn-in at Magni: he says 66155 and talks | `if:103-107` | **none**; R1 `quest_end_scripts` 5200010 | a monster say from Magni in r..r+3 after the reward (mark r); its text holds "Good fortunes to you" (unverified) | M | D6 | if-hateforge-turnin |
| MQ2 | other quests he ends: the hook does nothing and returns false | `if:101-109` | the same (their `CompleteScript`s run on both) | none: no branch of the module | E | = | none |
| MQ3 | the hook returns false, so 40489's `CompleteScript` would run too on a C++ world | `if:109`, `Player.cpp:15309-15320` | R1 gates its end script by SCRIPT_LOADED reversed (condition 5200001) | forbid a second monster say from Magni in r+0.5..r+6, with a `.gps` probe in the window | M | D7 | if-hateforge-turnin |
| MQ4 | Magni's own gossip 61481 and its option (condition 83027, script 6148101) | not the module (`if:365-369` has no hello) | the same | none: not the module | U | = | none |
| MK1 | his click: a gossip window with text 60002 and his quest list | `if:47-50` | menu 41449 -> text 60002 (`gm:41`), the quests by the core | `GossipFrame` shown k..k+2 (mark k); `GetGossipText()` holds "Gnomeregan Reclamation Facility" (unverified); the quest counts recorded | M | D10 | if-mekkatorque |
| MK2 | option 1 needs quest 80750 incomplete | `if:41-42` | none | none: 80750 is no quest, so no world can show it, and a check of its absence cannot fall | E | D11 | none |
| MK3 | option 2 is hidden unless 40374 is rewarded and 40371 is not | `if:44-45`, `cond:45` | `gmo:52` (41449, 0) under 83029 | `GetNumGossipOptions()` 0 with GM off, after `.quest status 40374` "Rewarded: No" (premise) | M | D10 | if-mekkatorque |
| MK4 | option 2 shown and selected: `gossip_scripts` 4144901 gives 83019 | `if:80-83` | `gmo:52`, `gs:58` (the same script) | none: 40374 has no ender and no GM command rewards a quest, so the premise cannot be made | U | D10 | none |
| MK5 | option 1 selected: the flags, two says, 83015 destroyed, 83019 after 3 s | `if:56-79` | none | none: dead (MK2); module defects 4 and 5 | U | D11 | none |
| MK6 | his AI: no `GetAI`, so the same default on both worlds | `if:359-363` | the same | none: friendly to the seat | E | = | none |
| BS1 | Myolor's click: a gossip window with text 3937 and no quest | `if:258-261` | today menu 0: the core's default text; after R1 menu 5200020 -> 3937 | `GossipFrame` shown k..k+2; `GetGossipText()` holds "keeper of the Great Forge" (unverified) | M | D8 | if-myolor |
| BS2 | Krathok's click: text 3953 | `if:261` | today the default text; after R1 menu 5200021 -> 3953 | `GetGossipText()` holds "expert craftsmanship" (unverified) | M | D8 | if-krathok |
| BS3 | no option without a specialisation | `if:248-256` | no option (none exists) | `GetNumGossipOptions()` 0 | M | = | if-myolor, if-krathok |
| BS4 | "I wish to become an armorsmith." for a weaponsmith with 5284 rewarded and Blacksmithing 225 or more | `if:248-251` | **none** (no rows can do the select, D9) | `GetNumGossipOptions()` 1 (the title unverified) | M | D9 | if-myolor |
| BS5 | "I wish to become an weaponsmith." in the mirror case | `if:253-256` | none | none: the mirror of BS4 and BS6 with the other spell and quests | E | D9 | none |
| BS6 | the switch: Blacksmithing gone, 5284 and 5302 back to NONE and not rewarded, the ranks, the skill value and the item recipes back after 1 s | `if:303-322` | none | `.quest status 5284` "[NONE] - Rewarded: No" s..s+2 (mark s); at s+3 `.setskill 164 225 225` answers the set line, not the error (the skill is back); a fresh click shows `GetNumGossipOptions()` 0 | M | D9 | if-myolor |
| BS7 | the switch drops every trainer-taught Blacksmithing recipe | `if:274-301` relearns item recipes only; `Player.cpp:7369` | none | none: the seat would need trainer recipes first; by reading (module defect 3) | U | D9 | none |
| BS8 | the switch resets every quest with `RequiredSkill` 164 to not started | `Player.cpp:7206-7227` | none | none: by reading (module defect 2); the seat has no other Blacksmithing quest | U | D9 | none |
| BS9 | a logout inside the 1 s leaves the player with no Blacksmithing | `if:312-321` (the player's event queue dies with him) | none | none: a logout in a 1 s window (module defect 11) | U | D9 | none |
| BS10 | the Horde side: Krathok's option and 5301 / 5302 | `if:248-256` | none | none: the same code with the Horde quest ids; BS2 / BS3 read Krathok's own branch | E | D9 | none |

### 1.6 Parity differences (D)

| D | What differs | C++ | Rows | Kind | Seen by |
|---|---|---|---|---|---|
| D1 | Magni's five timers | `if:120-205` | **none**: a `CreatureEventAI` whose one rule waits for a Knock Away that never comes | **rows wrong**, R1 | MA2, MA3, MA5, MA7, MA9, MA10 |
| D2 | the second Storm Bolt's moment | retried on every update until `CAST_OK`, so right after the first bolt's cast ends (`if:155-162`) | R1: a script step 2 s after the first cast (the `delay` column counts whole seconds) | **accepted** (DECISIONS 2): MA9's window holds both | MA9, MA10 |
| D3 | Lay on Hands | `if:131-139` | **none**: he dies at the killing blow, for 86400 s | **rows wrong**, R1 (DAMAGE_TAKEN 37, CLAMP) | MA11 |
| D4 | Lay on Hands when it cannot be cast | the hit is cut, the flag stays false, the next killing blow is cut again | R1: the rule fires once, cuts the hit and is spent; the cast failing leaves him at 1 health | **accepted** (DECISIONS 2): a 1 s window, and the C++ side is module defect 6 | MA12 |
| D5 | the error line every 2.5 s in combat | `if:208` | none | **module wrong**, module defect 1 | MA14 |
| D6 | the 40489 turn-in line and talk | `if:103-107` | **none** (no `CompleteScript`, `w0507:5807`) | **rows wrong**, R1 | MQ1 |
| D7 | R1's end script on a C++ world | the hook returns false, so `CompleteScript` runs after it (`Player.cpp:15309-15320`) | R1's steps carry condition 5200001 (SCRIPT_LOADED reversed on Magni) | **equal on both** by R1's spec; the gate's flags are a wip check | MQ3 |
| D8 | the blacksmiths' texts | 3937 / 3953 | the core's default text (menu 0) | **rows wrong**, R1 (menus 5200020 / 5200021) | BS1, BS2 |
| D9 | the specialisation option and switch | `if:246-347` | **none**, and no rows can write it: no script command sets a skill to 0, relearns ranks or resets a quest | **accepted** (DECISIONS 3): the switch stays C++; the rows show the text only | BS4-BS10 |
| D10 | Mekkatorque's hello, option 2 and its script | `if:39-52`, `if:80-83` | `gm:41`, `gmo:52`, `cond:45`, `gs:58` | **equal on both** (the same text, condition and script); read with GM off, since a GM skips the rows' conditions | MK1, MK3, MK4 |
| D11 | Mekkatorque's option 1 | dead (80750 is no quest) | none | **equal on both** (module defect 4) | MK2, MK5 |
| D12 | the Knock Away threat cut | `if:141-146` | `sh:44`, `sh:108` | **equal on both** once R1 casts Knock Away | MA4 |
| D13 | the module unloaded at run time | the module's AI and hooks | the rows act from the next hello, turn-in or creation | **equal on both** by design | W3 |
| D14 | the Charge retry while the victim is too close | every update (`if:199-205`) | R1: a TIMER_IN_COMBAT rule with CHECK_RESULT, on the 500 ms EventAI tick | **open**: a wip check that CHECK_RESULT keeps the rule due after a CAST_FAIL_TOO_CLOSE | MA6, MA7 |

### 1.7 Under the loaded module (what the R1 rows do on a C++ world)

| R1 writes (8.2) | Acts on a C++ world? | Why |
|---|---|---|
| `creature_ai_events` 5200001-5200006 and `creature_ai_scripts` 5200001-5200006 for 2784 | no | the script's `GetAI` comes before `ai_name` (`CreatureAISelector.cpp:37-70`, `sh:9-12`), so no `CreatureEventAI` is made |
| `quest_template` 40489 `CompleteScript` 5200010 and `quest_end_scripts` 5200010 | **yes, unless gated** | the hook returns false (`if:109`), so the core runs the `CompleteScript` after it (`Player.cpp:15309-15320`): the say and the talk would come twice. Each step carries condition 5200001, SCRIPT_LOADED reversed on Magni |
| `creature_template` 11145 / 11176 `gossip_menu_id` 5200020 / 5200021 and the two `gossip_menu` rows | no | the C++ hello sends its own menu and returns true, so `PrepareGossipMenu` never runs |

Verdict: one gate, condition 5200001. R1 changes no AI class, so W2 stays the proof after it.

## 2. Existing cards (read)

None touches the module. I searched trt `Claude outputs/karty/test/*.toml` (433 files) and `test-cases/**` (this worktree).
The search terms were Ironforge, Magni, Bronzebeard, Mekkatorque, Tinker Town, Great Forge, Mystic Ward, Hall of Explorers,
Myolor, Krathok, Moltenfist, Sunderfury, `boss_magni`, `npc_tinker`, `npc_blacksmithing`, 2784, 7937, 11145, 11176, 2088,
2575772, 2010, 3428, 40489, 5283, 5284, 5301, 5302, 3937, 3953, 60002 and 66155:
- `karty/test/b216.toml` (the auction window), `b308.toml`, `b308a.toml`, `b308b.toml`, `b308m.toml`, `b308q.toml`,
  `b308t.toml`, `b308v.toml` (the player frames: vendor, bank, auction house, mailbox, talents, quest log) stand in Ironforge
  for its service NPCs. They test benilla's frames, not the module. **Keep**, untouched. Their test-cases copies sit under
  `test-cases/_general/_client/`.
- `karty/test/b298w.toml` (War Effort): the Alliance collector Sergeant Stonebrow 15383 in Ironforge, another module. Retired 2026-11-22: carried by
  we-collector-if (`test-cases/War-Effort/SHEET.md`), green on both modes.
- `karty/test/a30p6hd.toml`, `a30p6hdc.toml`, `b141.toml`, `b142.toml`: coordinates that contain 2784 or 11145 (Naxxramas,
  Karazhan). Not the module's units. **Keep**, untouched.
- `test-cases/Hateforge-Quarry/` (`hq-hargesh`, its SHEET row Q1): One takes 40489 by `.quest add`, kills Har'gesh and drops
  the quest by `.quest remove` in its Clean; it never turns it in. **Keep**, untouched. Overlap: if-hateforge-turnin uses the
  same quest on the same seat, so the two must not run on one world at the same time (5).
- Hits on the number 40489 in `test-cases/Blackrock-Spire/` (a creature guid) and the Dire Maul, Naxxramas and Ahn'Qiraj
  cards are other numbers. **Keep**, untouched.

Nothing to rewrite or delete.

## 3. Gap classes (every E and U line)

- **E** (8):
  - MA4 (the threat cut is the same rows rule on both, and threat moves with every hit);
  - MA15 (a second pull for the same timers);
  - MA16 (the guards come on both worlds, and whose call brought one cannot be told);
  - MQ2 (no branch for other quests);
  - MK2 (dead on every world: a check that cannot fall);
  - MK6 (the same AI on both);
  - BS5, BS10 (the mirror branches of BS4 / BS6, the same code with other ids).
- **U** (9): W3 (a console command), MA12 (a lethal hit inside a 1 s cast), MA13 (a second kill of the king, and nothing new),
  MQ4 (not the module), MK4 (the premise cannot be made: no ender for 40374, no GM reward), MK5 (dead), BS7 (the seat has no
  trainer recipes), BS8 (the seat has no other Blacksmithing quest), BS9 (a logout in a 1 s window).
- **M without a card** (1): W1, a log read for the lab (6.8).

## 4. Party

- if-hateforge-turnin, if-mekkatorque and if-myolor: **One** alone (`group = false`).
- if-krathok: **Orko** alone.
- if-magni-fight: **Orko** with the companion **Rogo** in a group (`[env] party = ["Rogo"]`). Rogo is the second unit on
  Magni's threat list (MA9). If Rogo is a bot like Two, it is pinned by `.bot stay` and opens from range; lab point 1.
- `.god on` in every Setup. GM is used only for the hops, the reads, the guard clear, the FALLBACK quest and skill
  moves, the killing blow and the respawn. Every dialog read is made with **GM off**: a GM skips the gossip conditions in the
  core's `PrepareGossipMenu`, so with GM on a rows world shows Mekkatorque's option 2 whatever the quests say (the C++ asks
  the condition itself, `if:44`).

### 4.1 Character and faction

The rule: the lead is of the content's faction. For a Horde player the masks of `fac:51` are 4; for an Alliance player, 2.

| Unit / quest | Gate | For Orko (Horde) | For One (Alliance) | Cite |
|---|---|---|---|---|
| Magni 2784 (faction 55) | hostile 4 | hostile: no gossip; he can be attacked | friendly: gossip and quests | `w0510:4345`, `fac:51` |
| Ironforge Guards 5595 (57) | hostile 12 | hostile: they attack by sight in 18 yd | friendly | `w0510:6454` |
| Mekkatorque 7937 (64) | hostile 4 | hostile | friendly | `w0510:7645` |
| Myolor 11145 (55) | hostile 4 | hostile | friendly | `w0510:8916` |
| Krathok 11176 (29) | hostile 2 | friendly | hostile | `w0510:8928` |
| 40489 | RequiredRaces 589 | refused | an Alliance quest; FALLBACK `.quest add` and `.quest complete`, because Har'gesh is Hateforge Quarry's | `w0507:5807` |
| 5284 | RequiredRaces 589, `RequiredSkill` 164 at 200 | refused | taken by FALLBACK `.quest add` with the four swords in the bags; turned in at Ironus by click | `w0507:3458-3461` |

Per card:
- **if-magni-fight. Lead faction: Orko** (Horde) with Rogo (Horde). The content is a fight with the Alliance's king. Faction
  55 is hostile to the Horde only, so an Alliance seat cannot attack him (the mirror of Thunder Bluff's Cairne fight).
- **if-hateforge-turnin. Lead faction: One** (Alliance). 40489 is an Alliance quest, ended at the Alliance's king.
- **if-mekkatorque. Lead faction: One** (Alliance). Mekkatorque is Gnomeregan's (faction 64), friendly to the Alliance only.
- **if-myolor. Lead faction: One** (Alliance). Myolor is Ironforge's, and the premise quest 5284 is Alliance only.
- **if-krathok. Lead faction: Orko** (Horde). Krathok is Orgrimmar's (faction 29), friendly to the Horde only.

Pali would do the same as One, and Rogo the same as Orko; One and Orko are the default leads.

## 5. Card plan (5 cards)

| Card | Folder | Lead | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|---|
| if-magni-fight | `Magni-Bronzebeard` | Orko + Rogo | i1 / i2 / w2 | i3 / w1 | Setup; Alone; Pair; Errors; Last; Clean | W2, MA1-MA3, MA5-MA11, MA14 | about 3 min |
| if-hateforge-turnin | `Assaulting-Hateforge` | One | i1 / i2 / w2 | i3 / w1 | Setup; Ready; Turn-in; Clean | W2, MQ1, MQ3 | about 1 min |
| if-mekkatorque | `Mekkatorque` | One | i1 / i2 / w2 | i3 / w1 | Setup; Hello; Clean | W2, MK1, MK3 | about 40 s |
| if-myolor | `Myolor-Sunderfury` | One | i1 / i2 / w2 | i3 / w1 | Setup; Hello; Prepare; Weaponsmith; Offer; Switch; Clean | W2, BS1, BS3, BS4, BS6 | about 2 min |
| if-krathok | `Krathok-Moltenfist` | Orko | i1 / i2 / w2 | i3 / w1 | Setup; Hello; Clean | W2, BS2, BS3 | about 40 s |

There is one card per mechanic group for both modes, and no `-cpp` twin. A card tells the modes apart by W2's class, read in
its Setup.

`expect_fail` per world. Each one names its defect and is lifted when the fix is applied and its run is green. A module
defect that the SHEET only notes is recorded, not expect-failed:

| Card | i1 / i2 / w2 (C++) | i3 / w1 (rows) |
|---|---|---|
| if-magni-fight | none (Errors is recorded only, module defect 1) | `["Alone", "Pair", "Last"]` (R1: MA2-MA3, MA5, MA7, MA9-MA11) |
| if-hateforge-turnin | none | `["Turn-in"]` (R1: MQ1) |
| if-mekkatorque | none | none (D10: equal today) |
| if-myolor | none | `["Hello", "Offer"]` (R1 for Hello's text; D9 for the option, accepted: lifted only by DECISIONS 3's alternative). Switch is cannot_judge on rows by its premise (no option), not expect-failed |
| if-krathok | none | `["Hello"]` (R1: BS2) |

Expected:
- **C++ today:** green on every judged step.
- **Rows today:** red where listed; the rest green.
- **After R1:** green on both, except if-myolor's Offer on rows (D9, accepted).

No `expect_fail` sits on a step that is cannot_judge by its premise. The premises (W2's class, the quest status before a
read, GM off, Orko's distance for MA7) are separate checks.

**Split across worlds:** yes. Each card is one file, run on a C++ world and on a rows world; maps 0 and 1 are per world, so the
runs share nothing. **Within one world:**
- if-mekkatorque, if-myolor and if-krathok read Magni (W2) under GM and change nothing on him, so they may run together, and
  with if-hateforge-turnin;
- if-hateforge-turnin and `hq-hargesh` (Hateforge Quarry) both move 40489 on One: not at the same time on one world;
- if-magni-fight must not run while another card stands at Magni. Its fight, its guard clear and the guard call reach the
  whole Royal Quarter, and on a rows world today Magni dies in Last until its Clean respawns him.

**Cut into sub-cards:**
- the fight is one card: every timer counts from one pull, Pair needs Alone's expired Storm Bolt, and Last needs him in
  combat;
- if-myolor is one card: Switch needs the premise built in Prepare and Weaponsmith;
- Krathok has his own card: his menu branch (`if:261`) and his faction need a Horde seat.

### 5.1 Card spec

Build them with a generator `test-cases/Ironforge/if_cards.py`, in the style of `test-cases/Thunder-Bluff/tb_cards.py` (the
`.npc aiinfo` read waited for, the marks and the `within` windows, the gossip reads, the halved active-quest count, the
`gps_probe` of `test-cases/Blackrock-Spire/bs_cards.py`).

Each card's `[card]`:
- `dungeon = "Ironforge"`, `family = "if"`, `suites = ["Ironforge"]`, `covers = ["modules/mod-zone-ironforge/"]`;
- `depends` = `core:modules/mod-zone-ironforge/`, the rows update `rows:<stamp of if-rows>` (once R1 has its dated update),
  and `trt:crates/trt/`;
- the setup lists: if-hateforge-turnin `[setup] quests_absent = [40489]`, if-myolor `[setup] quests_absent = [5284]`;
- a header comment that names:
  - the C++ run (i1 / i2 / w2) and the rows run (i3 / w1);
  - the world proof (W2);
  - the `expect_fail`s with their defects;
  - the lead faction line;
- `trash`: if-magni-fight `clear` (the six Ironforge Guards within 35 yd of Magni, by `.damage`); the others `n/a` (nothing
  hostile to the seat at the subject, `trash_why`).

Quotes cite the row ids. English text. No task ids in code comments.

Rules every card keeps:
- **Setup = the shortest legal way to the subject:**
  - `.gm on`, `.god on`, one `.go creature <guid>` (or `.go xyz` for the fight), wait 8 s;
  - `.gps` and the same-level premise (|dz| < 3, within 15 yd of the subject);
  - `TargetByName` (a frame late, then read again), then `.npc aiinfo` with the class as the W2 premise;
  - the quest premises, then `ClearTarget()` and `.gm off`.
  - `forbid_err` from Setup, with `new_only` from the first step after it.
- **A hop that lands near a hostile pulls it.** A level 60 pulls from about 23 yd, and a spawn near a walk leg's end within
  5 yd. The Alliance cards and if-krathok land on friendly ground only. The fight card lands under `.gm on`, clears the guards
  first, and lets Magni pull only after `.gm off` (mark g). Rogo's pin is 33 yd or more from the two guards left (2085, 2024).
- **GM off before every dialog read, and every wire `seen` window starts at least 2 s after `.gm off`.** A GM in GM mode is
  sent what a player is not (`GameObject.cpp:1278-1284`), and the client drops it only at the next visibility pass (about 2 s).
  A GM also skips the rows' gossip conditions (4).
- **A quest's server state is read by `.quest status <id>` ("Quest ID: N - [COMPLETE] - Rewarded: No (...)",
  `Commands.cpp:4276`).** `.quest complete` is never a premise by itself: where it is used (40489's kill), its effect is read
  back by `.quest status`.
- **The client is benilla.** These are assumptions, each marked unverified until a first run records it (lab point 2):
  - the gossip text substrings ("Gnomeregan Reclamation Facility", "keeper of the Great Forge", "expert craftsmanship");
  - the option title "I wish to become an armorsmith.";
  - Magni's say "Good fortunes to you", and the speaker strings in the chat and combat log.

  The judged reads are the dialog kind, the option and quest counts, `.quest status`, the `.setskill` reply, Lua health
  percentages and the wire `spell <id> by <entry>` records. benilla has no `GetNumGossipActiveQuests`: count the active
  quests as `GetGossipActiveQuests()` values divided by 2.
- **A chat `forbid` needs a chat line inside its window.** Each such window carries a `.gps` reply as its own premise, with
  `TargetUnit('player')` first (`gps_probe`), so an empty chat log cannot pass as green. Windows close on the end mark, not on
  a read printed after it.
- **No `wait_for` on a line that one mode never produces.** Magni's say (rows today), his spell records (rows today) and the
  switch's effects (rows) are read in windows hung on the seat's own act; the only `wait_for`s are on the `.npc aiinfo`,
  `.quest status` and `.gps` replies, which both modes print.
- **Timing.** The R1 rows are EventAI timer rules on the 500 ms tick, not a spell list, so the windows are the C++ time
  -1..+2 s. (A spell list ticks every 1.25-1.35 s; none is used here.)
- **Played where a player can:**
  - the dialogs by `{ click = <guid> }`, then `SelectGossipOption(1)`, `SelectGossipActiveQuest(1)`, `CompleteQuest()`,
    `GetQuestReward(1)` and `CloseGossip()`;
  - the walk from Ironus to Myolor (15.8 yd) by `trt walk`;
  - the fight by `AttackTarget()`, `{ melee = true }` before each long wait, an `until` on `CheckInteractDistance('target', 3)`
    before the first swing of a step, and Rogo's own act (lab point 1).
- **Every window hangs on a mark set by the act and ends inside its step** (`k`, `g`, `a`, `k`, `t`, `b1`, `b2`, `e`, `l`,
  `r`, `w`, `s`). Lua clocks are cleared per step, and each step has its own premise.
- There is no escort or follower in this module (lesson h does not apply).
- Do not run between 02:00 and 03:00 (event 152's console errors redden `forbid_err`).

Per card:

- **if-magni-fight** (Magni 2088). Lead faction: Orko (Horde), with Rogo. Only the Horde can attack the Alliance's king
  (faction 55, hostile 4).
  - **Setup.**
    - `.gm on`, `.god on` (and for Rogo, lab point 1).
    - `.go xyz -4863.11 -1025.69 505.8` (4 yd in front of him on the dais, o 2.29 to face him); the same-level premise.
    - `.npc aiinfo` (W2).
    - FALLBACK clear: `TargetByName('Ironforge Guard')` and `.damage 6000`, six times, nearest first (guids 1757, 2027, 2025,
      2086, 2028, 2081; 5737 hp each). Premise: six Ironforge Guard deaths in the combat log, and no Magni line. `.damage`
      calls `DamageTaken` (`Commands.cpp:2986-3045`), but only on the guard selected; Magni is not hit. The NO_AGGRO
      Archesonus and Barin stay.
    - Rogo is pinned 12 yd in front of Magni at -4857.86 -1031.73 (z by the floor table) by `.bot stay Rogo`: beyond melee,
      33 yd and more from the two guards left, in his line of sight (lab point 4).
    - A fresh `trthp()` read says Magni is out of combat with full health (premise), and no `attack start by 2784 on
      player-` (Rogo) from the hop to the Setup's end.
  - **Alone.** `.gm off` (mark g). Only Orko goes in: `{ melee = true }`, `AttackTarget()`. Read:
    - MA1: wire `attack start by 2784 on player [` g..g+4 (mark a), and melee hits on Orko;
    - MA2: Thunder Clap a+14..a+17 and a+29..a+32;
    - MA3: Knock Away a+19..a+22 (mark k). Orko is held off melee for 3 s after k (no walk-in), then walks back;
    - MA5: Avatar a+24..a+27;
    - MA6: no Charge a..k;
    - MA7: a Charge k..k+3, when Orko stands at least 8 yd from him at k+0.5 (`trthp()` distance; else n/a);
    - MA8: no Storm Bolt a..a+32;
    - `.list threat` at a+31 (`Commands.cpp:1381-1398`) with two premises: "Player Orko (" is on the list and "Player Rogo ("
      is not (MA4's before-read is recorded from the same reply).
  - **Pair.** At a+33 Rogo opens from range (a ranged opener on the wire, `spell <id> by player-`, lab point 1; mark t). Read:
    - MA9: a Storm Bolt t..t+3 (mark b1; its target recorded), and a second b1+0.8..b1+3.5 (mark b2; on the victim);
    - MA10: no third Storm Bolt b2+1..b2+9;
    - `.list threat` at t+6, recorded.
    Without Rogo's opener in t..t+3 the step is cannot_judge (`when`), not red.
  - **Errors.** The fight goes on for 6 s (mark e at the step's start). Recorded only: the console line "EnterEvadeIfOutOfCombatArea
    used for creature entry 2784" in e..e+6 (MA14, module defect 1). `forbid_err` with `new_only` judges any other error; the
    known line is allowed by name on C++ (module defect 1) and its `allow` says so. A `.gps` probe sits inside the window.
  - **Last.** Premise: no `start 20685 by 2784` in the 1.5 s before the act (else cannot_judge: MA12's case). Orko selects
    Magni and says FALLBACK `.damage 999300` (mark l): a killing blow by the shortest way, since the subject is what he does
    with it. Read:
    - MA11: `spell 17233 by 2784` l..l+2;
    - his health at least 95% (Lua `UnitHealth('target') / UnitHealthMax('target')`) at l+2 and l+4;
    - on a rows world today he dies at l (red, expect-failed). The step records the death and goes on to Clean.
  - **Clean.** `.gm on`. Rogo follows (`.bot follow Rogo`), Orko selects Magni: if he is dead, `.respawn`
    (`Commands.cpp:4979-5000`), and `.npc aiinfo` answers again (premise: he is back). One hop 60 yd west to open hall floor
    (FALLBACK). Wire: Magni leaves combat within 15 s; his health is full. The guards come back after 300 s (`cre`).
- **if-hateforge-turnin** (Magni 2088). Lead faction: One (Alliance). 40489 is an Alliance quest, ended at Magni.
  - **Setup.** `.go creature 2088`; the same-level premise; `.npc aiinfo` (W2); `.quest status 40489` "[NONE] - Rewarded: No".
    If it is not NONE (an `hq-hargesh` run left it), FALLBACK `.quest remove 40489`, then read it again.
  - **Ready.** FALLBACK `.quest add 40489` and `.quest complete 40489` with One selected (Har'gesh is Hateforge Quarry's
    subject). `.quest status 40489` "[COMPLETE]" (premise). `GetItemCount(60694)` 0 (premise).
  - **Turn-in.** GM off; wait 2 s. Click Magni (mark k). `GossipFrame` or `QuestFrame` shown k..k+2. Active quests 1 (halved
    count). `SelectGossipActiveQuest(1)`, `CompleteQuest()`, `GetQuestReward(1)` (mark r). Read:
    - `.quest status 40489` "Rewarded: Yes" r..r+3 (premise of the rest);
    - MQ1: a monster say from Magni in r..r+3, its text holding "Good fortunes to you" (unverified); his talk emote recorded;
    - MQ3: no second monster say from Magni in r+0.5..r+6; a `.gps` probe at r+5 inside the window.
  - **Clean.** FALLBACK `.quest remove 40489` ("[NONE] - Rewarded: No") and `.additem 60694 -1` (`GetItemCount(60694)` 0).
- **if-mekkatorque** (Mekkatorque 2575772; Magni 2088 for W2). Lead faction: One (Alliance). Mekkatorque is Gnomeregan's.
  - **Setup.** `.go creature 2088`, `.npc aiinfo` (W2). Then `.go creature 2575772` (`setup_reason`: Mekkatorque's class is the
    same on both worlds, so the proof is Magni's) and the same-level premise. `.quest status 40374` "Rewarded: No" and
    `.quest status 40371` read (premises of MK3: condition 83029 is false).
  - **Hello.** GM off; wait 2 s. Click Mekkatorque (mark k). Read:
    - MK1: `GossipFrame` shown k..k+2; `GetGossipText()` holds "Gnomeregan Reclamation Facility" (unverified); the available
      and active quest counts recorded (2929 depends on the seat);
    - MK3: `GetNumGossipOptions()` 0.
    - `CloseGossip()`.
  - **Clean.** `.gm on`. Nothing to undo.
- **if-myolor** (Myolor 2010, Ironus 2029; Magni 2088 for W2). Lead faction: One (Alliance). Myolor is Ironforge's, and 5284 is
  an Alliance quest.
  - **Setup.** `.go creature 2088`, `.npc aiinfo` (W2). Then `.go creature 2010` (`setup_reason` as above) and the same-level
    premise. `.quest status 5284` "[NONE] - Rewarded: No" and `.quest status 5283` "[NONE]". `.setskill 164 1 1` answers the
    error line (premise: One has no Blacksmithing; a set line ends the run as cannot_judge, lab point 6).
  - **Hello.** GM off; wait 2 s. Click Myolor (mark k). Read:
    - BS1: `GossipFrame` shown k..k+2; `GetGossipText()` holds "keeper of the Great Forge" (unverified);
    - BS3: `GetNumGossipOptions()` 0.
    - `CloseGossip()`.
  - **Prepare.** GM on. FALLBACK, the shortest way to a weaponsmith of 225:
    - `.learn 2018`, `.learn 3100`, `.learn 3538`; then `.setskill 164 225 225` answers the set line (premise);
    - `.additem 3853 4` (four Moonsteel Broadswords) and `.quest add 5284`; `.quest status 5284` "[COMPLETE]" (premise:
      `.quest add` completes it at once with the items in the bags, `Commands.cpp:4144-4146`).
  - **Weaponsmith.** GM off. `trt walk` to Ironus (15.8 yd, the forge floor). Click Ironus, `SelectGossipActiveQuest(1)`,
    `CompleteQuest()` (mark w). Premises: `.quest status 5284` "Rewarded: Yes" w..w+3; wire `spell 9789` w..w+3 (the reward
    teaches 9787). `trt walk` back to Myolor.
  - **Offer.** Click Myolor (mark k). BS4: `GetNumGossipOptions()` 1 (the title "I wish to become an armorsmith." recorded).
  - **Switch.** Premise: the option is there (else cannot_judge). `SelectGossipOption(1)` (mark s). Read:
    - `GossipFrame` hidden s..s+1;
    - BS6: `.quest status 5284` "[NONE] - Rewarded: No" s..s+2;
    - BS6: at s+3, GM on, `.setskill 164 225 225` answers the set line, not the error (the skill came back after 1 s);
    - BS6: GM off, wait 2 s, a fresh click: `GetNumGossipOptions()` 0;
    - the spellbook's "Weaponsmith" (Lua scan) recorded.
  - **Clean.** GM on. `.unlearn 9787`, `.unlearn 9785`, `.unlearn 3538`, `.unlearn 3100`, `.unlearn 2018` (lab point 6),
    `.quest remove 5284`. Premise: `.setskill 164 1 1` answers the error line again (no Blacksmithing), `.quest status 5284`
    "[NONE] - Rewarded: No".
- **if-krathok** (Krathok 3428; Magni 2088 for W2). Lead faction: Orko (Horde). Krathok is Orgrimmar's.
  - **Setup.** `.go creature 2088` under GM (Magni is hostile to Orko, so the hop is GM-only and short), `.npc aiinfo` (W2).
    Then `.go creature 3428` (`setup_reason`: Krathok is on map 1) and the same-level premise.
  - **Hello.** GM off; wait 2 s. Click Krathok (mark k). Read:
    - BS2: `GossipFrame` shown k..k+2; `GetGossipText()` holds "expert craftsmanship" (unverified);
    - BS3: `GetNumGossipOptions()` 0.
    - `CloseGossip()`.
  - **Clean.** `.gm on`. Nothing to undo.

## 6. Open checks (the lab, read-only)

Eight points: seven SELECT groups and one log read. Run each on the world DB of i2 (C++) and i3 (rows), and on w1 / w2 if
they are to run these cards. Answer per world in the port notes, then add a section 9.x
here. Points 1, 2 and 3 decide whether a world can run the cards at all.

1. The units as each world has them (W2, 1.1):
   ```sql
   SELECT `entry`, `name`, `level_min`, `health_max`, `faction`, `npc_flags`, `unit_flags`, `gossip_menu_id`, `spell_list_id`, `detection_range`, `ai_name`, `script_name`, `flags_extra` FROM `creature_template` WHERE `entry` IN (2784, 7937, 11145, 11146, 11176, 5595, 1274, 8879);
   ```
   Expected: 2784 = 63, 999300, 55, 3, 4160, 61481, 0, 20, **'EventAI'** (C++ and rows alike: the `sh` update),
   `boss_magni_bronzebeard`, 557064; 7937 = 63, 64, 3, 41449, '', `npc_tinker_mekkatorque`; 11145 / 11176 = 53, 55 / 29, 3,
   menu 0, '', `npc_blacksmithing_specialisations`; 5595 = 55, 5737, 57, 'EventAI'. An `ai_name` '' on 2784 means the `sh`
   update is not applied on that world (record it; W2's rows class is then `AggressorAI`).
2. The spawns and what stands round Magni (1.2, the fight's clear and Rogo's pin):
   ```sql
   SELECT `guid`, `id`, `map`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecsmin`, `spawntimesecsmax`, `wander_distance`, `movement_type` FROM `creature` WHERE `id` IN (2784, 7937, 11145, 11146, 11176);
   SELECT `c`.`guid`, `c`.`id`, `t`.`name`, `t`.`faction`, `c`.`spawntimesecsmin`, ROUND(SQRT(POW(`c`.`position_x` + 4865.73, 2) + POW(`c`.`position_y` + 1022.67, 2)), 1) AS `yd` FROM `creature` `c` JOIN `creature_template` `t` ON `t`.`entry` = `c`.`id` WHERE `c`.`map` = 0 AND POW(`c`.`position_x` + 4865.73, 2) + POW(`c`.`position_y` + 1022.67, 2) < 2025 ORDER BY `yd`;
   SELECT `guid`, `event` FROM `game_event_creature` WHERE `guid` IN (2088, 2356, 3489, 1757, 2027, 2025, 2086, 2028, 2081);
   ```
   Expected: the guids of `cre`; eight guards within 39 yd (1757, 2027 at 17 yd; 2025, 2086 at 27 yd; 2028, 2081 at 35 yd;
   2085, 2024 at 38 yd), respawn 300 s; Kwee's two guids in events 111 and 8 only.
3. Magni's rows as each world has them (D1, D3, R1's base):
   ```sql
   SELECT * FROM `creature_ai_events` WHERE `creature_id` = 2784;
   SELECT * FROM `creature_ai_scripts` WHERE `id` IN (SELECT `action1_script` FROM `creature_ai_events` WHERE `creature_id` = 2784);
   ```
   Expected: 9026001 alone (type 36, 20686, flags 1) and its MODIFY_THREAT -25 script. Any other row changes D1 / D3.
4. The quests and their relations (MQ1, MK3, BS4):
   ```sql
   SELECT `entry`, `Title`, `MinLevel`, `QuestLevel`, `RequiredRaces`, `RequiredSkill`, `RequiredSkillValue`, `PrevQuestId`, `ExclusiveGroup`, `ReqItemId1`, `ReqItemCount1`, `ReqCreatureOrGOId1`, `RewSpellCast`, `CompleteScript` FROM `quest_template` WHERE `entry` IN (40489, 40488, 5283, 5284, 5301, 5302, 40371, 40374, 80750, 2929);
   SELECT 'giver', `id`, `quest` FROM `creature_questrelation` WHERE `quest` IN (40489, 5284, 5302, 40371, 40374) UNION ALL SELECT 'ender', `id`, `quest` FROM `creature_involvedrelation` WHERE `quest` IN (40489, 5284, 5302, 40371, 40374);
   ```
   Expected: 40489 `CompleteScript` 0; 5284 = 589, 164, 200, 3853 x4, 9789; **no row for 80750**; 40489 given by 60869, ended
   by 2784; 5284 at 11146; 40371 / 40374 with no relation.
5. Mekkatorque's rows and the texts (MK1, MK3, D10, BS1, BS2, MQ1):
   ```sql
   SELECT * FROM `gossip_menu` WHERE `entry` IN (41449, 61481, 3937, 3953);
   SELECT `menu_id`, `id`, `option_text`, `option_id`, `npc_option_npcflag`, `action_menu_id`, `action_script_id`, `condition_id` FROM `gossip_menu_option` WHERE `menu_id` IN (41449, 61481);
   SELECT * FROM `conditions` WHERE `condition_entry` IN (83015, 83019, 83027, 83029);
   SELECT * FROM `gossip_scripts` WHERE `id` = 4144901;
   SELECT `ID`, `BroadcastTextID0` FROM `npc_text` WHERE `ID` IN (3937, 3953, 60002);
   SELECT `entry`, LEFT(`male_text`, 80) FROM `broadcast_text` WHERE `entry` IN (6475, 6488, 60002, 66155);
   ```
   Expected: as `gm`, `gmo`, `cond`, `gs`, `nt`, `bt` (Sources). No gossip_menu row for 3937 or 3953 as a menu id.
6. The spec quests' NPCs and the swords (if-myolor's Prepare):
   ```sql
   SELECT `entry`, `name`, `RequiredSkill`, `RequiredSkillRank`, `Spells_1_SpellId` FROM `item_template` WHERE `entry` IN (3853, 7937, 60694);
   SELECT `guid`, `id`, `position_x`, `position_y`, `position_z` FROM `creature` WHERE `id` IN (11146, 5164, 11177, 11178);
   ```
   Expected: 3853 Moonsteel Broadsword; Ironus at guid 2029, 15.8 yd from Myolor. (The item column names follow the world's
   `item_template`; adjust if they differ.)
7. The free id block (R1):
   ```sql
   SELECT 'cae', `id` FROM `creature_ai_events` WHERE `id` BETWEEN 5200001 AND 5200099 UNION ALL SELECT 'cas', `id` FROM `creature_ai_scripts` WHERE `id` BETWEEN 5200001 AND 5200099 UNION ALL SELECT 'cond', `condition_entry` FROM `conditions` WHERE `condition_entry` BETWEEN 5200001 AND 5200099 UNION ALL SELECT 'qes', `id` FROM `quest_end_scripts` WHERE `id` BETWEEN 5200001 AND 5200099 UNION ALL SELECT 'gm', `entry` FROM `gossip_menu` WHERE `entry` BETWEEN 5200001 AND 5200099;
   ```
   Expected: no row.
8. The log read: the world log of each world at its last start holds `ldr:21` ("Ironforge's scripts registered from the
   module") on C++ worlds, and no such line (or `ldr:17`) on rows worlds (W1).

## 7. Notes for the first runs, lab questions

1. The seats: One (Alliance) and Orko (Horde); the companion Rogo. Is Rogo a bot (as Two is in Thunder Bluff) or a seat of its
   own? Can `.god on` be given to it (with Rogo selected)? Which act puts Rogo on Magni's list from 12 yd: a ranged attack
   (Throw 2764, Shoot 2480 / 7918 / 7919) or a heal on Orko? Record the wire record that marks t. Record the levels and the
   40489 / 5284 / 40374 status of One, and One's professions.
2. benilla's gossip API: do `GetGossipText()`, `GetNumGossipOptions()`, `GetGossipActiveQuests()`,
   `SelectGossipActiveQuest(1)` and `SelectGossipOption(1)` return the server's strings? Record the exact texts of 3937, 3953
   and 60002, the option's title, and Magni's say with its chat type and speaker. Until then every text clause is unverified.
3. The guard clear: do six `.damage 6000` with `TargetByName('Ironforge Guard')` kill 1757, 2027, 2025, 2086, 2028 and 2081 in
   that order from the fight spot (the guards stand 3.5 yd lower, under the dais)? Does any far guard come at the pull (MA16)?
   If one reaches Orko or Rogo, record it; with `.god on` the fight goes on.
4. Rogo's pin at -4857.86 -1031.73: on the dais or the floor? Is Magni's line of sight to it clear (Storm Bolt needs it)? Take
   the z from vmapfloor and record it.
5. Knock Away's push: where does Orko land after k (distance to Magni at k+0.5)? If he lands under 8 yd, MA7 is n/a on that
   run; record it, and if it is always so, drop MA7's expect and keep the Charge recorded. Is the line from Magni to where Orko
   lands clear (the throne room's pillars)?
6. if-myolor's seat: does `.learn 2018` give One the Blacksmithing skill line, and does `.unlearn 2018` (with the other ranks)
   take it away again, so that `.setskill 164 1 1` answers the error? If not, record what is left and fix Clean before the
   second run. Does the 5284 turn-in need the skill at 200 (it is set to 225), and does 9789 come from Ironus or from One?
7. Last on C++: is the health read 95% or more at l+2 (Lay on Hands at the next spell update)? On rows: does `.respawn` with the
   dead Magni selected bring him back at once, with his EventAI class?
8. The rows tick: if a rows world after R1 reads a timer outside the C++ window by more than 1 s, widen the window and say so.

## 8. Coverage check (Opus, 2026-11-14)

This is an independent inventory of the module (3 names, 372 + 22 lines of C++, the README and the conf) against the world rows
on fork/1181dev cd020242e. The only rows for the module's units are `sh`'s one Knock Away rule for Magni and the base rows of
Mekkatorque's option 2.

### 8.1 Every row to its card

Read by the cards: W2; MA1-MA3, MA5-MA11, MA14; MQ1, MQ3; MK1, MK3; BS1-BS4, BS6.

No card:
- M: W1 (a log read, 6.8);
- E: MA4, MA15, MA16, MQ2, MK2, MK6, BS5, BS10;
- U: W3, MA12, MA13, MQ4, MK4, MK5, BS7, BS8, BS9.

### 8.2 Module defects and rows defects

Module defects, each fixed on a branch off fork/1181dev. What the cards cannot see is said per item.

1. **Medium.** `if:208` calls `EnterEvadeIfOutOfCombatArea` for an entry that has no case (`ScriptedAI.cpp:294-342`). In combat
   it writes "EnterEvadeIfOutOfCombatArea used for creature entry 2784, but does not have any definition." to the error log
   every 2.5 s, which reddens every `forbid_err` near him on a C++ world, and it never leashes him. Fix: drop the call (the
   core's own evade stays). Seen by if-magni-fight's Errors step, recorded only.
2. **Medium.** `if:309`, `if:330`: `SetSkill(164, 0, 0)` resets **every** quest whose `RequiredSkill` is Blacksmithing to not
   started and deletes its row (`Player.cpp:7206-7227`), not only the four specialisation quests. A player who switches can
   take and turn in again every Blacksmithing quest he had done, with its rewards, and can repeat that at each switch. Fix:
   do not drop the skill; remove only the old specialisation spell and its dependants (`RemoveSpell(9787)` or `(9788)`) and the
   two quests of that side, as the `RemoveQuest` lambda does. Not read (BS8).
3. **High.** `if:309`, `if:330`: the same call wipes every spell of the skill line "regardless of training method"
   (`Player.cpp:7369`). `GetKnownItemRecipes` (`if:274-301`) saves and relearns only the recipes an item taught, so every
   recipe bought from a trainer is lost for good (with the specialisation's sub-specialisations, which is intended). Fix: the
   fix of item 2 (no skill wipe) keeps them; else save every known spell of skill line 164 and relearn all but the old
   specialisation. Not read (BS7).
4. **Low.** `if:41-42`: option 1 needs quest 80750, which does not exist (80750 is the item Thornfist), so the option and the
   whole of action 1 (`if:56-79`) can never run. The gnome chain it belonged to is "[DEPRECATED]" (40371, 40374). Fix: drop the
   option and action 1, or point it at the right quest if the chain is revived. Not read (MK2, MK5).
5. **Low.** `if:58-78`, inside the dead action 1: `IMMUNE_TO_NPC` is set and never cleared, and the 3 s lambda holds the raw
   player pointer, so a logout in those 3 s would touch a freed player. Fix: with item 4, none; if kept, capture the player's
   guid and look him up, and clear all three flags. Not read.
6. **Low.** `if:133-137`: when Lay on Hands cannot be cast (he is casting Storm Bolt, or silenced), the hit is still cut to 1
   health and the flag stays false, so every killing blow is cut again until a cast succeeds. Fix: cut the hit only when the
   cast is OK, or set the flag either way. Not read (MA12).
7. **Trivial.** `if:153-173`, `if:199-205`: with one attacker the Storm Bolt check, and with the victim in melee the Charge,
   run on every update (the timers stay expired). Kept as the measured behaviour (MA6-MA9); a retry in 1 s would do.
8. **Trivial.** `if:256`: "I wish to become an weaponsmith." (an). Fix: "a weaponsmith". The enum name `NPC_KRATHOK_MOLENFIST`
   (`if:234`) misspells Moltenfist. Not read.
9. **Doc.** `if:17-21`: "SD%Complete: 100" and no SDComment. Fix: name the three scripts, the quest 40489 hook and the switch.
   Not read.
10. **Doc.** `readme:15`: "the core gives the creatures their `ai_name`". Only Magni has one (`sh:33-36`), a one-rule
    `EventAI`; the others are ''. With the module off, Magni fights with melee alone, the turn-in is silent and the blacksmiths
    have no text or switch until R1 exists. The README should say so and name R1's update once it lands. Not read.
11. **Medium.** `if:312-321`, `if:333-342`: the skill, its ranks and the item recipes come back by a lambda on the player's
    own event queue 1000 ms after the wipe. A logout, a crash or a server stop inside that second drops the queue, and the
    player is saved with no Blacksmithing at all and both specialisation quests reset. Fix: with item 2 there is nothing to
    restore; else restore at once in the select, not after a delay. Not read (BS9).

Rows defects:

- **R1** (high): D1, D3, D6, D8. On a rows world Magni fights with melee alone and dies at the first killing blow, the 40489
  turn-in is silent, and the blacksmiths show the core's default text. Fix: a rows wip package (`wip_updates/` per table) with
  ids from the free block **5200001-5200099** (Ironforge's). The block was checked three ways:
  - `git grep -E '\b52000[0-9][0-9]\b'` over `sql/`, `modules/` and `src/` on fork/1181dev cd020242e: no hit;
  - every id is at most 5200099, below 16777215 (mediumint: `gossip_menu.entry`, `conditions.condition_entry`, the script
    tables' `id`);
  - no overlap with the blocks of the other zone SHEETs on fork/tc/cards-new-way: Undercity 1018101-1018199, Western
    Plaguelands 2800001-2800099, Thunder Bluff 3057001-3057099, Teldrassil 3568001-3568099, Loch Modan 3800001-3800099, Balor
    4169800-4169899, Stonetalon 4276001-4276099, Searing Gorge 5100001-5100099, Westfall 5400001-5400099, Silverpine
    6497001-6497099. The generator asserts the range.

  The rows:
  - `creature_ai_events` for 2784 (`ai_name` 'EventAI' and `script_name` kept; 9026001 kept). Timer rules are
    EVENT_T_TIMER_IN_COMBAT 0 with `event_flags` 9 (REPEATABLE | CHECK_RESULT), params in ms:
    - 5200001 Storm Bolt: 10000-10000, repeat 11000-11000, action 5200001;
    - 5200002 Knock Away: 20000-20000, repeat 20000-20000, action 5200002;
    - 5200003 Avatar: 25000-25000, repeat 25000-25000, action 5200003;
    - 5200004 Thunder Clap: 15000-15000, repeat 15000-15000, action 5200004;
    - 5200005 Charge: 10000-10000, repeat 5000-5000, action 5200005;
    - 5200006 Lay on Hands: EVENT_T_DAMAGE_TAKEN 37, percent 0 (the killing blow), mode 1 CLAMP, `event_flags` 0 (once per
      life, reset by an evade), action 5200006.
  - `creature_ai_scripts`:
    - 5200001: CAST_SPELL 15, 20685, target `TARGET_T_HOSTILE_RANDOM_NOT_TOP`; then, delay 2, CAST_SPELL 20685 on the victim
      (`TARGET_T_HOSTILE`) (`if:153-173`; D2);
    - 5200002: CAST_SPELL 20686 on himself (`if:175-181`); the hit's threat cut stays `sh`'s 9026001;
    - 5200003: CAST_SPELL 19135 on himself; 5200004: CAST_SPELL 23931 on himself;
    - 5200005: CAST_SPELL 22911 on the victim (`if:199-205`);
    - 5200006: CAST_SPELL 17233 on himself (`if:131-139`; the clamp leaves 1 health, the heal comes at the next spell update
      as on C++).
  - `conditions` 5200001: SCRIPT_LOADED 62, flags reversed and swapped, so it is true only while no C++ script answers to
    Magni's script name (the step's source, Magni, as the condition's target). The flag bits are a wip check against
    `Conditions.h` and the Grim Reaches package's 9420001.
  - `quest_template` 40489: `CompleteScript` 5200010. `quest_end_scripts` 5200010, both steps with `condition_id` 5200001:
    - delay 0, TALK 0, broadcast 66155, chat type say, source Magni (`if:105`);
    - delay 0, EMOTE 1, emote 1 (TALK) (`if:106`).
  - `creature_template` 11145: `gossip_menu_id` 5200020; 11176: `gossip_menu_id` 5200021 (`script_name` kept).
  - `gossip_menu` (5200020, text 3937) and (5200021, text 3953), condition 0 (`if:261`). No option: the switch stays C++ (D9,
    DECISIONS 3).
  - Nothing for Mekkatorque: the rows already match (D10).
  - Wip checks before the GO review: D14 (CHECK_RESULT on a CAST_FAIL_TOO_CLOSE), that CHECK_RESULT keeps 5200001 due when the
    first cast finds no target, the gate's flags (D7), and whether an evade resets a non-repeatable DAMAGE_TAKEN rule;
    `rows_lint` before compile.
  - Proof:
    - if-magni-fight, if-hateforge-turnin and if-krathok green on i3 / w1, and if-myolor's Hello, their R1 `expect_fail`s
      lifted;
    - on i1 / i2 / w2 still green, with no doubled say (MQ3) and nothing else doubled (1.7).

Data note, no defect: Magni's own rows gossip 61481 offers the same "Apologies, my liege..." text as Mekkatorque's option 2,
under condition 83027 and script 6148101. It is the base's, not the module's.

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | MA2-MA5, MA7, MA9 fall on a missing or early cast; MA6 / MA8 / MA10 fall on a Charge in melee, a Storm Bolt with one attacker or a third bolt; MA11 falls when he dies or stays low; MQ1 falls without the say, MQ3 on a doubled say; MK1 / BS1 / BS2 fall on the wrong dialog or text; MK3 / BS3 fall on an option that should be hidden; BS4 on a missing option; BS6 on a quest still rewarded or a skill that did not come back. MK2's absence could never fall, so it is not carded |
| 2. GM-set vs played | played: the clicks, the selects, the turn-ins, the walk at the forge, the pull, the fight, Rogo's act. GM-set: the hops, the reads, `.quest add` / `.quest complete` / `.quest remove` (40489's kill is Hateforge Quarry's; 5284's swords), `.learn` / `.setskill` / `.unlearn` (the 225 smith), the guard clear, the killing blow (`.damage`, Last's subject is his answer to it), `.respawn` |
| 3. places a player cannot reach | none: the throne room, the Great Forge, the Reclamation Facility and Orgrimmar's forge are normal ground |
| 4. which world | in the game: Magni's `.npc aiinfo` class (W2) in every Setup; d6 / rows pinned by `depends` |
| 5. shortcut kills | the six guards by `.damage` as trash; Magni is never killed on C++; on a rows world today Last kills him and Clean respawns him |
| 6. anchored windows | every window counts from a mark set by the act (`k`, `g`, `a`, `t`, `b1`, `b2`, `e`, `l`, `r`, `w`, `s`) and ends inside its step |
| 7. scaled | none |
| 8. what the cards do not see | the E and U rows (section 3); module defects 2-11; D2's second; the knockback and Charge motion (eyes, a shot per Alone); the talk emote |
| 9. console errors | `forbid_err` from Setup with `new_only`; MA14's known line is allowed by name on C++ and recorded (module defect 1) |
| 10. staleness | `depends` = `modules/mod-zone-ironforge/`, the R1 update, `trt:crates/trt/` |
| 11. Setup does only its subject | one hop per card (three cards two, with `setup_reason`), the same-level premise, the world read, the quest premises; the fight's guard clear first, under GM; if-myolor's Prepare is its own step, since the switch needs a smith |
| 12. the seat | One for the Alliance content (Magni's turn-in, Mekkatorque, Myolor); Orko for Krathok; Orko with Rogo for the attack on the Alliance king (4.1) |

## DECISIONS (for the reviewer; the default first)

1. R1's shape. **Default:** the package of 8.2: EventAI rules for Magni (he is an `EventAI` already, `sh`), a gated end script
   for 40489, and the two blacksmith menus. Alternative: a spell list for the four plain timers, EventAI only for the Storm Bolt
   pair and Lay on Hands. That splits one fight over two mechanisms for nothing a rule cannot do.
2. D2 and D4, the Storm Bolt pair's second cast and Lay on Hands when it cannot be cast. **Default:** accept the rows' "2 s
   after the first cast" and "one rule, once"; MA9's window holds both, and MA12 is not carded. Alternative: fix module defect
   6 first (cut the hit only on a cast that is OK) so that both modes do the same, then match it in R1.
3. D9, the blacksmith switch on a rows world. **Default:** accept it. The switch stays C++ only, the rows show the texts, and
   if-myolor's Offer stays expect-failed on rows. Alternative: a new core script command (drop a specialisation: remove a
   spell and its dependants, reset given quests), and the option rows under the hello's conditions; that is core work outside
   a zone.
4. Module defects 2 and 3 (the switch wipes every Blacksmithing quest and every trainer recipe). **Default:** fix them in the
   module by not wiping the skill (remove the old specialisation spell and the two quests only); if-myolor's reads stay true
   after the fix. Alternative: keep the wipe and record it; players lose recipes and can redo quests.
5. The fight's lead. **Default:** Orko with Rogo (Horde), the content's faction for an attack on the Alliance king.
   Alternative: no fight card (MA1-MA14 left uncarded). The whole combat AI, Lay on Hands and module defect 1 would then go
   unmeasured.
6. The Last step's killing blow. **Default:** one FALLBACK `.damage 999300` on Magni, and on a rows world today his death and
   `.respawn` in Clean. Alternative: no Last step (MA11 uncarded). Lay on Hands is the module's only answer to a kill, and R1's
   DAMAGE_TAKEN rule would go unproven.
7. if-myolor's seat change. **Default:** One learns Blacksmithing by GM for the card and unlearns it in Clean (lab point 6).
   Alternative: a seat that is a 225 weaponsmith for good; the card would then switch it to armorsmith and need 5284 again for
   the next run.
8. Module defect 4 (Mekkatorque's dead option 1). **Default:** drop option 1 and action 1 (with defect 5). Alternative: point
   it at a live quest if the gnome chain comes back; then MK5 needs a card.
9. Module defect 1's fix. **Default:** drop the `EnterEvadeIfOutOfCombatArea` call (`if:208`); the core's evade stays.
   Alternative: a 2784 case with a home-distance leash, and an R1 match, if EventAI has one.

## Counts

39 mechanic rows: M 22, E 8, U 9. 21 of the 22 M are read by the cards (W2 as the world proof); W1 has none (a log read).

| Class | Rows |
|---|---|
| M (22) | W1, W2, MA1-MA3, MA5-MA11, MA14, MQ1, MQ3, MK1, MK3, BS1-BS4, BS6 |
| E (8) | MA4, MA15, MA16, MQ2, MK2, MK6, BS5, BS10 |
| U (9) | W3, MA12, MA13, MQ4, MK4, MK5, BS7, BS8, BS9 |

D: 14:

| Class | Count | D |
|---|---|---|
| rows wrong | 4 | D1, D3, D6, D8 |
| module wrong | 1 | D5 |
| accepted | 3 | D2, D4, D9 |
| open | 1 | D14 |
| equal on both | 5 | D7, D10, D11, D12, D13 |

Module defects: 11 items: high 1 (item 3), medium 3 (items 1, 2, 11), low 3 (items 4-6), trivial 2 (items 7, 8), doc 2
(items 9, 10). Rows defects: R1 (high, a rows wip package, ids 5200001-5200099).

Old cards: none of the module's; the frame cards, War Effort, the coordinate hits and `hq-hargesh` are kept untouched.

New cards: 5:

| Folder | Card | Lead |
|---|---|---|
| `Magni-Bronzebeard` | if-magni-fight | Orko + Rogo (Horde) |
| `Assaulting-Hateforge` | if-hateforge-turnin | One (Alliance) |
| `Mekkatorque` | if-mekkatorque | One (Alliance) |
| `Myolor-Sunderfury` | if-myolor | One (Alliance) |
| `Krathok-Moltenfist` | if-krathok | Orko (Horde) |
