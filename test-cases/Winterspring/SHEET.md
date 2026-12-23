# Winterspring (map 1, zone 618): the audit sheet

Opus 5.5, 2026-11-14 (EPIC10 zone sheet). Same structure as `test-cases/Ironforge/SHEET.md`, `test-cases/Durotar/SHEET.md`,
`test-cases/Thunder-Bluff/SHEET.md`, `test-cases/Loch-Modan/SHEET.md` and `test-cases/Silverpine-Forest/SHEET.md`. The
owner’s rule of 2026-11-02: a zone is done like a dungeon, by its module and not by the flat cards; measure the C++ first,
then make the rows identical (rows that differ from the C++ are a rows defect unless the C++ is proven wrong, A16). Row ids
(LX3, AR8 ...) are cited in the quotes of the cards to be generated; D-numbers are the parity differences of section 1.6.

It covers the whole module `modules/mod-zone-winterspring`: **five** registered names (`ws:418-451`).
- `npc_lorax` for Lorax 10918: a gossip hello and select. While quest 5126 "Lorax's Tale" is incomplete he offers "Talk to
  me", then a chain of five options over the npc texts 3759-3763; the last one closes the window and credits 5126.
- `npc_rivern_frostwind` for Rivern Frostwind 10618 (Wintersaber Trainers): a gossip hello and select. The vendor option shows
  only at Friendly or better with the Wintersaber Trainers (589); the select opens the vendor list.
- `npc_witch_doctor_mauari` for Witch Doctor Mau'ari 10307: a gossip hello and select. Text 3375 before quest 975 "Cache of
  Mau'ari" is rewarded; after it, text 3377 and an option that makes her cast 16351 (Create Cache of Mau'ari) on the player.
- `npc_artorius` for Artorius the Amiable 14531 and Artorius the Doombringer 14535: a combat AI with a gossip hello and select.
  The option "Show me your real face, demon." (7636 incomplete, or a level 60 hunter with item 51636) starts a 10 s
  transform into the Doombringer. The Doombringer fights one hunter alone: any other attacker, or a second unit on his threat
  list, makes him vanish and summon The Cleaner 14503. He casts Demonic Frenzy and Demonic Doom, and Serpent Sting on him
  triggers Stinging Trauma.
- `npc_umi_yeti` for Umi's Mechanical Yeti 10980: an empty AI whose only hook is the hit by Unsummon Mechanical Yeti 17163
  (stop, gone 1 s later).

The sheet also covers the base data the scripts lean on: the templates and spawns, quests 5126, 969 / 975, 7636 and 5163, the
texts 3375 / 3377 / 3759-3763 and their broadcast texts, 975's start script, the vendor row, the spells, The Cleaner's script
(it lives in `mod-miscellaneous`), the core's spell script for Umi's yeti, Legacki's path and its scripts, and the EventAI rows
`sh` already gives 14531 and 10980.

The module is 475 lines: `winterspring.cpp` 453 and the loader 22. **No escort**: nothing calls the core's `ResetEscort`
(`ScriptedEscortAI.cpp:343`, X passed as Z, the known core defect), so it is not planned around.

**Count:** 45 mechanic rows: M 27, E 7, U 11 (26 M read by the five new cards; W1 is a log read for the lab).
**Cards: 5** new (`ws-` prefix, none exist): ws-lorax, ws-rivern, ws-mauari, ws-artorius, ws-yeti. No old card touches the
module.
**Rows today.** On a rows world (the module unloaded):
- Lorax shows his quests and the default text, and no "Talk to me": 5126 can be taken but never completed;
- Rivern shows the core's menu-0 vendor option "I want to browse your goods." to everyone, at any standing;
- Mau'ari shows the default text and no option, before and after 975;
- Artorius walks his path with no option: no transform, no Doombringer, no Cleaner, so 7636's head 18955 cannot drop. His
  only rule is `sh`'s Serpent Sting hit (`sh:53-54`);
- Umi's yeti runs `sh`'s 17163 rule (`sh:59`), the same as the C++, but as a `PetEventAI` (a guardian with `ai_name`
  'EventAI'), not as the C++'s empty AI (D12, open).

**D: 16** (rows wrong 6, accepted 1, open 2, equal on both 7). **Module defects: 9 items** (low 4, trivial 2, doc 3).
**Rows defects: 1** (R1, high: Lorax's chain, Rivern's gate, Mau'ari's texts and option, Artorius's option, transform and
fight; a rows wip package specified in 8.2, free id block **6180001-6180099**).

**Lead faction (4.1):**
- ws-lorax, ws-artorius and ws-yeti play **One** (neutral content, One by default): Lorax is faction 35, Artorius 1194 (no
  side), 5126, 7636 and 5163 have no race mask, and Legacki and Umi are Everlook's goblins.
- ws-rivern plays **One** (Alliance): the Wintersaber Trainers' faction 874 is hostile to the Horde, and their quests 4970,
  5201 and 5981 are Alliance only.
- ws-mauari plays **Orko** (Horde) alone: Mau'ari's chain starts with the Horde quest 6606 "A Little Luck" (RequiredRaces 434),
  whose next quest is 969, then 975.

Research only: no run, no MySQL, no lab, no trt.exe. Live-only facts are open checks in section 6; lab questions in section 7.

Sources:

- **C++** = `modules/mod-zone-winterspring/` on fork/1181dev **ad8d142a7**, read by `git show`. This worktree is tc/ws-sheet off
  fork tc/cards-new-way 3678e1b49. The module's last change is bfc12d0a1. 475 lines in all:
  - `ws` = `src/winterspring.cpp` (453), namespace `mod_zone_winterspring` (`ws:32`). Header "SD%Complete: 90", SDComment
    "Quest support: 5126 (Loraxs' tale missing proper gossip items text). Vendor Rivern Frostwind. Obtain Cache of Mau'ari"
    (`ws:17-22`); ContentData names only three scripts (`ws:24-28`).
    - `GossipHello_npc_lorax` `ws:40-51`: `PrepareQuestMenu` (`:42-43`); "Talk to me" when `GetQuestStatus(5126) ==
      QUEST_STATUS_INCOMPLETE` (`:45-46`); `SEND_GOSSIP_MENU(GetGossipTextId(pCreature))` (`:48`).
    - `GossipSelect_npc_lorax` `ws:53-83`: action INFO_DEF sends "What do you do here?" with text 3759 (`:57-60`); +1 "I can
      help you" with 3760 (`:61-64`); +2 "What deal?" with 3761 (`:65-68`); +3 "Then what happened?" with 3762 (`:69-72`); +4
      "He is not safe, i'll make sure of that." with 3763 (`:73-76`); +5 `CLOSE_GOSSIP_MENU` and
      `AreaExploredOrEventHappens(5126)` (`:77-80`). `uiSender` is never read.
    - `GossipHello_npc_rivern_frostwind` `ws:89-100`: `PrepareQuestMenu`; the option `GOSSIP_TEXT_BROWSE_GOODS` (3370,
      `ScriptedGossip.h:13`) when `IsVendor()` and `GetReputationRank(589) >= REP_FRIENDLY` (`:94-95`); the default text.
    - `GossipSelect_npc_rivern_frostwind` `ws:102-108`: `GOSSIP_ACTION_TRADE` sends the vendor list.
    - `GossipHello_npc_witch_doctor_mauari` `ws:114-128`: `PrepareQuestMenu`; when `GetQuestRewardStatus(975)`, the option
      "I'd like you to make me a new Cache of Mau'ari please." and text 3377 (`:119-123`), else text 3375 (`:124-125`).
    - `GossipSelect_npc_witch_doctor_mauari` `ws:130-139`: action INFO_DEF+1 closes and `pCreature->CastSpell(pPlayer, 16351,
      false)` (`:132-136`).
    - enum `ws:141-156`: SPELL_FOOLS_PLIGHT 23504 (never used), DEMONIC_FRENZY 23257, DEMONIC_DOOM 23298, STINGING_TRAUMA
      23299, EMOTE_POISON -1000651, the entries 14531 / 14535 / 14503, QUEST 7636; `GOSSIP_ITEM` "Show me your real face,
      demon." (`ws:158`).
    - `npc_artoriusAI` `ws:168-354`:
      - the constructor (`:170-175`) sets `m_bTransform` false and the despawn timer 0, then `Reset()`;
      - `Reset` `:186-215`: for 14531, home and `NearTeleportTo` (7909.71, -4598.67, 710.008, o 0.606) (`:191-192`), back on
        his waypoints if not on them (`:193-197`), `UNIT_NPC_FLAG_GOSSIP` (`:199`), transform 10000 ms, emote 5000 ms, not
        transforming, despawn 0 (`:201-204`). For 14535: the despawn timer 20 min if 0 (`:207-208`), **`m_hunterGuid.Clear()`**
        (`:210`), Doom 7500 ms, Frenzy 5000-8000 ms (`:211-212`);
      - `Transform` `:218-225`: `UpdateEntry(14535)`, home where he stands, idle motion, `Reset()`;
      - `BeginEvent` `:227-234`: keeps the player's guid, stops (idle), npc flags none, transforming;
      - `Aggro` `:237-245`: a hunter with no claim yet, or the claimant, claims him (the quest check is commented out, `:239`);
        anything else calls `DemonDespawn()`;
      - `JustDied` `:247-250`: home back at the spawn;
      - `DemonDespawn` `:252-279`: home back at the spawn; when triggered, summons The Cleaner 14503 where he stands
        (`TEMPSUMMON_TIMED_OR_DEAD_DESPAWN`, 20 min, `:258`) and puts every live unit of his threat list on its list with an
        `AttackStart`; then `ForcedDespawn()` (`:278`);
      - `SpellHit` `:281-288`: Serpent Sting 13555 or 25295 casts 23299 on himself, triggered, and on `CAST_OK` the emote
        -1000651;
      - `UpdateAI` `:290-353`: while transforming, the roar emote at 5 s (`:299`) and `Transform()` once 10 s are over (`:309`);
        the despawn timer: when it is over and he is alive and out of combat, `DemonDespawn(false)` (`:316-325`); then
        `SelectHostileTarget` (`:327`); a threat list of more than one calls `DemonDespawn()` (`:330`); Frenzy on himself,
        again in 15-20 s after a `CAST_OK` (`:333-339`); every 7.5 s Doom on the victim if within 25 yd (`:341-350`); melee
        (`:352`).
    - `GossipHello_npc_artorius` `ws:356-364`: the option when 7636 is incomplete, or the player is a level 60+ hunter holding
      item 51636 (`:358-359`); the default text; no quest menu.
    - `GossipSelect_npc_artorius` `ws:366-371`: closes and calls `BeginEvent` for any action.
    - `npc_umi_yetiAI` `ws:384-411`: empty `Reset`, `MoveInLineOfSight` and `UpdateAI`; `SpellHit` 17163: idle and
      `ForcedDespawn(1000)` (`:399-406`).
    - `AddSC_winterspring` `ws:418-451`.
  - `ldr` = `src/mod_zone_winterspring_loader.cpp` (22): `mod-zone-winterspring.Enable` (default true, `ldr:15`);
    "[mod-zone-winterspring] disabled by mod-zone-winterspring.Enable -- no script registered" (`ldr:17`) or
    "[mod-zone-winterspring] Winterspring's scripts registered from the module" (`ldr:21`).
  - `conf` = `conf/mod-zone-winterspring.conf.dist`: `Enable = 1` (`conf:12`).
  - `readme` = `README.md`: "the core gives the creatures their `ai_name`" (`readme:15`).
- **Core** at fork/1181dev ad8d142a7:
  - `CreatureAISelector.cpp:37-70`: the script's `GetAI` first (also for a guardian that is not a controlled pet); a pet or
    guardian with `ai_name` 'EventAI' gets `PetEventAI`.
  - `PetEventAI.cpp:34-66` (it attacks a hostile in sight when aggressive), `:180-222` (it joins its owner's fight; it
    re-follows its owner only when not following anything).
  - `Creature.cpp:895-906`: a respawn goes back to the spawn's entry (`UpdateEntry`), then `JustRespawned`.
  - `Player.cpp:14045` (`PrepareGossipMenu`), `:14406-14415` (`GetGossipTextId(pSource)`: `npc_gossip` by guid, else
    `DEFAULT_GOSSIP_MESSAGE` 0xffffff, `GossipDef.h:33`), `:14417-14445` (a menu's text is the one with the highest fitting
    condition), `:14701-14709` (`CanAddQuest`: no class check, so `.quest add 7636` works for a warrior).
  - `Commands.cpp:4110-4156` (`.quest add`), `:4276` (`.quest status`: "Quest ID: N - [STATUS] - Rewarded: ...").
  - `si` = `src/scripts/spells/spell_item.cpp:1323-1361`, `spell_release_umis_yeti` (spell 17166's `script_name`, update
    20260721013813:287): the yeti's text emote -1900169 and say -1900170; in area 2255 (Everlook) the nearest Legacki 10978
    within 30 yd: the yeti follows him, he text-emotes -1900173, runs and starts his waypoints (`si:1348-1356`).
  - `misc` = `modules/mod-miscellaneous/src/random_scripts_0.cpp:1287-1353`, `npc_the_cleaner`: Immune All 29230 on reset,
    the say -1289010 on aggro, `ForcedDespawn` on evade and when its threat list is empty after 3 s (registered `:2760`).
- **World rows** on fork/1181dev, read as files:
  - `w0510` = `sql/database_updates/world/20260510092659_world.sql` (creature_template): 10307 Mau'ari `:8479` (level 55,
    faction 855, npc_flags 3, menu 0); 10618 Rivern `:8642` (level 62, faction 874, npc_flags 7, menu 0); 10918 Lorax `:8773`
    (level 61, faction 35, npc_flags 3, menu 0); 10980 the yeti `:8812` (level 1, 70 hp, faction 7); 14503 The Cleaner `:10206`
    (level 63, 10042 hp, faction 14, `npc_the_cleaner`); 14531 Artorius the Amiable `:10234` (level 60, 26858 hp, faction 1194,
    npc_flags 1, menu 0); 14535 the Doombringer `:10238` (faction 90, npc_flags 0). `ai_name` '' for all; `script_name` the
    module's names.
  - `sh` = `20261020143700_world.sql`: `ai_name` 'EventAI' for 10980 and 14531 (`sh:33-35`), taken back from 14535
    (`sh:38`); the rules sit on the friendly entry because the AI is made once, by entry, at creation (`sh:21-24`); events
    9026010 / 9026011 on 14531, hit by 13555 / 25295, repeatable (`sh:53-54`), and 9026016 on 10980, hit by 17163 (`sh:59`);
    scripts 9026010 = CAST 23299 on himself, `data_flags` 12 (self, abort on fail), then TALK broadcast 9786 (`sh:118-119`);
    9026016 = MOVEMENT idle, then DESPAWN 1000 ms (`sh:124-125`).
  - `w0507` = `20260507165648_world.sql` (quest_template): 969 "Luck Be With You" `:1921` (10 x 12334, prev 6606, next 975);
    975 "Cache of Mau'ari" `:1927` (prev 969, SpecialFlags 2, reward 12384, "Speak to Witch Doctor Mau'ari again in a
    moment..."); 4970 `:3297`, 5201 `:3400`, 5981 `:3647` (Alliance, 589); 5126 "Lorax's Tale" `:3368` (SpecialFlags 2, no
    prev, MinLevel 55, RequiredSkill 164 and RequiredSkillValue 285: only a smith of Blacksmithing 285 is offered it; "Speak with
    Lorax. Listen to what he has to say."); 5127 "The Demon Forge" `:3369`; 5163 "Are We There, Yeti?"
    `:3393` (prev 977, source item 12928, spell-cast objective 17166 on 10978 / 7583 / 10977); 6606 "A Little Luck" `:3813`
    (RequiredRaces 434); 7636 "Stave of the Ancients" `:4028` (RequiredClasses 4, items 18952-18955, source item 18708).
  - `rel` = `20260507184157_world.sql`: Mau'ari gives 969, 975, 4801-4807 and ends them and 6606; Rivern gives and ends 4970,
    5201, 5981; Lorax gives and ends 5126 and 5127 (`rel:2739-2839`, `rel:8859-8970`); 7636 is given and ended by Vartrus
    14524 in Felwood (`rel:3401`, `rel:9480`).
  - `w0505` = `20260505222630_world.sql` (item_template): 12384 Cache of Mau'ari `:8988` (**max_count 1**); 12928 Umi's
    Mechanical Yeti `:9241` (spell 17166, 10 charges, max_count 1); 13086 Winterspring Frostsaber `:9373` (needs 589 Exalted,
    level 60); 51636 Chomper's Lost Tooth `:18439`.
  - `w0511` = `20260511053220_world.sql`: 14535 drops 18955 Artorius's Head at 100% (quest drop, `w0511:61023`).
  - `w0509` = `20260509055406_world.sql`: `npc_vendor` 10618 sells 13086 (`w0509:9051`).
  - `cre` = `base/tw_world_creature.sql:60-61`: Mau'ari 41765 (6720.53, -4712.91, 721.976), Umi 41764 (6752.67, -4639.33,
    721.837), Legacki 42308 (6705.61, -4686.18, 721.974), Rivern 42201 (8067.48, -3862.44, 763.086), Lorax 42264 (5042.13,
    -4845.89, 869.714), each 333 s; Artorius 42301 (7909.71, -4598.67, 710.008, o 0.606), 900 s, `movement_type` 2. No later
    update moves them.
  - `mv` = `base/tw_world_creature_movement.sql`, id 42301: 156 points, a loop out to about (7809, -4436) and back to
    (7909.45, -4599.58, 710.154).
  - `mvt` = `base/tw_world_creature_movement_template.sql:46`, Legacki 10978: 16 points (about 183 yd from point 1 to 14);
    point 14 runs script 303, point 16 (his spawn spot) script 308.
  - `mvs` = `base/tw_world_creature_movement_scripts.sql:58`: 303 = CAST 17163 (`data_flags` 4); 308 = says 6303, idle, face
    back, says 6304 at 4 s, emote 6305 at 8 s.
  - `qss` = `base/tw_world_quest_start_scripts.sql:58`: 975, delay 10, QUEST_EXPLORED 975. No `quest_start_scripts` or
    `quest_end_scripts` row for 5126, 7636, 969 or 5163 in the base or any update.
  - `gm` = `base/tw_world_gossip_menu.sql:41`: 2703 -> text 3375 (no creature uses menu 2703), 3761 -> text 4573. No menu for
    3377 or 3759-3763. `gmo` = `base/tw_world_gossip_menu_option.sql`: menu 0's defaults, among them "I want to browse your
    goods." (`option_id` 3, `npc_option_npcflag` 4). No `npc_gossip` row for the four guids.
  - `nt` = `base/tw_world_npc_text.sql:54`: 3375 -> 5659, 3377 -> 5661, 3759 -> 6242, 3760 -> 6244, 3761 -> 6246, 3762 -> 6248,
    3763 -> 6250.
  - `bt` = `base/tw_world_broadcast_text.sql:49-50`: 5659 "Ah, $r... I possess great knowledge a' da world...", 5661 "Mau'ari
    know why you seek her out...$B$BBring me da E'ko...", 6242 "Bite your tongue, $r...", 6244 "What it is that I do, of
    course. I brood...", 6246 "You?$B$B<Lorax laughs.>...", 6248 "I would teach him how to demon forge...", 6250 "He took the
    unforged rune covered breastplate...", 6303 "You big meanie! Who put you up to this?", 6304 "It was Umi, wasn't it?! ...",
    6305 "%s sighs." (emote), 9786 "%s is stricken by a virulent poison." (emote).
  - `st` = `base/tw_world_script_texts.sql:52`: -1000651 (emote, the same as 9786), -1289010 "You dare interfere with this
    being's testing? The battle must be fought alone! You shall all pay for this interference!" (say), -1900169 "%s marches
    around, roaring and making a ruckus." (emote), -1900170 "RAAAAAAAR!" (say), -1900173 "%s jumps in fright!" (emote).
  - `fac` = `base/tw_world_faction_template.sql:51`: 35 friendly to all; 855 and 1194 no masks (neutral); 874 friendly 2,
    hostile 4 (hostile to the Horde); 90 hostile 1 (players); 14 hostile 1; 7 none.
  - `spl` = `base/tw_world_spell_template.sql`: 16351 creates 12384; 17163 dummy, target 22, radius index 9 (`:13361`); 17166
    summons the guardian 10980, `spell_script_target` 7583, 10977, 10978; 23257 on self; 23298 a DoT, range index 4; 23299 a
    DoT on self; 23504 instakill (unused); 29230 Immune All.
- **Free id block** for R1: **6180001-6180099** (zone 618 x 10000). `git grep -E '\b618[0-9]{4}\b'` over `sql/`, `modules/`
  and `src/` on fork/1181dev ad8d142a7 finds only `6186028` (a warden scan in `src/game/Anticheat/sql/world.sql:87`, outside
  the block) and nothing in `test-cases/` on fork/tc/cards-new-way (8.2).

## 1. Inventory

### 1.1 Units, quests, texts

| Entry | Name | Facts | Spawn | AI on a C++ world | AI on a rows world |
|---|---|---|---|---|---|
| 10918 | Lorax | level 61, faction 35, gossip and quests, menu 0 (`w0510:8773`) | 42264, a ledge west of Everlook, 333 s | default (no `GetAI`) | default |
| 10618 | Rivern Frostwind | level 62, faction 874, gossip, quests, vendor (`w0510:8642`) | 42201, Frostsaber Rock, 333 s | default | default |
| 10307 | Witch Doctor Mau'ari | level 55, faction 855, gossip and quests (`w0510:8479`) | 41765, Everlook, 333 s | default | default |
| 14531 | Artorius the Amiable | level 60 elite, 26858 hp, faction 1194, gossip (`w0510:10234`) | 42301, east Winterspring, a 156-point loop, 900 s | `npc_artoriusAI` | `CreatureEventAI` (`sh`) |
| 14535 | Artorius the Doombringer | faction 90 (hostile to players), no flags (`w0510:10238`) | none: 42301 after `UpdateEntry` | the same `npc_artoriusAI` | the AI made for 14531 |
| 14503 | The Cleaner | level 63 elite, faction 14 (`w0510:10206`) | summoned | `npc_the_cleaner` (`misc`) | the same if `mod-miscellaneous` is loaded (D14) |
| 10980 | Umi's Mechanical Yeti | level 1, 70 hp, a guardian of the item's user (`w0510:8812`) | summoned by 17166 | `npc_umi_yetiAI` | `PetEventAI` (`sh:33-35`) |
| 10978 | Legacki | Everlook's goblin, runs his path when the yeti comes | 42308, Everlook, 333 s | core | core |
| 5126 (quest) | Lorax's Tale | event quest, no race mask, Blacksmithing 285 (`w0507:3368`) | | credited by the chain | cannot be completed (R1) |
| 969 / 975 (quests) | Luck Be With You / Cache of Mau'ari | 975 is credited 10 s after accept (`qss`) | | read by the hello | the same credit; the hello's text not (R1) |
| 7636 (quest) | Stave of the Ancients | hunter only, given in Felwood (`w0507:4028`, `rel:3401`) | | read by the hello | not read (R1) |
| 5163 (quest) | Are We There, Yeti? | spell-cast objective on Legacki (`w0507:3393`) | | the core's credit | the same |

Out of scope: the zone's other quests and NPCs (Donova Snowden, Umi, the Winterfall and Timbermaw content) that the module
does not name; Mau'ari's quests 4801-4807; the vendor's other rows.

### 1.2 The way in

Winterspring is map 1. A seat hops with `.go creature <guid>`. Everlook (Mau'ari, Legacki) and Lorax's ledge are friendly or
neutral ground for both sides. Rivern stands on Frostsaber Rock in the north, Artorius walks his loop in the east. A card proves
its world on Artorius (W2), so the cards for Lorax, Rivern, Mau'ari and the yeti hop twice and give a `setup_reason` for the
second hop. `.go creature 42301` follows his live spot (he walks).

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the module's startup line | `ldr:21` / `ldr:17` | none (not loaded) or `ldr:17` (Enable 0) | the world log at start: a log read for the lab (6.8) | M | n/a | none |
| W2 | Artorius's AI class tells the worlds apart | `npc_artoriusAI` (`ws:373-376`, `CreatureAISelector.cpp:37-70`) | `CreatureEventAI` (`sh:33-35`), today and after R1 | `.npc aiinfo` with Artorius selected, the reply waited for; the class is the premise of every C++ / rows expectation and is recorded | M | differs by design (the proof) | all five (Setup) |
| W3 | the module unloaded while running | the made AI stays until the unit is made again; the gossip hooks stop at once | the rows act from the next hello or creation | none: `module unload` is a console command | U | D15 | none |

### 1.4 Lorax, "LX"

| # | Mechanic | C++ | Rows (today / after R1) | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| LX1 | the quest list with the greeting | `PrepareQuestMenu` (`ws:42-43`) | `PrepareGossipMenu` (`Player.cpp:14045`) | not read on its own | E | D2 | none |
| LX2 | "Talk to me" while 5126 is incomplete | `ws:45-46` | none / option under QUESTTAKEN | option count 1 and its title after the accept | M | D1 | ws-lorax Tale |
| LX3 | no option without 5126 | `ws:45` | none / the condition | option count 0 before the accept | M | equal | ws-lorax Before |
| LX4 | the chain: five steps over texts 3759-3763 with their titles | `ws:57-76`, `nt:54`, `bt:49` | none / five menus | per select: the text's substring and the next title (unverified texts) | M | D1 | ws-lorax Tale |
| LX5 | the last option closes and credits 5126 | `ws:77-80` | none / a gossip script with QUEST_EXPLORED | the window gone, `.quest status 5126` [COMPLETE] | M | D1 | ws-lorax Tale, Done |
| LX6 | the opening text is the default | `ws:48`, `Player.cpp:14406-14415` (no `npc_gossip`) | the default (menu 0) / a menu with no text row | `GetGossipText()` recorded, the same on both | M | D2 | ws-lorax Before |
| LX7 | 5126 turned in at Lorax | `rel` | the same, once completable | the turn-in by click, `.quest status 5126` Rewarded: Yes | M | equal (cannot_judge on rows today) | ws-lorax Turn-in |

### 1.5 Rivern Frostwind, "RV"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| RV1 | the quest list with the greeting | `ws:91-92` | `PrepareGossipMenu` | not read on its own | E | equal | none |
| RV2 | the vendor option only at Friendly or better with 589 | `ws:94-95` | menu 0's default vendor option at any standing (`gmo`) / an option under REPUTATION_RANK_MIN | option count 0 at Neutral, 1 at Friendly, its title | M | D3 | ws-rivern Below, Friendly |
| RV3 | the select opens the vendor list | `ws:102-105` | the default option's vendor action | `MerchantFrame` shown, 13086 in the list (`w0509:9051`) | M | D4 | ws-rivern Friendly |
| RV4 | the Horde cannot talk to him | faction 874 hostile 4 (`fac`) | the same | not read (a Horde seat is attacked, not a module mechanic) | E | equal | none |
| RV5 | 13086 needs Exalted to buy | `w0505:9373` | the same | not read | E | equal | none |

### 1.6 Witch Doctor Mau'ari, "MA"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| MA1 | text 3375 before 975 is rewarded | `ws:124-125`, `nt:54`, `bt:49` (5659) | the default / a menu with 3375 | `GetGossipText()` substring "great knowledge" (unverified), option count 0 | M | D5 | ws-mauari Hello |
| MA2 | text 3377 and the option once 975 is rewarded | `ws:119-123` (5661) | the default, no option / 3377 under QUESTREWARDED, the option | text substring "E'ko" (unverified), option count 1, its title | M | D5, D6 | ws-mauari Again |
| MA3 | the select: she casts 16351 on the player, a new cache | `ws:132-136`, `spl` | none / a gossip script with CAST_SPELL | wire `spell 16351 by 10307`, `GetItemCount(12384)` 1 | M | D6 | ws-mauari Again |
| MA4 | the option shows while a cache is held (the cast would fail, max_count 1) | `ws:119`, `w0505:8988` | none / the same as the C++ | option count 1 with the cache in the bags (recorded, module defect 3) | M | D6 | ws-mauari Again |
| MA5 | 969's turn-in offers 975 | `w0507:1921`, `rel` | the same | the quest detail after the reward, accept | M | D7 | ws-mauari Luck |
| MA6 | 975 completes 10 s after the accept | `qss` | the same | `.quest status 975` [COMPLETE] in a+9..a+14 | M | D7 | ws-mauari Cache |
| MA7 | the quest list with the greeting | `ws:116-117` | `PrepareGossipMenu` | the active-quest count in Hello | E | equal | none |

### 1.7 Artorius, "AR"

| # | Mechanic | C++ | Rows (today / after R1) | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| AR1 | the option while 7636 is incomplete | `ws:358`, `ws:360-361` | none / the option under QUESTTAKEN | option count 1 and "Show me your real face, demon." | M | D8 | ws-artorius Hello |
| AR2 | the option for a level 60+ hunter holding 51636 | `ws:359` | none / LEVEL + RACE_CLASS + ITEM | none: no hunter seat (DECISIONS 2) | U | D8 | none |
| AR3 | no option otherwise | `ws:358-359` | none / the conditions | option count 0 before `.quest add 7636` | M | equal | ws-artorius Without |
| AR4 | the select: he stops, loses his gossip flag | `ws:227-234`, `ws:366-371` | none / MODIFY_FLAGS and MOVEMENT idle | a second click opens no window; he stays within 2 yd of the select spot (`.gps` from One, distance read) | M | D8 | ws-artorius Unmask |
| AR5 | the roar at 5 s | `ws:294-303` | none / EMOTE at 5 s | none judged (no wire record of a one-shot emote is proven, lab point 5); a shot | U | D8 | none (shot only) |
| AR6 | the transform at 10 s: 14535, faction 90, home where he stands, idle | `ws:218-225`, `ws:305-312` | none / UPDATE_ENTRY, SET_HOME_POSITION, MOVEMENT idle | `UnitName('target')` "Artorius the Doombringer" in s+9..s+12 (mark t) | M | D8 | ws-artorius Unmask |
| AR7 | the Amiable's reset: home and a teleport to the spawn, back on the path, gossip flag | `ws:188-205` | the spawn's own path (`movement_type` 2) | not read | E | equal | none |
| AR8 | any non-hunter in his fight: The Cleaner where he stood, on his list, and he is gone | `ws:237-245`, `ws:252-279` | none / AGGRO under RACE_CLASS reversed: TEMP_SUMMON and DESPAWN | wire `attack start by 14535`, then 14535 gone and a 14503 created within 2 s, `melee by 14503 on player` (or its attack start, which reaches the client before the summon's create and is not logged) | M | D8 | ws-artorius Cleaner |
| AR9 | the hunter's claim (the select's guid is cleared by the transform's `Reset`) | `ws:210`, `ws:239-241` | none / not expressible (D10) | none: no hunter seat | U | D9, D10 | none |
| AR10 | a second unit on his threat list: The Cleaner | `ws:330` | none / UNIT_COUNT over fighting players (D10) | none: needs the hunter and a second | U | D9, D10 | none |
| AR11 | Demonic Frenzy 23257 at 5-8 s, then 15-20 s | `ws:333-339` | none / a timer rule | none: no hunter fight | U | D9 | none |
| AR12 | Demonic Doom 23298 every 7.5 s within 25 yd | `ws:341-350` | none / a timer rule under DISTANCE | none | U | D9 | none |
| AR13 | Serpent Sting 13555 / 25295: Stinging Trauma 23299 and the emote | `ws:281-288` | `sh:53-54`, `sh:118-119` (on both entries' AI) | none: no hunter | U | D11 | none |
| AR14 | 20 min after the transform, out of combat, he leaves with no Cleaner | `ws:207-208`, `ws:316-325` | none / an out-of-combat timer | none: 20 min | U | D9 | none |
| AR15 | his death: home reset, the head 18955 | `ws:247-250`, `w0511:61023` | the loot only | none: no hunter | U | D9 | none |
| AR16 | the respawn brings the Amiable back | `Creature.cpp:895-906`, `ws:186-205` | the same (the AI's reset) | after `.respawn`: `UnitName` "Artorius the Amiable", option 1 again | M | equal | ws-artorius Clean |
| AR17 | The Cleaner says -1289010, attacks, and leaves when the fight ends | `misc:1287-1353`, `st:52` | the same if `mod-miscellaneous` is loaded (D14) | the say in the Cleaner window (unverified text), 14503 gone within 4 s after `.gm on` | M | D14 | ws-artorius Cleaner, Clean |

### 1.8 Umi's yeti, "UY"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| UY1 | the release: the yeti appears, emotes and says; Legacki jumps and runs | `si:1323-1361` (core) | the same | wire `spell 17166 by player`, a 10980 created; chat "RAAAAAAAR!" and the two emotes in r..r+3 (unverified texts) | M | equal | ws-yeti Release |
| UY2 | the yeti follows Legacki on his run | `si:1351`, the empty `UpdateAI` (`ws:408-410`) | `PetEventAI` keeps the follow while it follows anything (`PetEventAI.cpp:208-220`) | through UY3: only a yeti that kept up is in 17163's radius at point 14 | M | D12 | ws-yeti Chase |
| UY3 | hit by 17163: it stops and is gone 1 s later | `ws:399-406`, `mvs:58` (303) | `sh:59`, `sh:124-125` | wire `spell 17163 by 10978` (mark u), then 10980 gone in u..u+3. Round 1 (w1-20261114-182319, w2-20261114-175727): on both worlds the cast hits Witch Doctor Mau'ari 10307 only (`spell 17163 by 10978 hit on 10307`), never the yeti 4.5 yd away: 17163 is a positive dummy with an area target (A 22 / B 7) and no `spell_script_target` row, so the core fills the area with the caster's friends (`Spell.cpp:2523`), and Legacki's faction 855 is not the player's guardian's. A base-data need equal on both worlds (a `spell_script_target` row 17163 -> 10980), not a card or rows fault | M | D13 | ws-yeti Chase |
| UY4 | the empty AI: no attack, no sight reaction | `ws:384-411` | `PetEventAI`: attacks a hostile in sight, joins its owner's fight | none: Everlook has no hostile; One stays out of combat | U | D12 | none |
| UY5 | 5163's credit for Legacki | `w0507:3393` (spell-cast objective), core | the same | the quest log's Legacki line 1/1, recorded (lesson b: never `.quest complete`; unverified text) | M | equal | ws-yeti Release |
| UY6 | Legacki's lines at the end of his path | `mvs:58` (308), `bt:49` | the same | recorded only | E | equal | none |

### 1.9 Parity differences (D)

| D | What | C++ | Rows today | Class | Rows |
|---|---|---|---|---|---|
| D1 | Lorax's chain (LX2, LX4, LX5) | "Talk to me", five steps, 5126 credited | nothing: 5126 can never be completed | **rows wrong** (R1) | LX2, LX4, LX5 |
| D2 | Lorax's greeting and quest list (LX1, LX6) | default text, quests | the same | equal on both | LX6 |
| D3 | Rivern's vendor gate (RV2) | the option at Friendly or better | menu 0's vendor option at any standing | **rows wrong** (R1) | RV2 |
| D4 | the vendor list (RV3) | `SEND_VENDORLIST` | the default option's vendor action | equal on both | RV3 |
| D5 | Mau'ari's texts (MA1, MA2) | 3375, then 3377 | the default | **rows wrong** (R1) | MA1, MA2 |
| D6 | Mau'ari's option and cast (MA2-MA4) | the option once 975 is rewarded, 16351 | no option | **rows wrong** (R1) | MA2-MA4 |
| D7 | 969 -> 975 and the 10 s credit (MA5, MA6) | base rows | the same | equal on both | MA5, MA6 |
| D8 | Artorius's option, stop, transform and Cleaner (AR1-AR6, AR8) | `ws:356-371`, `ws:218-245`, `ws:252-279` | no option: he walks on | **rows wrong** (R1) | AR1, AR4, AR6, AR8 |
| D9 | the Doombringer's fight (AR9-AR15) | Frenzy, Doom, the claim, the threat check, the 20 min despawn | no Doombringer | **rows wrong** (R1, not carded: no hunter seat) | none |
| D10 | the claim by guid and the threat count as rows | the select's guid (cleared at once, module defect 1) and `getThreatList().size() > 1` (a pet counts) | R1: "the attacker is a hunter" and "two fighting players near him"; a pet is not counted | **accepted** (no row can hold a guid or count a threat list; DECISIONS 3) | none |
| D11 | Serpent Sting on either entry (AR13) | `ws:281-288` (on both entries) | `sh:53-54` on the AI made for 14531, which the Doombringer keeps | equal on both (by reading) | none |
| D12 | the yeti's AI (UY2, UY4) | an empty `ScriptedAI` | `PetEventAI` (`CreatureAISelector.cpp:61-63`): it joins its owner's fights and attacks hostiles in sight; it keeps following Legacki | **open** (lab point 4) | UY3 through UY2 |
| D13 | the yeti's 17163 hit (UY3) | idle, gone 1 s later | `sh`'s 9026016, the same | equal on both; round 1: the hit never lands on either world (no `spell_script_target` 17163 -> 10980, UY3) | UY3 |
| D14 | The Cleaner's script lives in `mod-miscellaneous` | `misc:1287-1353` | the same while that module is loaded; unloaded, a plain faction-14 elite with no immunity, no say, no despawn on evade | **open** (which modules a rows world unloads, 6.3); round 2 on w1 (w1-20261114-224700): the Cleaner came with `auras: none` (no immunity 29230), said nothing, evaded home and stayed, so `npc_the_cleaner` is not loaded there | AR17 |
| D15 | the module unloaded while running (W3) | the made AIs stay | the rows act from the next creation | equal on both (by reading) | none |
| D16 | R1 under the loaded module | the script's hello and select answer first; `npc_artoriusAI` and `npc_umi_yetiAI` are made, so no EventAI row is read | R1's menus and rules are inert | equal on both (by reading, 1.10) | none |

### 1.10 Under the loaded module (what the R1 rows do on a C++ world)

- The gossip menus R1 gives Lorax, Rivern, Mau'ari and Artorius are never sent: each has a script hello that returns true,
  so the core's `PrepareGossipMenu` is not called for them.
- R1's EventAI rules on 14531 are never read: `GetAI_npc_artorius` makes the AI first (`CreatureAISelector.cpp:37-46`).
- R1 writes no quest script, so nothing runs twice on a C++ world. No SCRIPT_LOADED gate is needed.

## 2. Existing cards (read)

- Flat cards in trt's `Claude outputs/karty/test/*.toml`: no card names an entry, guid or quest of this module (10307, 10618,
  10918, 10980, 14531, 14535, 14503, 42201, 42264, 42301, 41765, 5126, 975, 969, 7636, 5163, 17163, 17166), and none names
  Winterspring, Everlook, Starfall, Frostfire, Mazthoril, Darkwhisper, Timbermaw, Frostsaber, Winterfall, Lorax, Rivern,
  Mau'ari, Artorius, Legacki, Doombringer or The Cleaner. The only hits of a loose "Umi" are `b308.toml:52` and `b308v.toml:54`
  (`GetMerchantNumItems`, a vendor-frame card of the frame family): not this module; kept untouched.
- `test-cases/**` on fork/tc/cards-new-way: no card or SHEET names any of the above.

Verdict: nothing to keep, rewrite or delete. The five cards of section 5 are new.

## 3. Gap classes (every E and U line)

| Class | Rows | Why |
|---|---|---|
| E, the core's own path | LX1, RV1, MA7, AR7, UY6 | the quest list, the reset to the spawn path and Legacki's lines are the core's or the base rows', the same on both worlds |
| E, base data | RV4, RV5 | a faction mask and an item's reputation need: not a module mechanic |
| U, no hunter seat | AR2, AR9-AR13, AR15 | 7636 is a hunter quest and the fight is "by yourself"; One and Orko are warriors (DECISIONS 2) |
| U, time | AR14 | 20 min idle after a transform; not worth a scaled constant for a leave without a Cleaner |
| U, no record | AR5 | a one-shot emote has no proven wire record (lab point 5); a shot only |
| U, open parity | UY4 | needs a hostile or an owner's fight near the yeti; Everlook has none (D12) |
| U, console | W3 | `module unload` is a console command |

## 4. Party

- ws-lorax, ws-rivern, ws-artorius and ws-yeti: **One** alone (`group = false`), the level 60 Human Warrior.
- ws-mauari: **Orko** alone, the level 60 Orc Warrior. No card needs a second player.
- `.god on` in every Setup. GM is used only for the hops, the reads, the quest and item premises (`.quest add`,
  `.additem`, `.modify rep`), the respawn and the Cleaner's end. Every dialog read is made with **GM off**: a GM skips the
  gossip conditions in the core's `PrepareGossipMenu`, so with GM on a rows world after R1 would show every option.

### 4.1 Character and faction

The rule: the lead is of the content's faction. For a Horde player the masks of `fac:51` are 4; for an Alliance player, 2.

| Unit / quest | Gate | For Orko (Horde) | For One (Alliance) | Cite |
|---|---|---|---|---|
| Lorax 10918 (35) | none | friendly | friendly | `w0510:8773` |
| Rivern 10618 (874) | hostile 4 | hostile: no gossip, he attacks | friendly: gossip, the rep gate | `w0510:8642`, `fac` |
| Mau'ari 10307 (855) | none | neutral: gossip | neutral: gossip | `w0510:8479` |
| Artorius 14531 (1194) / 14535 (90) | none / hostile 1 | neutral, then hostile | neutral, then hostile | `w0510:10234`, `:10238` |
| Legacki, Umi (Everlook) | none | friendly | friendly | `cre` |
| 6606 -> 969 -> 975 | 6606 RequiredRaces 434 | the chain's start | 969 / 975 open by mask, but the chain is the Horde's | `w0507:3813`, `:1921`, `:1927` |
| 4970 / 5201 / 5981 | Alliance (589) | refused | Rivern's quests | `w0507:3297`, `:3400`, `:3647` |
| 5126, 7636, 5163 | none (7636: hunter; 5126: Blacksmithing 285, both seats need it by GM) | open | open | `w0507:3368`, `:4028`, `:3393` |

Per card:
- **ws-lorax. Lead faction: One** (neutral content, One by default). Lorax is faction 35 and 5126 has no race mask.
- **ws-rivern. Lead faction: One** (Alliance). The Wintersaber Trainers are hostile to the Horde and their quests are
  Alliance only.
- **ws-mauari. Lead faction: Orko** (Horde), alone. The witch doctor's chain starts with the Horde quest 6606; 969 and 975 are
  its next steps.
- **ws-artorius. Lead faction: One** (neutral content, One by default). Artorius is of no side and 7636 has no race mask; the
  card plays the non-hunter's path (the Cleaner), which any seat plays alike.
- **ws-yeti. Lead faction: One** (neutral Everlook content, One by default). Umi and Legacki are Everlook's goblins and 5163
  has no race mask.

Pali would do the same as One; One and Orko are the default leads.

## 5. Card plan (5 cards)

By quest chain: Lorax's Tale; the Wintersaber vendor; Mau'ari's 969 -> 975 and the remake; Stave of the Ancients' demon; Are We
There, Yeti?.

| Card | Folder | Lead | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|---|
| ws-lorax | `Lorax` | One | i1 / i2 / w2 | i3 / w1 | Setup; Before; Tale; Done; Turn-in; Clean | W2, LX2-LX7 | about 1.5 min |
| ws-rivern | `Rivern-Frostwind` | One | i1 / i2 / w2 | i3 / w1 | Setup; Below; Friendly; Clean | W2, RV2, RV3 | about 1 min |
| ws-mauari | `Witch-Doctor-Mauari` | Orko | i1 / i2 / w2 | i3 / w1 | Setup; Hello; Luck; Cache; Again; Clean | W2, MA1-MA6 | about 1.5 min |
| ws-artorius | `Artorius` | One | i1 / i2 / w2 | i3 / w1 | Setup; Without; Hello; Unmask; Cleaner; Clean | W2, AR1, AR3, AR4, AR6, AR8, AR16, AR17 | about 1.5 min |
| ws-yeti | `Umis-Yeti` | One | i1 / i2 / w2 | i3 / w1 | Setup; Release; Chase; Clean | W2, UY1-UY3, UY5 | about 1.5 min |

There is one card per quest chain for both modes, and no `-cpp` twin. A card tells the modes apart by W2's class, read in its
Setup.

`expect_fail` per world. Each one names its defect and is lifted when the fix is applied and its run is green. A module defect
that the SHEET only notes is recorded, not expect-failed:

| Card | i1 / i2 / w2 (C++) | i3 / w1 (rows) |
|---|---|---|
| ws-lorax | none | `["Tale", "Done"]` (R1: D1). Turn-in is cannot_judge on rows by its premise (5126 [COMPLETE]), not expect-failed |
| ws-rivern | none | `["Below"]` (R1: D3) |
| ws-mauari | none | `["Hello", "Again"]` (R1: D5, D6) |
| ws-artorius | none (module defects 1, 2, 4 are not on this path) | `["Hello"]` (R1: D8). Unmask and Cleaner are cannot_judge on rows by their premise (the option), not expect-failed |
| ws-yeti | none | none (D12 open: a red Chase on rows is a finding, not a known fail) |

Expected:
- **C++ today:** green on every judged step.
- **Rows today:** red where listed; the rest green.
- **After R1:** green on both.

No `expect_fail` sits on a step that is cannot_judge by its premise. The premises (W2's class, the quest status before a read,
GM off, the standing with 589) are separate checks.

**Split across worlds:** yes. Each card is one file, run on a C++ world and on a rows world; map 1 is per world, so the runs
share nothing. **Within one world:**
- ws-artorius must run alone: on a C++ world it despawns Artorius until its Clean respawns him, and every other card reads W2
  on him;
- ws-lorax, ws-rivern, ws-mauari and ws-yeti read Artorius under GM and change nothing on him, so they may run together;
- ws-mauari (Orko) and ws-yeti (One) both stand in Everlook, 30 yd apart: they may run together (different seats, no shared
  state).

**Cut into sub-cards:** none. Each chain is one card: ws-lorax's Done and Turn-in need Tale's credit, ws-mauari's Again needs
Cache's reward, ws-artorius's Cleaner needs Unmask's transform, ws-yeti's Chase needs Release's yeti.

### 5.1 Card spec

Build them with a generator `test-cases/Winterspring/ws_cards.py`, in the style of `test-cases/Thunder-Bluff/tb_cards.py` (the
`.npc aiinfo` read waited for, the marks and the `within` windows, the gossip reads, the halved active-quest count, the
`gps_probe` of `test-cases/Blackrock-Spire/bs_cards.py`).

Each card's `[card]`:
- `dungeon = "Winterspring"`, `family = "ws"`, `suites = ["Winterspring"]`, `covers = ["modules/mod-zone-winterspring/"]`;
- `depends` = `core:modules/mod-zone-winterspring/`, the rows update `rows:<stamp of ws-rows>` (once R1 has its dated update),
  and `trt:crates/trt/`; ws-artorius also `core:modules/mod-miscellaneous/` (The Cleaner);
- the setup lists: ws-lorax `[setup] quests_absent = [5126]`, ws-mauari `quests_absent = [969, 975]`, ws-artorius
  `quests_absent = [7636]`, ws-yeti `quests_absent = [5163]`;
- a header comment that names:
  - the C++ run (i1 / i2 / w2) and the rows run (i3 / w1);
  - the world proof (W2);
  - the `expect_fail`s with their defects;
  - the lead faction line;
- `trash`: `n/a` for all five (nothing hostile to the seat at the subject, `trash_why`; open check 2 confirms the ground).

Quotes cite the row ids. English text. No task ids in code comments.

Rules every card keeps:
- **Setup = the shortest legal way to the subject:**
  - `.gm on`, `.god on`, `.go creature 42301` (Artorius, live spot), wait 8 s;
  - `TargetByName('Artorius')` (a frame late, then read again), then `.npc aiinfo` with the class as the W2 premise;
  - for the four other cards, a second `.go creature <guid>` to the subject (`setup_reason`: W2 is read on Artorius, 1.2),
    wait 8 s;
  - `.gps` and the same-level premise (|dz| < 3, within 15 yd of the subject);
  - the quest, item and standing premises, read back (`.quest status`, `GetItemCount`), then `ClearTarget()` and `.gm off`;
  - `forbid_err` from Setup, with `new_only` from the first step after it.
- **A hop that lands near a hostile pulls it.** A level 60 pulls from about 23 yd, and a spawn near a walk leg's end within
  5 yd. Every card lands on the subject's own guid; open check 2 lists what stands within 40 yd of each (Lorax's ledge,
  Frostsaber Rock and Artorius's loop are open country). If a hostile stands within 25 yd, the generator moves the hop to
  open ground on the far side and says so.
- **GM off before every dialog read, and every wire `seen` window starts at least 2 s after `.gm off`.** A GM in GM mode is
  sent what a player is not (`GameObject.cpp:1278-1284`), and the client drops it only at the next visibility pass (about
  2 s). No game object is a subject here; the rule holds for the creature windows all the same. A GM also skips the rows'
  gossip conditions (4).
- **A quest's server state is read by `.quest status <id>` ("Quest ID: N - [COMPLETE] - Rewarded: No (...)",
  `Commands.cpp:4276`).** `.quest complete` is never used: 5163 has a spell-cast objective whose counter `.quest complete`
  would leave at 0, and 5126 / 975 are credited by the subject itself.
- **The client is benilla.** These are assumptions, each marked unverified until a first run records it (lab point 2):
  - the gossip text substrings ("Bite your tongue", "I brood", "<Lorax laughs.>", "demon forge", "rune covered breastplate",
    "great knowledge", "E'ko");
  - the option titles ("Talk to me", "What do you do here?", "I can help you", "What deal?", "Then what happened?", "He is not
    safe, i'll make sure of that.", "I want to browse your goods.", "I'd like you to make me a new Cache of Mau'ari please.",
    "Show me your real face, demon.");
  - the speaker strings and the says / emotes: "RAAAAAAAR!", "%s marches around...", "%s jumps in fright!", The Cleaner's
    "You dare interfere with this being's testing?", the quest log's objective line for 5163.

  The judged reads are the dialog kind, the option and quest counts, `.quest status`, `GetItemCount`, `UnitName('target')`,
  `MerchantFrame` and `GetMerchantNumItems()`, and the wire `spell <id> by <entry>`, create and destroy records. benilla has no
  `GetNumGossipActiveQuests`: count the active quests as `GetGossipActiveQuests()` values divided by 2.
- **A chat `forbid` needs a chat line inside its window.** Each such window (ws-artorius's "no Cleaner say before the
  transform", ws-yeti's "no yeti say before the use") carries a `.gps` reply as its own premise, with `TargetUnit('player')`
  first (`gps_probe`), so an empty chat log cannot pass as green. Windows close on the end mark, not on a read printed after
  it.
- **No `wait_for` on a line that one mode never produces.** The Cleaner, the transform and Mau'ari's cast do not happen on a
  rows world today; they are read in windows hung on the seat's own act. The `wait_for`s are on the `.npc aiinfo`,
  `.quest status` and `.gps` replies, and on Legacki's `spell 17163 by 10978` (his waypoint script, base rows, on both modes),
  with a 60 s timeout.
- **Timing.** R1's rows are gossip scripts and EventAI rules on the 500 ms tick, not a spell list, so the windows are the C++
  time -1..+2 s. (A spell list ticks every 1.25-1.35 s; none is used here.)
- **Played where a player can:**
  - the dialogs by `{ click = <guid> }`, then `SelectGossipOption(1)`, `SelectGossipAvailableQuest(1)`, `AcceptQuest()`,
    `SelectGossipActiveQuest(1)`, `CompleteQuest()`, `GetQuestReward(1)` and `CloseGossip()`;
  - the vendor by its option and `MerchantFrame`;
  - the yeti by using the bag item with Legacki targeted (lab point 4);
  - the Doombringer's pull by sight (he is hostile to One at 3 yd), with `{ melee = true }` and `AttackTarget()` as the
    fallback if no `attack start` comes in t..t+2.
- **Every window hangs on a mark set by the act and ends inside its step** (`g`, `a`, `e`, `c`, `s`, `t`, `x`, `r`, `u`). Lua
  clocks are cleared per step, and each step has its own premise.
- **Escort, follower:** none of the module's. The yeti follows Legacki by the core's spell script; Legacki's path is kept
  clear (One stands at his spawn, off the path's legs 11-14, lesson h).
- Do not run between 02:00 and 03:00 (event 152's console errors redden `forbid_err`).

Per card:

- **ws-lorax** (Lorax 42264). Lead faction: One (neutral; Lorax is faction 35, 5126 has no race mask).
  - **Setup.** The common Setup; `.go creature 42264`; `.quest status 5126` [NONE] (the `quests_absent` premise); `.learn 2018`
    and `.setskill 164 285 300` (5126 asks for Blacksmithing 285; premise: the set line). Round 2 (w2-20261114-221751,
    w1-20261114-223853) found the quest not offered to One without it: `if dlg=gossip opts=0 act=0 avail=0`.
  - **Before.** `.gm off` (mark g); at g+2 `{ click = 42264 }`. Read: LX3 option count 0; LX6 `GetGossipText()` recorded
    (expected the default greeting on both); one available quest "Lorax's Tale". `SelectGossipAvailableQuest(1)`,
    `AcceptQuest()` (mark a); premise `.quest status 5126` [INCOMPLETE].
  - **Tale.** `{ click = 42264 }`. Read LX2: option count 1, title "Talk to me". Then five times `SelectGossipOption(1)`, each
    followed by a read of the text substring and the next title (LX4: 3759 "Bite your tongue" / "What do you do here?", 3760
    "I brood" / "I can help you", 3761 "<Lorax laughs.>" / "What deal?", 3762 "demon forge" / "Then what happened?", 3763
    "rune covered breastplate" / "He is not safe, i'll make sure of that."); the sixth select (mark e) closes the window
    (`GossipFrame` hidden in e..e+2).
  - **Done.** LX5: `.quest status 5126` [COMPLETE] in e..e+3 (`wait_for` on the reply).
  - **Turn-in.** `{ click = 42264 }`, `SelectGossipActiveQuest(1)`, `CompleteQuest()`, `GetQuestReward(1)`. LX7: `.quest status
    5126` Rewarded: Yes. Premise: Done's [COMPLETE].
  - **Clean.** `.gm on`, `.quest remove 5126`; `.quest status 5126` [NONE]; `.unlearn 2018`, `.setskill 164 1 1` answers the
    error line (no Blacksmithing left).
- **ws-rivern** (Rivern 42201). Lead faction: One (Alliance; faction 874 is hostile to the Horde, his quests are Alliance
  only).
  - **Setup.** The common Setup; `.go creature 42201`; record One's standing with the Wintersaber Trainers (lab point 1), then
    `.modify rep 589 0` (Neutral, premise).
  - **Below.** `.gm off` (mark g); at g+2 `{ click = 42201 }`. RV2: option count 0 (C++); the rows today show 1 (D3). Close.
  - **Friendly.** `.gm on`, `.modify rep 589 3000` (Friendly), `.gm off` (mark g2); at g2+2 `{ click = 42201 }`. RV2: option
    count 1, title "I want to browse your goods."; `SelectGossipOption(1)` (mark s). RV3: `MerchantFrame` shown in s..s+2,
    `GetMerchantNumItems()` at least 1, "Winterspring Frostsaber" among the names. Close.
  - **Clean.** `.gm on`, the standing back to the value recorded in Setup (0 if none was read).
- **ws-mauari** (Mau'ari 41765). Lead faction: Orko (Horde; the chain starts with the Horde quest 6606).
  - **Setup.** The common Setup (Orko); `.go creature 41765`; `.quest status 969` and `975` [NONE]; `GetItemCount(12384)` 0;
    `.additem 12334 10` (the ten Frostmaul Shards, FALLBACK: their gathering is not the module's); `.quest add 969`, read back
    [COMPLETE] (the items).
  - **Hello.** `.gm off` (mark g); at g+2 `{ click = 41765 }`. MA1: text substring "great knowledge", option count 0. One
    active quest (969).
  - **Luck.** `SelectGossipActiveQuest(1)`, `CompleteQuest()`, `GetQuestReward(1)`; `.quest status 969` Rewarded: Yes. MA5:
    the quest detail of 975 is shown next (or, if benilla does not chain it, `{ click }` and
    `SelectGossipAvailableQuest(1)`); `AcceptQuest()` (mark a).
  - **Cache.** MA6: `.quest status 975` [COMPLETE] in a+9..a+14 (polled, `wait_for` on the reply). `{ click = 41765 }`,
    `SelectGossipActiveQuest(1)`, `CompleteQuest()`, `GetQuestReward(1)`; `GetItemCount(12384)` 1, `.quest status 975`
    Rewarded: Yes.
  - **Again.** `{ click = 41765 }`. MA2: text substring "E'ko", option count 1, its title. MA4: the option shows with the
    cache in the bags (recorded; module defect 3). Close; `.gm on`, `.additem 12384 -1`, `GetItemCount(12384)` 0, `.gm off`
    (mark g2); at g2+2 `{ click = 41765 }`, `SelectGossipOption(1)` (mark c). MA3: wire `spell 16351 by 10307` in c..c+3,
    `GetItemCount(12384)` 1 at c+3.
  - **Clean.** `.gm on`; `.additem 12384 -1`; `.quest remove 975`, `.quest remove 969`; both [NONE].
- **ws-artorius** (Artorius 42301). Lead faction: One (neutral; Artorius is of no side, 7636 has no race mask; the card plays
  the non-hunter's path).
  - **Setup.** The common Setup (the hop is the subject's); `.quest status 7636` [NONE]; the W2 class read; `UnitName` "Artorius
    the Amiable" (premise).
  - **Without.** `.gm off` (mark g); `.go creature 42301`, and 0.8 s later `{ click = 42301 }` (he walks about 2.7 yd/s, a click
    needs 5.56 yd; a click stops him while the window is open, lab point 3).
    AR3: option count 0. Close.
  - **Hello.** `.gm on`, `.quest add 7636`, `.quest status 7636` [INCOMPLETE], `.gm off` (mark g2); `.go creature 42301`, and 0.8 s later `{ click = 42301 }`.
    AR1: option count 1, title "Show me your real face, demon.".
  - **Unmask.** `SelectGossipOption(1)` (mark s). AR4: at s+3 a second `{ click }` opens no window, and the distance read
    (`.gps` and his position by `trthp()`) moves less than 2 yd from s to s+8. A chat `forbid` of the Cleaner's say in
    s..s+9, with the `gps_probe` premise. AR6: `UnitName('target')` "Artorius the Doombringer" in s+9..s+12 (mark t).
  - **Cleaner.** AR8: wire `attack start by 14535 on player` in t..t+3 (else `AttackTarget()` at t+3 as the fallback,
    `pull=fallback` recorded), then 14535 destroyed and a 14503 created within 2 s of that (mark x), and `attack start by
    14503 on player` in x..x+3. AR17: The Cleaner's say in x..x+3 (unverified text).
  - **Clean.** `.gm on` (mark e). AR17: 14503 destroyed in e..e+4 (its evade despawn). A Cleaner still standing is killed
    (`.die` on him, a cleanup: unscripted he stays 20 min). `.go creature 42301` lands on his spawn, where the despawned
    Doombringer lies dead; he is picked by name and `.respawn` (it needs the dead creature selected), wait 3 s;
    AR16: `TargetByName('Artorius')`, `UnitName('target')` "Artorius the Amiable"; `.quest remove 7636`, [NONE]; `.additem
    18708 -1` (7636's source item).
- **ws-yeti** (Legacki 42308). Lead faction: One (neutral Everlook content; 5163 has no race mask).
  - **Setup.** The common Setup; `.go creature 42308`; the hop spot is Legacki's spawn (point 1 and 16 of his path), off the
    legs 11-14; `.quest status 5163` [NONE]; `.quest add 5163` (FALLBACK: 5163's giver Umi needs 977 first; the quest gives
    its source item), `GetItemCount(12928)` 1; Legacki within 10 yd, idle.
  - **Release.** `.gm off` (mark g); at g+2 `TargetByName('Legacki')` (read again a frame later), then use 12928 from the bag
    (mark r). UY1: wire `spell 17166 by player` and a 10980 created in r..r+2; the yeti's say and emote and Legacki's emote in
    r..r+3. A chat `forbid` of "RAAAAAAAR!" in g..r with the `gps_probe` premise. UY5: the quest log's Legacki objective 1/1
    by r+3 (recorded, unverified text).
  - **Chase.** `wait_for` wire `spell 17163 by 10978` (mark u, timeout 60 s; expected near r+25: about 183 yd at run speed).
    UY3 and UY2: the 10980 destroyed in u..u+3. A 10980 still present at u+5 is red: it did not keep up with Legacki (D12)
    or was not hit.
  - **Clean.** `.gm on`; `.quest remove 5163`, [NONE]; `.additem 12928 -1`; Legacki back at his spawn (his script 308 ends
    the path there).

## 6. Open checks (the lab, read-only)

Eight points: seven SELECT groups and one log read. Run each on the world DB of i2 (C++) and i3 (rows), and on w1 / w2 if
they are to run these cards. Answer per world in the port notes, then add a section 9.x
here. Points 1, 2 and 3 decide whether a world can run the cards at all.

1. The units as each world has them (W2, 1.1):
   ```sql
   SELECT `entry`, `name`, `level_min`, `health_max`, `faction`, `npc_flags`, `unit_flags`, `gossip_menu_id`, `ai_name`, `script_name` FROM `creature_template` WHERE `entry` IN (10307, 10618, 10918, 10980, 14531, 14535, 14503, 10978);
   ```
   Expected: as `w0510` (1.1), with `ai_name` **'EventAI'** on 10980 and 14531 and '' on 14535 (the `sh` update). An `ai_name`
   '' on 14531 means `sh` is not applied on that world (record it; W2's rows class is then the core's default AI).
2. The spawns and what stands around each subject (1.2, the hop rule):
   ```sql
   SELECT `guid`, `id`, `position_x`, `position_y`, `position_z`, `spawntimesecsmin`, `movement_type` FROM `creature` WHERE `guid` IN (41765, 41764, 42308, 42201, 42264, 42301);
   SELECT `s`.`guid` AS `subject`, `c`.`guid`, `c`.`id`, `t`.`name`, `t`.`faction`, ROUND(SQRT(POW(`c`.`position_x` - `s`.`position_x`, 2) + POW(`c`.`position_y` - `s`.`position_y`, 2)), 1) AS `yd` FROM `creature` `s` JOIN `creature` `c` ON `c`.`map` = 1 AND POW(`c`.`position_x` - `s`.`position_x`, 2) + POW(`c`.`position_y` - `s`.`position_y`, 2) < 1600 JOIN `creature_template` `t` ON `t`.`entry` = `c`.`id` WHERE `s`.`guid` IN (41765, 42308, 42201, 42264, 42301) AND `c`.`guid` <> `s`.`guid` ORDER BY `subject`, `yd`;
   SELECT COUNT(*), MIN(`position_x`), MAX(`position_x`), MIN(`position_y`), MAX(`position_y`) FROM `creature_movement` WHERE `id` = 42301;
   ```
   Expected: the spots of `cre`; within 40 yd of each subject only friendly or neutral units (Everlook's goblins and
   bruisers); 156 path points for 42301. Any hostile within 25 yd moves that card's hop (5.1).
3. The rows each world has for the module's units (D11, D12, R1's base), and the free block:
   ```sql
   SELECT `id`, `creature_id`, `event_type`, `event_param1`, `action1_script` FROM `creature_ai_events` WHERE `creature_id` IN (10980, 14531, 14535);
   SELECT `id`, `delay`, `command`, `datalong`, `dataint`, `data_flags` FROM `creature_ai_scripts` WHERE `id` IN (9026010, 9026016);
   SELECT 'gossip_menu', COUNT(*) FROM `gossip_menu` WHERE `entry` BETWEEN 6180001 AND 6180099 UNION ALL SELECT 'gossip_menu_option', COUNT(*) FROM `gossip_menu_option` WHERE `menu_id` BETWEEN 6180001 AND 6180099 UNION ALL SELECT 'conditions', COUNT(*) FROM `conditions` WHERE `condition_entry` BETWEEN 6180001 AND 6180099 UNION ALL SELECT 'gossip_scripts', COUNT(*) FROM `gossip_scripts` WHERE `id` BETWEEN 6180001 AND 6180099 UNION ALL SELECT 'creature_ai_events', COUNT(*) FROM `creature_ai_events` WHERE `id` BETWEEN 6180001 AND 6180099 UNION ALL SELECT 'creature_ai_scripts', COUNT(*) FROM `creature_ai_scripts` WHERE `id` BETWEEN 6180001 AND 6180099;
   ```
   Expected: 9026010, 9026011 on 14531 and 9026016 on 10980; the two scripts as `sh:118-125`; 0 in every block count. Also
   record which modules each rows world unloads (`mod-miscellaneous` too? D14), from its `mangosd.conf` / module confs.
4. The gossip data (LX4, LX6, MA1, MA2, RV2):
   ```sql
   SELECT `ID`, `BroadcastTextID0` FROM `npc_text` WHERE `ID` IN (3375, 3377, 3759, 3760, 3761, 3762, 3763);
   SELECT `entry`, `text_id`, `condition_id` FROM `gossip_menu` WHERE `text_id` IN (3375, 3377, 3759, 3760, 3761, 3762, 3763) OR `entry` IN (2703, 3761);
   SELECT `npc_guid`, `textid` FROM `npc_gossip` WHERE `npc_guid` IN (41765, 42201, 42264, 42301);
   SELECT `menu_id`, `id`, `option_text`, `option_id`, `npc_option_npcflag`, `condition_id` FROM `gossip_menu_option` WHERE `menu_id` = 0;
   ```
   Expected: `nt:54`; menus 2703 and 3761 only (neither used by these units); no `npc_gossip` row; menu 0's vendor option with
   npcflag 4 and condition 0 (D3).
5. The quests (LX, MA, AR, UY) and their scripts:
   ```sql
   SELECT `entry`, `PrevQuestId`, `NextQuestInChain`, `RequiredRaces`, `RequiredClasses`, `SpecialFlags`, `SrcItemId`, `StartScript`, `CompleteScript`, `ReqSpellCast1`, `ReqCreatureOrGOId1`, `RewItemId1` FROM `quest_template` WHERE `entry` IN (5126, 969, 975, 6606, 7636, 5163);
   SELECT 'start', `id`, `delay`, `command`, `datalong` FROM `quest_start_scripts` WHERE `id` IN (5126, 975, 7636, 5163, 969) UNION ALL SELECT 'end', `id`, `delay`, `command`, `datalong` FROM `quest_end_scripts` WHERE `id` IN (5126, 975, 7636, 5163, 969);
   SELECT `id`, `quest` FROM `creature_questrelation` WHERE `id` IN (10307, 10618, 10918) UNION ALL SELECT `id`, `quest` FROM `creature_involvedrelation` WHERE `id` IN (10307, 10618, 10918);
   ```
   Expected: `w0507`; one start row (975, delay 10, command 7, 975); no end row; `rel`.
6. The spells and items (MA3, MA4, UY3):
   ```sql
   SELECT `entry`, `effect1`, `effectItemType1`, `effectRadiusIndex1`, `effectImplicitTargetA1`, `rangeIndex`, `script_name` FROM `spell_template` WHERE `entry` IN (16351, 17163, 17166, 23257, 23298, 23299);
   SELECT `entry`, `targetEntry` FROM `spell_script_target` WHERE `entry` = 17166;
   SELECT `entry`, `max_count`, `stackable`, `spellid_1`, `spellcharges_1` FROM `item_template` WHERE `entry` IN (12384, 12928, 13086, 18708);
   ```
   Expected: 16351 creates 12384; 17163 radius index 9 (20 yd); 17166 `spell_release_umis_yeti`; 12384 max_count 1.
7. Legacki's path and its scripts (UY2, UY3, UY6):
   ```sql
   SELECT `point`, `position_x`, `position_y`, `position_z`, `waittime`, `script_id` FROM `creature_movement_template` WHERE `entry` = 10978 ORDER BY `point`;
   SELECT `id`, `delay`, `command`, `datalong`, `dataint`, `data_flags` FROM `creature_movement_scripts` WHERE `id` IN (303, 308, 1097802);
   SELECT `speed_run`, `speed_walk` FROM `creature_template` WHERE `entry` = 10978;
   ```
   Expected: `mvt:46` (16 points, 303 at 14, 308 at 16); `mvs:58`. The run speed gives Chase's expected time.
8. The log read: on each world's last start, the line `ldr:21` (C++) or `ldr:17` / no line (rows) (W1).

## 7. Notes for the first runs, lab questions

1. The seats: One (Alliance) and Orko (Horde). Record their levels and their 5126 / 969 / 975 / 7636 / 5163 status. How does a
   card read One's standing with the Wintersaber Trainers (benilla's `GetFactionInfo`, or `.pinfo`)? Does `.modify rep 589
   <value>` set it, and what is One's standing before (base Neutral for the Alliance, to be recorded)?
2. benilla's gossip API: do `GetGossipText()`, `GetNumGossipOptions()`, `GetGossipOptions()`, `GetGossipActiveQuests()` and
   the quest frame calls return the server's strings? Does 969's reward chain straight into 975's detail? Record the texts of
   3375, 3377 and 3759-3763 and every option title. Until then every text clause is unverified.
3. Artorius walks: does `{ click = 42301 }` reach him from where `.go creature` lands, and does his walk pause while the window
   is open? After the select, does he stand (AR4) and does the Doombringer pull One by sight at 3 yd (AR8), or is the
   `AttackTarget()` fallback needed? Take a shot at s+6 (the roar, AR5).
4. The yeti: which benilla call uses a bag item on the selected unit (`UseContainerItem` with Legacki targeted)? How long does
   Legacki take from the use to point 14 (u - r)? On a rows world, does the yeti keep following Legacki (D12)? Record where it
   stands at u.
5. The wire: is a one-shot emote (`SMSG_EMOTE`, the roar) recorded? If yes, AR5 becomes M on ws-artorius's Unmask (s+4..s+7).
6. `.respawn` near 42301: does it bring the despawned Artorius back at once, as the Amiable, on his path? Round 2
   (w1-20261114-224700): with nothing selected it did not; he lay dead at his spawn (`.npc info`: Entry 14535, health 0,
   respawn in 14m34s). The card now selects him first.
7. The rows tick: if a rows world after R1 reads the transform outside s+9..s+12 by more than 1 s, widen the window and say so.

## 8. Coverage check (Opus, 2026-11-14)

This is an independent inventory of the module (5 names, 453 + 22 lines of C++, the README and the conf) against the world
rows on fork/1181dev ad8d142a7. The only rows for the module's units are `sh`'s Serpent Sting rule for 14531 and its 17163
rule for 10980.

### 8.1 Every row to its card

Read by the cards: W2; LX2-LX7; RV2, RV3; MA1-MA6; AR1, AR3, AR4, AR6, AR8, AR16, AR17; UY1-UY3, UY5.

No card:
- M: W1 (a log read, 6.8);
- E: LX1, RV1, RV4, RV5, MA7, AR7, UY6;
- U: W3, AR2, AR5, AR9-AR15, UY4.

### 8.2 Module defects and rows defects

Module defects, each fixed on a branch off fork/1181dev. What the cards cannot see is said per item.

1. **Low.** `ws:210` after `ws:227-234`: `BeginEvent` keeps the guid of the player who unmasked him, but `Transform` calls
   `Reset()`, whose Doombringer branch clears it. So the claim is never the unmasker's: the first hunter to fight him claims
   him, and the quest check meant for it is commented out (`ws:239`). Fix: keep the guid across the transform (save it before
   `Reset()`, or clear it only in the Amiable branch) and claim only that guid. Not read (AR9, no hunter seat).
2. **Low.** `ws:170-175`, `ws:186-215`, `ws:327-352`: the constructor's `Reset()` runs for 14531, so the Doom and Frenzy timers
   are never set until a transform. The combat part of `UpdateAI` is not gated by entry: if a hunter attacks the Amiable
   (faction 1194 is neutral, so he can), the update reads two uninitialised timers and the Amiable casts the Doombringer's
   spells. Fix: set both timers in the constructor, and run the combat part only for 14535. Not read.
3. **Low.** `ws:119-121`: Mau'ari's remake option shows while the player still holds a cache. The cast then fails (12384 has
   max_count 1, `w0505:8988`), so no duplicate comes, but the player sees an option that does nothing but an error. Fix: also
   ask `!pPlayer->HasItemCount(12384, 1, true)`. Read and recorded by ws-mauari's Again (MA4).
4. **Low.** `ws:366-371`: the select checks neither the action nor the hello's condition nor the entry, and `ws:330` goes on
   with Frenzy, Doom and melee in the same update after `DemonDespawn()` has despawned him. Fix: check `uiAction ==
   GOSSIP_ACTION_INFO_DEF` and the entry 14531; `return` after each `DemonDespawn()`. Not read.
5. **Doc.** `ws:258`, `misc:1287-1353`: the punishment (The Cleaner's immunity, say and evade despawn) lives in
   `mod-miscellaneous`. With that module off, The Cleaner is a plain elite that stays 20 min. Fix: name the dependency in the
   README (or move `npc_the_cleaner` here). Partly read (AR17; D14).
6. **Trivial.** `ws:143`: SPELL_FOOLS_PLIGHT 23504 is never used; `ws:53`: `uiSender` is never read; `ws:74`: "i'll" (the
   retail text is kept by the rows too); `ws:20`: "Loraxs'". Fix: drop the enum value; no text change while the rows copy the
   C++. Not read.
7. **Trivial.** `ws:191-192`: every reset of the Amiable (an evade, a respawn) teleports him to his spawn, wherever on his
   156-point loop it happens. Kept as the measured behaviour; harmless. Not read (AR7).
8. **Doc.** `ws:17-28`: "SD%Complete: 90", and ContentData names three of the five scripts (no `npc_artorius`,
   `npc_umi_yeti`). Fix: name all five. Not read.
9. **Doc.** `readme:15`: "the core gives the creatures their `ai_name`". Only 14531 and 10980 have one (`sh:33-35`), a
   one-rule `EventAI` each; the others are ''. With the module off, Lorax's quest cannot be completed, Rivern's vendor is open
   to all, Mau'ari has no remake, and Artorius never transforms until R1 exists. The README should say so and name R1's update
   once it lands. Not read.

No `ResetEscort` (the core defect at `ScriptedEscortAI.cpp:343`) is used by this module.

Rows defects:

- **R1** (high): D1, D3, D5, D6, D8, D9. On a rows world 5126 can never be completed, Rivern sells to every standing,
  Mau'ari has no texts and no remake, and Artorius never transforms (no Doombringer, no head for 7636). Fix: a rows wip package
  (`wip_updates/` per table) with ids from the free block **6180001-6180099** (Winterspring's: zone 618 x 10000). The block
  was checked three ways:
  - `git grep -E '\b618[0-9]{4}\b'` over `sql/`, `modules/` and `src/` on fork/1181dev ad8d142a7: the only hit is 6186028 (a
    warden scan, `src/game/Anticheat/sql/world.sql:87`), outside the block; no `\b61800[0-9]{2}\b` hit at all;
  - every id is at most 6180099, below 16777215 (mediumint: `gossip_menu.entry`, `gossip_menu_option.menu_id`,
    `conditions.condition_entry`, `gossip_scripts.id`, `creature_ai_events.id`, `creature_ai_scripts.id`);
  - no overlap with the blocks of the other zone SHEETs on fork/tc/cards-new-way: Undercity 1018101-1018199, Durotar
    1400001-1400099, Hillsbrad 1728001-1728099 and 1767001-1767099, Western Plaguelands 2800001-2800099, Thunder Bluff
    3057001-3057099, Ashenvale 3310001-3310099, Teldrassil 3568001-3568099, Loch Modan 3800001-3800099, Balor
    4169800-4169899, Stonetalon 4276001-4276099, Searing Gorge 5100001-5100099, Ironforge 5200001-5200099, Swamp of Sorrows
    5391001-5391099, Westfall 5400001-5400099, Silverpine 6497001-6497099 (no 618xxxx range in any SHEET). The generator
    asserts the range.

  **No quest script is needed.** 5126's credit comes from a gossip script (QUEST_EXPLORED), and 975's start script (`qss`)
  already exists and is the same on both worlds. Checked by the core rule (a `quest_start_scripts` / `quest_end_scripts` id
  must be the quest's own entry): 5126, 7636, 969 and 5163 have no row in either table in the base or any update, and 975 has
  its one start row; R1 adds none and uses no block id in those tables.

  The rows:
  - **Lorax.** `creature_template` 10918: `gossip_menu_id` 6180001 (`script_name` kept).
    - `gossip_menu` 6180001: no text row, so the core sends the default text as the C++ does (`Player.cpp:14406-14415`); a wip
      check that the loader takes a menu with options only, else a row with the default text (as Undercity's 1018130).
    - `gossip_menu` 6180002 -> npc text 3759, 6180003 -> 3760, 6180004 -> 3761, 6180005 -> 3762, 6180006 -> 3763 (`nt:54`,
      the texts the C++ sends).
    - `gossip_menu_option`, each `option_icon` 0, `option_id` 1 (GOSSIP), `npc_option_npcflag` 1:
      - (6180001, 0) "Talk to me", `action_menu_id` 6180002, `condition_id` 6180010 (`ws:45-46`);
      - (6180002, 0) "What do you do here?" -> 6180003; (6180003, 0) "I can help you" -> 6180004; (6180004, 0) "What deal?" ->
        6180005; (6180005, 0) "Then what happened?" -> 6180006 (`ws:57-72`);
      - (6180006, 0) "He is not safe, i'll make sure of that.", `action_menu_id` -1 (close), `action_script_id` 6180030
        (`ws:73-80`).
    - `gossip_scripts` 6180030: delay 0, QUEST_EXPLORED 7, `datalong` 5126, `datalong2` the distance (100), source Lorax, target
      the player (`ws:79`).
  - **Rivern.** `creature_template` 10618: `gossip_menu_id` 6180007; `gossip_menu` 6180007 with no text row (as above).
    `gossip_menu_option` (6180007, 0): `option_icon` 1 (vendor), "I want to browse your goods." (broadcast 3370 if the table
    takes one), `option_id` 3 (VENDOR), `npc_option_npcflag` 4, `condition_id` 6180011 (`ws:94-95`). With a menu of his own,
    menu 0's default vendor option is no longer offered (D3).
  - **Mau'ari.** `creature_template` 10307: `gossip_menu_id` 6180008.
    - `gossip_menu` (6180008, text 3375, condition 0) and (6180008, text 3377, condition 6180012): the higher fitting
      condition wins (`Player.cpp:14417-14445`), so 3377 once 975 is rewarded (`ws:119-125`).
    - `gossip_menu_option` (6180008, 0): "I'd like you to make me a new Cache of Mau'ari please.", `option_id` 1,
      `npc_option_npcflag` 1, `action_menu_id` -1, `action_script_id` 6180031, `condition_id` 6180012 (`ws:121`). No item
      condition, as the C++ (module defect 3 is the module's to fix first).
    - `gossip_scripts` 6180031: delay 0, CAST_SPELL 15, 16351, source Mau'ari, target the player (`ws:135`).
  - **Artorius, the option and the transform.** `creature_template` 14531: `gossip_menu_id` 6180009 (`ai_name` 'EventAI' and
    `script_name` kept). `gossip_menu` 6180009 with no text row.
    - `gossip_menu_option` (6180009, 0): "Show me your real face, demon.", `option_id` 1, `npc_option_npcflag` 1,
      `action_menu_id` -1, `action_script_id` 6180032, `condition_id` 6180019 (`ws:358-361`).
    - `gossip_scripts` 6180032 (source Artorius, target the player; `ws:227-234`, `ws:290-312`, `ws:218-225`):
      - delay 0: MODIFY_FLAGS on `npc_flags`, remove 1 (gossip); MOVEMENT 20 idle;
      - delay 5: EMOTE 1, 15 (`EMOTE_ONESHOT_ROAR`);
      - delay 10: UPDATE_ENTRY 27, 14535; SET_HOME_POSITION 34 (where he stands); MOVEMENT 20 idle.
  - **Artorius, the fight.** `creature_ai_events` on 14531 (the AI made for 14531 is the one the Doombringer keeps, `sh:21-24`),
    each with its `creature_ai_scripts` row of the same id:
    - 6180040: AGGRO 4, `condition_id` 6180020 (the attacker is not a hunter): TEMP_SUMMON 10, 14503 at his position, 20 min,
      attacking the invoker; SET_HOME_POSITION 34 to the spawn (7909.71, -4598.67, 710.008, 0.606); DESPAWN_CREATURE 18, 0 ms
      (`ws:237-245`, `ws:252-279`). On both entries, as the C++ (`Aggro` is not gated by entry).
    - 6180041: TIMER_IN_COMBAT 0, 5000-8000, repeat 15000-20000, CAST_SPELL 23257 on himself, `condition_id` 6180013 (source
      entry 14535) (`ws:333-339`).
    - 6180042: TIMER_IN_COMBAT 0, 7500 / 7500, CAST_SPELL 23298 on the victim, `condition_id` 6180023 (entry 14535 and the
      victim within 25 yd) (`ws:341-350`).
    - 6180043: TIMER_IN_COMBAT 0, 1000 / 1000, the script of 6180040, `condition_id` 6180024 (entry 14535 and two fighting
      players within 40 yd) (`ws:330`; D10).
    - 6180044: TIMER_OOC 1, 1200000 / 0 (once), DESPAWN_CREATURE 18, `condition_id` 6180013 (`ws:207-208`, `ws:316-325`; the
      C++ counts from the transform, the rows from the last time out of combat: part of D10).
  - `conditions`:
    - 6180010 QUESTTAKEN 9, 5126, `value2` 1 (incomplete);
    - 6180011 REPUTATION_RANK_MIN 5, 589, rank 4 (Friendly);
    - 6180012 QUESTREWARDED 8, 975;
    - 6180013 SOURCE_ENTRY 16, 14535;
    - 6180014 QUESTTAKEN 9, 7636, `value2` 1; 6180015 LEVEL 15, 60, `value2` 1 (or higher); 6180016 RACE_CLASS 14, race 0,
      class mask 4 (hunter); 6180017 ITEM 2, 51636, 1; 6180018 AND -1 (6180015, 6180016, 6180017); 6180019 OR -2 (6180014,
      6180018);
    - 6180020 RACE_CLASS 14, class mask 4, flag reverse (the AGGRO invoker is not a hunter);
    - 6180021 DISTANCE 38, the victim at most 25 yd; 6180022 UNIT_COUNT 76, 2 players within 40 yd, flags alive | no GM |
      fighting;
    - 6180023 AND -1 (6180013, 6180021); 6180024 AND -1 (6180013, 6180022).
  - Nothing for the yeti (D13 equal; D12 waits for lab point 4) and nothing for Serpent Sting (D11 equal).
  - Wip checks before the GO review: the menus with options only (no text row); QUESTTAKEN's `value2` meaning; the AGGRO
    event's condition target (the attacker); SOURCE_ENTRY after `UpdateEntry` (the creature, not its template at creation);
    TEMP_SUMMON's attack flag; MODIFY_FLAGS on `UNIT_NPC_FLAGS`; the ids of the AND / OR rows (each inner row lower than its
    AND / OR); `rows_lint` before compile.
  - Proof:
    - ws-lorax, ws-rivern, ws-mauari and ws-artorius green on i3 / w1, their R1 `expect_fail`s lifted;
    - on i1 / i2 / w2 still green, with nothing doubled (1.10).

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | LX2 / AR1 / MA2 / RV2 fall on a missing option, LX3 / AR3 / MA1 / RV2's Below on an option that should be hidden; LX4 on a wrong text or title; LX5 / MA6 / LX7 on a quest status that did not move; MA3 on no cast or no item; AR4 on a second window or a walk; AR6 on the Amiable's name at t; AR8 on no Cleaner; AR16 on the Doombringer's name after the respawn; UY1 on no yeti; UY3 on a yeti left after u |
| 2. GM-set vs played | played: the clicks, the selects, the accepts, the turn-ins, the vendor, the item use, the Doombringer's pull. GM-set: the hops, the reads, `.quest add` (969 with its shards, 7636 whose giver is in Felwood, 5163 whose giver needs 977), `.additem` (the shards, the cache's removal), `.modify rep` (the standing), `.quest remove`, `.respawn`, `.gm on` to end The Cleaner |
| 3. places a player cannot reach | none: Everlook, Lorax's ledge, Frostsaber Rock and Artorius's loop are open ground |
| 4. which world | in the game: Artorius's `.npc aiinfo` class (W2) in every Setup; d6 / rows pinned by `depends` |
| 5. shortcut kills | none: nobody is killed; The Cleaner ends by its own evade under `.gm on` |
| 6. anchored windows | every window counts from a mark set by the act (`g`, `a`, `e`, `c`, `s`, `t`, `x`, `r`, `u`) and ends inside its step; the one long wait (Legacki's run) is a `wait_for` on a record both modes produce |
| 7. scaled | none (AR14's 20 min is left U) |
| 8. what the cards do not see | the E and U rows (section 3); the hunter's fight (AR2, AR9-AR15); module defects 1, 2, 4-9; the roar (a shot, AR5) |
| 9. console errors | `forbid_err` from Setup with `new_only`; no known line |
| 10. staleness | `depends` = `modules/mod-zone-winterspring/`, `modules/mod-miscellaneous/` (ws-artorius), the R1 update, `trt:crates/trt/` |
| 11. Setup does only its subject | two hops per card (one for ws-artorius), the second with `setup_reason` (W2 on Artorius); the same-level premise; the quest, item and standing premises cited from the rows |
| 12. the seat | One for the neutral (Lorax, Artorius, Everlook's yeti) and the Alliance content (Rivern); Orko for the Horde chain of Mau'ari (4.1) |

## DECISIONS (for the reviewer; the default first)

1. R1's shape. **Default:** the package of 8.2: gossip menus and conditions for Lorax, Rivern and Mau'ari, Artorius's option
   and gossip script, and EventAI rules on 14531 gated by the entry 14535. Alternative: the gossip parts only, with Artorius's
   fight left C++ only (D8 and D9 accepted instead of fixed).
2. A hunter seat. **Default:** none now; AR2 and AR9-AR15 stay U and ws-artorius plays the non-hunter's path. Alternative: a
   level 60 hunter (either side; 7636 has no race mask) and a second card `ws-artorius-hunt` for the claim, Frenzy, Doom,
   Serpent Sting and the head.
3. The pet in the fight. The C++ despawns the demon when a hunter's pet aggroes first or joins (the class is read from the
   attacker, and a pet makes the threat list two). **Default:** keep it as the measured C++ behaviour, and accept that the rows
   count only players (D10). Alternative: change the module to let the claimant's own pet fight, then the rows follow.
4. Mau'ari's seat. **Default:** Orko, by the chain's Horde start 6606. Alternative: One (969 and 975 have no race mask).
5. The Cleaner's home. **Default:** a README line in this module naming `mod-miscellaneous` as the source of The Cleaner
   (module defect 5). Alternative: move `npc_the_cleaner` into `mod-zone-winterspring`.

## Counts

45 mechanic rows: M 27, E 7, U 11. 26 of the 27 M are read by the cards (W2 as the world proof); W1 has none (a log read).

| Class | Rows |
|---|---|
| M (27) | W1, W2, LX2-LX7, RV2, RV3, MA1-MA6, AR1, AR3, AR4, AR6, AR8, AR16, AR17, UY1-UY3, UY5 |
| E (7) | LX1, RV1, RV4, RV5, MA7, AR7, UY6 |
| U (11) | W3, AR2, AR5, AR9-AR15, UY4 |

D: 16:

| Class | Count | D |
|---|---|---|
| rows wrong | 6 | D1, D3, D5, D6, D8, D9 |
| accepted | 1 | D10 |
| open | 2 | D12, D14 |
| equal on both | 7 | D2, D4, D7, D11, D13, D15, D16 |

Module defects: 9 items: low 4 (items 1-4), trivial 2 (items 6, 7), doc 3 (items 5, 8, 9). Rows defects: R1 (high, a rows wip
package, ids 6180001-6180099).

Old cards: none of the module's; the vendor-frame cards b308 / b308v are kept untouched.

New cards: 5:

| Folder | Card | Lead |
|---|---|---|
| `Lorax` | ws-lorax | One (neutral) |
| `Rivern-Frostwind` | ws-rivern | One (Alliance) |
| `Witch-Doctor-Mauari` | ws-mauari | Orko (Horde) |
| `Artorius` | ws-artorius | One (neutral) |
| `Umis-Yeti` | ws-yeti | One (neutral) |
