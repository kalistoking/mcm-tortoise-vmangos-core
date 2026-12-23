# Feralas (map 1, zone 357): the audit sheet

Opus 5.5, 2026-11-02 (board FE1, EPIC10.28). Same structure as `test-cases/Azshara/SHEET.md`, `test-cases/Hateforge-Quarry/SHEET.md`
and `test-cases/Stormwrought-Ruins/SHEET.md`. the owner’s rule of 2026-11-02: a zone is done like a dungeon, by its module and not
by the flat cards; measure the C++ first, then make the rows identical. Row ids (SH7, KI9, MU6 ...) are cited in the quotes of the
cards to be generated; D-numbers are the parity differences of section 1.11. It covers the whole module, eight registered names:
Gregan Brewspewer's gossip and vendor gate, the Screecher Spirit's talk credit for "Screecher Spirits", Shay Leafrunner's escort for
"Wandering Shay", the three arena bosses of The Maul (Mushgog, The Razza, Skarr the Unbreakable) with Griniblix's yells and the
invocation off the stands, and Kindal Moonweaver's escort with the Captured Sprite Darters for "Freedom for All Creatures"; with them
the base data those lean on (quests, the arena game events, the cage door, the Black Lotus).

**Count:** 86 mechanic rows: M 77, E 4, U 5 (65 M read by a card). **Cards: 10** (fe-gregan, fe-screecher, fe-shay,
fe-shay-rockbiter, fe-shay-lost, fe-mushgog, fe-razza, fe-skarr, fe-kindal-saved, fe-kindal-lost), none built. **Rows:** rows
**exist for all eight names** (d6 `sql/d6/feralas_as_rows.sql` at 15c05c6ce, d6 line only, not on fork/1181dev; they need the d6
core's G30, `CONDITION_POSITION_Z` type 68, for the invocation). 22 parity differences (D1-D22): 8 rows defects to make identical,
2 where the rows are right and the module is wrong (FE2), 12 none (timing grain, stated and accepted). FE2: 9 module defects.

Research only, no run, no MySQL. Live-only facts are open SELECTs in section 6 (literal, for the lab). Sources:

- **C++** = `modules/mod-zone-feralas/` (this worktree, tc/fe-sheet off fork tc/cards-new-way caa0a2165; the module tree is identical
  to fork/1181dev, `git diff fork/1181dev -- modules/mod-zone-feralas` empty): `fe` = `src/feralas.cpp` (1022 lines: header
  `fe:17-22`, Gregan `fe:34-56`, Screecher Spirit `fe:62-69`, Shay `fe:74-275`, Mushgog `fe:277-402`, The Razza `fe:404-489`, Skarr
  `fe:491-588`, `GetAI_*` `fe:590-603`, Kindal and the sprites `fe:608-966`, `AddSC_feralas` `fe:972-1020`); `ldr` =
  `src/mod_zone_feralas_loader.cpp` (22 lines, conf `mod-zone-feralas.Enable`, default 1 (`conf/mod-zone-feralas.conf.dist:12`,
  `ldr:15`); startup line "[mod-zone-feralas] Feralas's scripts registered from the module" (`ldr:21`) or "[mod-zone-feralas]
  disabled by mod-zone-feralas.Enable -- no script registered" (`ldr:17`)). Eight names: `boss_mushgog`, `boss_skarrtheunbreakable`,
  `boss_therazza`, `npc_gregan_brewspewer` (gossip hooks only), `npc_screecher_spirit` (gossip hello only), `npc_shay_leafrunner`,
  `npc_kindal_moonweaver`, `npc_captured_sprite_darter`. The README (46 lines): copied out of the core by trt `scripts/split_modules.py`;
  Shay was B305, the other seven B307. 1044 lines of C++ in all.
- **rows** = d6 15c05c6ce (read with `git show`, never checked out), `rows` = `sql/d6/feralas_as_rows.sql` (485 lines, written by trt
  `scripts/tier2/feralas.py`; spec `Claude outputs/b307-feralas-rows-spec.md`): header with its own list of differences
  (`rows:1-35`); `ai_name` EventAI on 7774, 7956, 7997, 11447, 11497, 11498 and gossip menus 1802 (7775) and 1405 (8612)
  (`rows:37-44`); conditions 777428-777475 (`rows:50-80`) and the shared 230121 (type 62 reversed, "C++ gone"), 230130, 230126
  (`rows:86-88`, INSERT IGNORE); broadcast texts 777439-777450 (`rows:94-105`); the dormant vmangos EventAI rows of the three bosses
  deleted (1144701-1144705, 1149701-1149707, 1149801-1149804, `rows:108-139`); EventAI rules (`rows:144-212`), their action scripts
  (`rows:218-345`), generic scripts (`rows:351-426`), `gameobject_scripts` 50029 (`rows:432-435`), `gossip_scripts` 777480
  (`rows:441-442`), `quest_start_scripts` 2845 and 2969 (`rows:448-469`), `gossip_menu_option` 1802/0 and 1801/0 (`rows:475`,
  `rows:481`), `quest_template` StartScript 2845 / 2969 and gossip menu 1405's script (`rows:483-485`). `rst` =
  `sql/d6/feralas_restore.sql` (219 lines: undoes the above and re-inserts the vmangos rows). `a15` = `docs/a15-feralas-core-copy-out.md`
  (97 lines: the d6 core with `feralas.cpp` taken out, losses 1-13). `g30` = `docs/b287-b307-generic-core.md` (G30). No Feralas rows
  on fork/1181dev (the 777401 / 777500 hits there are coordinates in unrelated rows, not ids).
- **Core** (this worktree): `fol` = `src/game/AI/ScriptedFollowerAI.cpp` (`JustDied` `fol:119-145`: the quest failed for the leader's
  group, or the leader alone, then `OnEscortFailed(true)`; `JustRespawned` `fol:147-158`: state none, faction back; `EnterEvadeMode`
  `fol:160-207`; the update check every 300 ms `fol:209-278`: no member within `MAX_PLAYER_DISTANCE` 100 yd or the leader's quest
  no longer incomplete -> `OnEscortFailed(false)` and `DisappearAndDie`, COMPLETE without POSTEVENT -> `DisappearAndDie`
  `fol:215-219`; `UpdateFollowerAI` -> `UpdateSpellsList` `fol:280-289`; `StartFollow` `fol:314-351`, refused in combat (`fol:316`)
  or while already following (`fol:322`), npc flags none; `SetFollowComplete` `fol:380-398`; `SetFollowPaused` `fol:400-423`, a
  no-op unless following), `PET_FOLLOW_DIST` 2.0 (`Pet.h:138`), `INTERACTION_DISTANCE` 5 (`Object.h:50`), spell lists under
  CreatureEventAI (`CreatureEventAI.cpp:969`) and ScriptedAI (`ScriptedAI.cpp:83`), `CreatureAISelector.cpp:37-87` (a script found by
  name first, then `ai_name`).
- **Same on both sides** (`sql/base`, this worktree, and the same on the d6 line; no d6 world update touches the eight entries):
  `creature_template` (all `ai_name` '' in base; 7774 Shay level 50 faction 79 npc_flags 2 unit_flags 768; 7775 Gregan faction 35
  npc_flags 7 gossip menu 0; 7956 Kindal level 42 faction 124 npc_flags 2 unit_flags 4608 `spell_list_id` 79560; 7997 sprite faction
  534, mana; 8612 spirit faction 35 npc_flags 1, no spawn; 11447 Mushgog level 60 rank 2 faction 14 no mana, spells 12747 / 21748;
  11497 The Razza mana 24340 faction 14, spells 22937 / 16033; 11498 Skarr faction 45 no mana, spells 15496 / 11428 / 13737; 14395
  Griniblix faction 35; 7765 Rockbiter), `creature` (Kindal 50005 at -4481.82 858.53 74.63, 30 s; sprites 50062-50073 around -4540
  816 60.4, 30 s; Griniblix 50061 at -3762.79 1135.47 159.675; Rockbiter 50082 at -3385.91 2495.84 23.56, about 616 yd from Shay; Shay
  2569561 at -2841.94 2785.45 94.40, 300-360 s; Gregan 50145 at -3551.3 2305.97 62.82; Mushgog 1173150 and Skarr 1173151 at -3758.47
  1096.15 131.97, The Razza 1173152 at -3753.2 1097.89, respawn 25200 s), `game_event_creature` (35 Mushgog, 36 Skarr, 37 The Razza:
  "The Maul: ...", 420 min of every 1260), `script_texts` -1001106..-1001116, `broadcast_text` (4079-4081, 4122-4125, 5285 female only;
  9504, 9507 chat type 0; 4720, 3370), `gossip_menu` 1405->2039, 1801->2434, 1802->2433 (no options in base), `npc_text`
  2039 / 2433 / 2434, `npc_gossip` 50145->2433, `npc_vendor` 7775 (11141 only), `quest_template` 2844, 2845, 2969, 3520, 3909 and
  the relations (7775 gives 4041 / 4143, ends 4041 / 4142), `gameobject` 50029 (Cage Door 143979, lock 859), `gameobject_template`
  176589 (Black Lotus), `item_template` 9189 (Shay's Bell, spell 11402), 10699 (Yeh'kinya's Bramble, 12699), 12301 (Bamboo Cage
  Key), `conditions` 85, 738, 999, 1000.
- **Old cards** = 20 flat cards in `Feralas/{Mushgog,Razza,Skarr,_events}/` (b305s1/s2/s9, b307g/s/k1/k2/m/r/u, each with a `c`
  twin), written by hand (read; section 2).

World convention: ONE card per mechanic group, the same file run on a C++ world (i1 / i2 / w2: mod-zone-feralas loaded)
and on a rows world (i3 / w1: the module not loaded, the rows applied, a d6 core with G30). The world picks the mode; the card neither
cleans nor switches it: no `module load/unload`, no clean/restore SQL, no `.reload`, no `[env] d6` pin, no `c` / `i3` twin. The C++ is
the reference unless proven wrong (A16); a red rows run beside a green C++ run is a rows defect (section 8.2). A premise failure is
"nelze posoudit", not red. Every card lists both of its runs (green once on a C++ world and once on a rows world).

**World proof.** One read in every Setup, W2: `.npc aiinfo` at a unit with a class, its `AIName: ` reply waited for. A C++ world shows
the module's class (`npc_shay_leafrunnerAI`, `npc_kindal_moonweaverAI`, `npc_captured_sprite_darterAI`, `boss_mushgogAI` ...), a
rows world `CreatureEventAI`. Gregan and the Screecher Spirit cannot prove the world (gossip hooks only, no AI: both worlds give the
core's default class), so fe-gregan and fe-screecher read W2 at Shay 2569561 before they hop. The bosses exist only inside their arena
event (X1): their cards start the event first, then read W2 at the boss. W3 (the AI name) is recorded in the same reply. Feralas is
open world (map 1): no instance store read.

Classes: **M** measurable (wire / chat / combat log / trt.log / Lua / GM read), **E** eyes or an event / a long wait, **U**
unobservable (the reason given). Parity: `=` the same on both worlds, or a D-number. Column "Card": the card that reads the row, or
"none" and why. Column "Rows": the cite, or "none yet" where no row exists.

## 1. Inventory

### 1.1 Units (map 1, `sql/base`)

| Entry | Name | Script name | Spawn (guid) | Notes |
|---|---|---|---|---|
| 7775 | Gregan Brewspewer | `npc_gregan_brewspewer` | 50145 | vendor and questgiver (npc_flags 7), gossip hooks only |
| 8612 | Screecher Spirit | `npc_screecher_spirit` | none (summoned by 12699 from item 10699) | gossip hello only |
| 7774 | Shay Leafrunner | `npc_shay_leafrunner` | 2569561 | FollowerAI, quest 2845 |
| 7765 | Rockbiter | none | 50082 | Shay's goal, 2845's ender |
| 11447 | Mushgog | `boss_mushgog` | 1173150 (event 35) | arena boss |
| 11497 | The Razza | `boss_therazza` | 1173152 (event 37) | arena boss |
| 11498 | Skarr the Unbreakable | `boss_skarrtheunbreakable` | 1173151 (event 36) | arena boss |
| 14395 | Griniblix the Spectator | none | 50061 (z 159.7, the stands) | yells for the three bosses |
| 7956 | Kindal Moonweaver | `npc_kindal_moonweaver` | 50005 | FollowerAI, quest 2969 |
| 7997 | Captured Sprite Darter | `npc_captured_sprite_darter` | 50062-50073 (12) | the cage, 40 yd of door 50029 |

### 1.2 Objects, items, events

- Cage Door 50029 (template 143979, door, state 1, lock 859): the Bamboo Cage Key 12301 (quest 2969's source item) opens it.
- Black Lotus 176589: Mushgog's death drop (MU9).
- Items: Shay's Bell 9189 (spell 11402, 60 s cooldown; quest 2845 asks it in the bag), Yeh'kinya's Bramble 10699 (spell 12699, the
  spirit), Bait 11141 (Gregan's only stock).
- Game events 35 / 36 / 37 "The Maul: ...": 420 min of every 1260; a boss exists only while its event runs.

### 1.3 The way in

Open world, no door but the cage. Gregan: `.go creature 50145`. Shay: `.go creature 2569561` (faction 79, friendly to the Alliance;
2845 and 2969 are Alliance quests, races 589). Rockbiter is 616 yd from Shay. The Maul: inside its event's hours (9.4 F1; `.event` is refused under the lease), `.go creature
50061` (the stands, z 159.7, Griniblix's spot) or `.go creature 1173150` (the floor). Kindal: `.go creature 50005`; the cage door is
about 70 yd south-west of her.

### 1.4 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the startup line names the module's state | `ldr:17` / `ldr:21` | no line (the module is not loaded) | none: a log read for the lab (6.14) | M | = by design | none |
| W2 | the module at the card's unit | `.npc aiinfo`: `(...npc_shay_leafrunnerAI)`, `(...npc_kindal_moonweaverAI)`, `(...boss_mushgogAI)` ... | `(...CreatureEventAI)` (`rows:37-44`) | Setup of every card: W2 at the card's unit (Shay 2569561 for fe-gregan and fe-screecher), `wait_for` the reply | M | = by design | all ten |
| W3 | the AI name the same reply records | `AIName:  - ` (base `ai_name` '') unless a world carries `rows:37-44` | `AIName: EventAI` | the same reply, recorded | M | = by design | all ten |

### 1.5 Gregan Brewspewer (7775), "GR"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| GR1 | the greeting is npc text 2433 ("name's Gregan") | `fe:43` | `gossip_menu` 1802->2433 (`rows:38`, base) | `GetGossipText()` contains "Gregan" | M | = | fe-gregan |
| GR2 | without 3909 incomplete: no "Buy somethin', will ya?" | `fe:39` | condition 777451 on 1802/0 (`rows:57`, `rows:475`) | No-quest step: `GetGossipOptions()` has no "Buy" | M | = | fe-gregan |
| GR3 | with 3909 incomplete: the option "Buy somethin', will ya?" | `fe:39-40` | 1802/0, broadcast 4720 (`rows:475`) | Quest step: `.quest add 3909`, the option is listed | M | = | fe-gregan |
| GR4 | picking it: text 2434 ("Evoroot") with "I want to browse your goods." | `fe:48-52` | 1802/0 -> menu 1801 (`rows:475`), 1801/0 broadcast 3370 (`rows:481`) | select it; `GetGossipText()` contains "Evoroot", the browse option listed | M | = | fe-gregan |
| GR5 | browse opens the vendor list: Bait 11141, one item | `fe:53-54` | 1801/0 option type vendor (`rows:481`) | select it; `GetMerchantNumItems()` = 1, item 11141 | M | = | fe-gregan |
| GR6 | a questgiver: his quests (4041, 4143 / ends 4041, 4142) in the same menu | `fe:36-37` | the core's gossip adds them (gossip menu 1802 has no quest gate) | none: depends on One's quest log; core-equal | M | = | none |

### 1.6 Screecher Spirit (8612), "SC"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| SC1 | the click shows npc text 2039 ("hovers over its fallen body") | `fe:64` | gossip menu 1405->2039 (`rows:41`, base) | `GetGossipText()` contains "hovers over" | M | = | fe-screecher |
| SC2 | with 3520 taken: talked-to credit (1/3) | `fe:65` | `gossip_scripts` 777480 command 83 (`rows:441`, `rows:484`) | Quest step: `Screecher Spirits ... 1/3` (quest log line / objective text) | M | = | fe-screecher |
| SC3 | after the click it is not selectable | `fe:66` | 777480 flag 33554432 (`rows:442`) | Lua `TargetByName` fails, or `.npc info` unit flags hold 0x2000000 | M | = | fe-screecher |
| SC4 | without 3520: no credit, still not selectable | `fe:65-66` (TalkedToCreature credits nothing) | the same script (`rows:441-442`) | No-quest step on a second spirit: no objective line, not selectable | M | = | fe-screecher |

### 1.7 Shay Leafrunner (7774), "SH"

The escort: a player with 2844 done accepts 2845; Shay follows at 5 yd, wanders off after 30 s, comes back when the player rings
Shay's Bell, and ends the quest for the group when Rockbiter is within 20 yd of her.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| SH1 | the accept: "Don't forget to get my bell..." (-1001106) to the player | `fe:253` | `rows:450` (777439) | Accept step: chat line in a+0..a+3 | M | = | fe-shay, fe-shay-rockbiter, fe-shay-lost |
| SH2 | the accept removes IMMUNE_TO_NPC (back at her respawn, `fe:113-117`) | `fe:254` | `rows:451` | none: no fight with an NPC in the cards | M | = | none |
| SH3 | her follower faction | the player's own template (`fe:256`, `fe:175`) | 113 (`rows:452`) | `.npc info` faction != 79 after the accept (both); the value recorded | M | D1 | fe-shay |
| SH4 | npc flags 2 -> 0 while she follows | `fol:314-351` | `rows:453` | `.npc info` npcFlags 0 | M | = | fe-shay |
| SH5 | she follows the starter at 5 yd | `fe:175`, `fol:314-351` | `rows:456` | two `.gps` reads after One walks 20 yd: Shay within 8 yd | M | = | fe-shay |
| SH6 | the starter's group joins (credit and the lost check run over the group) | `fol:209-278` (leader's group) | `rows:455`, 777425 (`rows:351`) | none: one-player cards (section 4) | M | = | none |
| SH7 | 30 s after the accept: emote "%s begins to wander off." (-1001114) and one of four lines (-1001107..-1001110) | `fe:208-226` | 777402 (`rows:144`, `rows:218-220`) | Wander step: emote in a+28..a+34, one of four lines with it | M | = | fe-shay |
| SH8 | she walks to a point 25-40 yd off at a random angle, the follow paused | `fe:208`, `fe:229-231` | `rows:221-223`, 777421-777424 (`rows:352-355`) | `.gps` at w+12: Shay 20-45 yd from One, One standing | M | D4 | fe-shay |
| SH9 | no second wander until the bell (the timer stops at 0) | `fe:210` | phase 2 stops 777402 (`rows:218`) | forbid a second "begins to wander" in w..w+70 (no bell) | M | = | fe-shay |
| SH10 | Shay's Bell 11402 from a player: she runs back and follows again | `fe:261-275`, `fe:180-185` | 777403 (`rows:145`, `rows:224-227`), condition 777438 | Bell step: use 9189 at b; `.gps` at b+10: within 8 yd | M | D6 | fe-shay |
| SH11 | the bell's line, one of three (-1001111..-1001113) | at the bell (ResumeFollowing, FE2 item 2, core c1ba6327a; before it `fe:145-164`, on her next line-of-sight tick) | at once (`rows:226`) | one of three lines in b..b+10 | M | D2 (closed by FE2 item 2) | fe-shay |
| SH12 | she wanders again 60 s after the bell's line | `fe:147-148` (the recall line sets the timer to 60 s) | the 60 s repeat of 777402 in phase 1 (`rows:144`; frozen in phase 2, resumed by the bell's phase 1: L+60 too) | emote in L+55..L+66, L the bell's line on the client's clock (9.4 F2) | M | D3 | fe-shay |
| SH13 | Rockbiter within 20 yd: her line (-1001115), his line (-1001116) | `fe:123-130` | 777404 (`rows:146`, `rows:228`), 777420 (`rows:356-357`) | Rockbiter step: both lines in r..r+5 | M | D5 | fe-shay-rockbiter |
| SH14 | 2845 credited for the group | `fe:131-133` | `rows:358` | quest 2845 complete (done = 1) in r..r+5 | M | = | fe-shay-rockbiter |
| SH15 | she walks to his contact point and is gone 30 s later | `fe:134-143`, `fe:135` | `rows:359-363` | `gone 7774` in r+28..r+35 | M | = | fe-shay-rockbiter |
| SH16 | 910 s after the accept she disappears | `fe:177`, `fe:189-199` | map event 777401 limit 910 s (`rows:454`), failure 777426 (`rows:364-366`) | none: a 910 s wait (the quest's own 900 s limit fails it first) | E | D7 | none |
| SH17 | the escort lost (no member within 100 yd, or the leader off 2845): she disappears, 2845 stays incomplete | `fol:209-278` | condition 777436 chain (`rows:51-55`), 777426 (`rows:365-366`) | Lost step: One `.go xyz` 150 yd off at l; `gone 7774` in l..l+3; 2845 still done = nil | M | D8 | fe-shay-lost |
| SH18 | she dies: 2845 failed for the group | `fol:119-145`, `fe:166-171` | 777426 FAIL_QUEST under 738 (`rows:364`) | Death step: after `.respawn` and a new accept, `.die` at Shay; 2845 done = -1 | M | = | fe-shay-lost |
| SH19 | at her respawn: faction 79, npc flags 2, IMMUNE_TO_NPC back | `fol:147-158`, `fe:113-117` | the template (faction / flags restored on respawn, `rows:452` "back at her respawn") | after `.respawn`: `.npc info` faction 79, npcFlags 2 | M | = | fe-shay-lost |
| SH20 | a second accept while she follows: ignored | `fol:322` | 777428 (`rows:50`, `rows:449`) | none: needs a second player | M | = | none |
| SH21 | the rows run only with the C++ gone | (the C++ wins by name, `CreatureAISelector.cpp:37-87`) | 230121 on the start and every rule (`rows:144-146`, `rows:448`) | none: W2 proves the mode | U | = by design | none |

### 1.8 The arena bosses: Mushgog (11447) "MU", The Razza (11497) "RZ", Skarr the Unbreakable (11498) "SK"

Shared: Griniblix 14395 yells at the pull if he is alive and within 1800 yd; every 5-10 s a random attacker standing on the stands
(z > 142) is pulled down beside the boss (visual 25681, a teleport 5 yd above the boss).

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| MU1 | the pull: Griniblix yells "Leaf him alone Mushgog!" once per reset, only alive | `fe:311-324` | 1144717 (`rows:153`, `rows:236`, 777450 `rows:105`, condition 1000) | Pull step: yell in g..g+3 `mn 1 mx 1` | M | = | fe-mushgog |
| MU2 | Spore Cloud 22948 on a random attacker at 6 s, then 7.5-12 s once a cast lands | `fe:348-355` | 1144711 (`rows:147`, `rows:229`) | `start 22948 by 11447` in g+5..g+18.5; forbid before g+5 | M | = | fe-mushgog |
| MU3 | Entangling Roots 12747 on the victim at 2 s, then 8-12 s | `fe:357-363` | 1144712 (`rows:148`, `rows:230`) | `start 12747` in g+1.5..g+4.5; forbid before g+1.5 | M | = | fe-mushgog |
| MU4 | Thorn Volley 21748 at 3.5 s, then 5-9 s | `fe:365-371` | 1144713 (`rows:149`, `rows:231`) | `start 21748` in g+3..g+6; forbid before g+3 | M | = | fe-mushgog |
| MU5 | Enrage 8599 below 20 %, once per reset | `fe:373-377` | 1144714, HP 19 % (`rows:150`, `rows:232`) | Enrage step: `.modify hp` sets 40 %, then 19.5 % of a 61040 base at h (after a Roots lands); `spell 8599 by 11447` and `aura+ 11447 8599` in h..h+3, none at 40 %, once by 17 % (SHEET 9.7 F1) | M | D11 | fe-mushgog |
| MU6 | the invocation: a random attacker above z 142 is pulled to the boss (+5 yd) at 1 s | `fe:380-398` | 1144715 (`rows:151`, `rows:233-234`), condition 777452 (`rows:58`, G30) | One on the stands: One's place "boss" in g..g+2.5 | M | D9, D10 | fe-mushgog |
| MU7 | the next invocation not before 5 s, within 10 s | `fe:393` | 1144716 (`rows:152`, `rows:235`) | Second pull step: back to the stands at g1+1; place "boss" not before g1+3.5, by g1+11 | M | = | fe-mushgog |
| MU8 | an evade re-arms all timers and the yell | `fe:301-309` | 1144718 phase 0 (`rows:154`, `rows:237`) | none: the cards do not force an evade (the arena keeps One in reach) | M | = | none |
| MU9 | his death: 1 in 6 a Black Lotus 176589 at x, y-5, z-0.5, never respawning | `fe:326-341` | 1144719, 777481-777482 (`rows:155`, `rows:238`, `rows:367-368`) | none: a 1 in 6 chance needs many kills (and a 7 h respawn) | E | D12 | none |
| RZ1 | the pull: Griniblix yells "Woohoo! They are into it now!" (9504) | `fe:430-443` | 1149715 (`rows:160`, `rows:244`) | yell in g..g+3 `mn 1 mx 1` | M | = | fe-razza |
| RZ2 | Poison Bolt 22937 on the victim at 5 s, then every 6 s | `fe:450-456` | 1149711 (`rows:156`, `rows:239`) | `start 22937` in g+4.2..g+15; forbid before g+4.2 | M | = | fe-razza |
| RZ3 | Chain Lightning 16033 on the victim at 9 s, then 4-7 s | `fe:458-464` | 1149712 (`rows:157`, `rows:240`) | `start 16033` in g+8.2..g+18; forbid before g+8.2 | M | = | fe-razza |
| RZ4 | the invocation at 1 s | `fe:466-485` | 1149713 (`rows:158`, `rows:242`) | place "boss" in g..g+2.5 | M | D9, D10 | fe-razza |
| RZ5 | the next invocation 5-10 s later | `fe:466-485` | 1149714 (`rows:159`, `rows:243`) | second pull: not before g1+3.5, by g1+11 | M | = | fe-razza |
| RZ6 | an evade re-arms the timers and the yell | `fe:422-428` | 1149716 (`rows:161`, `rows:245`) | none (as MU8) | M | = | none |
| SK1 | the pull: Griniblix yells "Looks like Skarr has found his next challenger! ..." (9507) | `fe:521-534` | 1149816 (`rows:166`, `rows:251`) | yell in g..g+3 `mn 1 mx 1` | M | = | fe-skarr |
| SK2 | Cleave 15496 at 7-10 s, then 7-10 s | `fe:541-547` | 1149811 (`rows:162`, `rows:246`) | `start 15496` in g+6.2..g+12.5; forbid before g+6.2 | M | = | fe-skarr |
| SK3 | Mortal Strike 15708 at 8-12 s, then 9-15 s | `fe:549-555` | 1149812 (`rows:163`, `rows:247`) | `start 15708` in g+7.2..g+14.5; forbid before g+7.2 | M | = | fe-skarr |
| SK4 | Knockdown 11428 on the victim at 5-7 s, then 10-13 s once a cast lands; melee range, so the first lands after the second pull (FE2 item 1: was 16033 Chain Lightning, never landed) | `fe:495`, `fe:517`, `fe:557-563` | 1149813 (fe-rows-4) | `spell 11428 by 11498` in g..g+14.5 `mn 1`; forbid before g+4.2 | M | D13 | fe-skarr |
| SK5 | the invocation at 1 s | `fe:565-584` | 1149814 (`rows:164`, `rows:249`) | place "boss" in g..g+2.5 | M | D9, D10 | fe-skarr |
| SK6 | the next invocation 5-10 s later | `fe:565-584` | 1149815 (`rows:165`, `rows:250`) | second pull: not before g1+3.5, by g1+11 | M | = | fe-skarr |
| SK7 | an evade re-arms the timers and the yell | `fe:512-519` | 1149817 (`rows:167`, `rows:252`) | none (as MU8) | M | = | none |

### 1.9 Kindal Moonweaver (7956) and the Captured Sprite Darters (7997), "KI"

The escort: the player accepts 2969 at Kindal, who shuts the cage door and follows him (2 yd) after 3 s. The player opens the door
with the Bamboo Cage Key; the sprites run out along eleven paths. Six saved complete the quest; six dead fail it.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| KI1 | the accept: she stands, faces the player, says 4079 to him | `fe:946-949` | `rows:460-463` | Accept step: 4079 ("Thank you") in a..a+3 | M | = | fe-kindal-saved, fe-kindal-lost |
| KI2 | IMMUNE_TO_NPC removed, faction 231, npc flags none | `fe:948`, `fe:950`, `fol:314-351` | `rows:462`, `rows:464-465` | `.npc info` faction 231, npcFlags 0 | M | = | fe-kindal-saved |
| KI3 | she follows the starter at 2 yd, 3 s after the accept | `fe:950`, `fe:952-961` | `rows:469` (delay 3) | `.gps`: still at her spot at a+2, within 4 yd of One at a+8 after One walks | M | = | fe-kindal-saved |
| KI4 | the cage door shut at the accept | `fe:860` (BeginEvent) | `rows:468` | `go~ 143979 state 1 -> 0` in o..o+9 (the key's lock is a 5 s cast, 3366: open at o+5, 9.4 F3) | M | = | fe-kindal-saved (fe-kindal-lost no longer uses the key, 9.5 R2) |
| KI5 | which sprites take part: within 40 yd of the door at the accept (C++) / at the door's use (rows) | `fe:862-877` | `rows:435` | none: all twelve stand in the cage either way | U | D15 | none |
| KI6 | the door opened by the key: each sprite starts 0-3 s later, faction 10, runs | `fe:780-795`, `fe:734-744` | 50029 (`rows:432-435`), 777484-777504 (`rows:373-412`) | Door step: One uses the key at the door at o; a `move 7997` within 4 s of the door's opening (9.4 F3) | M | D16 | fe-kindal-saved |
| KI7 | each runs a start point then an end point, one of eleven paths | `fe:638-666`, `fe:797-818` | 799711-799721, 799747-799753 (`rows:168-186`, `rows:253-317`), 777500-777503 | none beyond KI8: the path is eyes | E | D16 | none (eyes shot at o+10) |
| KI8 | at its end point a sprite counts as saved and is gone | `fe:819-826`, `fe:880-882` | 799722, 799747-799753 (`rows:286-317`) | `gone 7997` per_unit `mn 6` in o..o+60 | M | = | fe-kindal-saved |
| KI9 | six saved: 4080 to the leader, 2969 credited for the group, Kindal gone and back in 10 s | `fe:884-897`, `fe:921-928`, `fol:215-219` | 777505 (`rows:413-419`) | "done it" (4080) `mn 1 mx 1`; 2969 done = 1; `gone 7956` then `seen 7956` 8-15 s later | M | D20 | fe-kindal-saved |
| KI10 | a sprite dies: counted, gone 10 s later | `fe:759-771`, `fe:900-904` | 799746 (`rows:210`, `rows:341-343`) | Lost step, GM off (a GM sees the dead: no `gone`, 9.4 F4): `.die` at a sprite in the shut cage (the deaths count from the accept on, both worlds, 9.5 R2); `gone` it in k1+8..k1+13 | M | = | fe-kindal-lost |
| KI11 | the sixth death: 4081 to the leader, 2969 failed, Kindal gone | `fe:906-918` | 777506 (`rows:420-426`) | six `.die` in the shut cage (k1..k6, 9.5 R2), from the sixth on beside Kindal (say range 40 yd, 9.4 F4); "making it" (4081) in k0..kz; 2969 done = -1; forbid "done it"; `gone 7956` in k0..kz (C++: once she is out of combat) | M | D18, D23 | fe-kindal-lost |
| KI12 | a sprite's evade: it resumes its path, no home, no reset | `fe:746-757` | 799723-799744 (`rows:187-208`, `rows:318-339`) | none: a sprite fight is not forced | U | = | none |
| KI13 | a sprite's Mana Burn 11981 at 3-6 s, then 7-10 s, only on a mana victim | `fe:834-843` | 799745 on any victim (`rows:209`, `rows:340`) | none: nobody fights the faction-10 sprites in the cards | M | D21 | none |
| KI14 | her aggro: one of 4122-4125 to the victim | `fe:706-709` | 795611 (`rows:211`, `rows:344`) | none: no fight in the cards (a summoned mob would add a premise) | M | = | none |
| KI15 | she dies: 2969 failed for the group, she is back in 10 s | `fe:693-698`, `fol:119-145` | 777459-777463 -> 777508 (`rows:65-69`, `rows:370-372`), 795612 respawn 10 (`rows:212`, `rows:345`) | Death step (fe-kindal-lost): after `.respawn`, accept, `.die` at Kindal; 2969 done = -1; under `.gm on` her respawn is `hp+ 7956` (or `seen 7956`) in d+8..d+16 (9.4 F4) | M | D19 | fe-kindal-lost |
| KI16 | the escort lost (no member within 100 yd, or the leader off 2969): 5285 "run out of time", she is gone | `fe:700-704`, `fol:209-278` | 777508 (`rows:370-372`) | Away step: One `.go xyz` 150 yd off at l; 5285 in l..l+3 (heard: One back at once); `gone 7956` | M | D19 | fe-kindal-lost |
| KI17 | 2969's 360 s limit fails the quest; the escort ends with it | base `LimitTime` 360, `fol:209-278` | map event 777500 370 s (`rows:466`) | none: a 360 s wait | E | = | none |
| KI18 | a sprite that arrives after the success makes the next escort end at once (FE2 item 3) | `fe:880-898`, `fe:676-677` | guarded by 777454 (`rows:287`) | none: needs a sprite held back past the success | U | D22 | none |
| KI19 | a second accept while she follows: 4079 again, the counters and sprites reset (FE2 item 4) | `fe:946-951` (StartFollow refused at `fol:322`, BeginEvent runs) | 777454 (`rows:459`): nothing | none: needs a second player | U | D17 | none |
| KI20 | her spell list 79560 (6660 Shoot, 14443) in her fights | `fol:280-289` | `CreatureEventAI.cpp:969` | none (as KI14) | M | = | none |

### 1.10 Quests, templates, objects ("Q", "T", "X")

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| Q1 | 2845 "Wandering Shay": prev 2844, needs 9189 in the bag, SpecialFlags 2, 900 s; 7774 gives, 7765 ends | base | the same; StartScript 2845 (`rows:483`) | the Shay cards set 2844 rewarded and add 9189 (GM setup) | M | = | fe-shay, fe-shay-rockbiter, fe-shay-lost |
| Q2 | 2969 "Freedom for All Creatures": source item 12301, SpecialFlags 2, 360 s; 7956 gives and ends | base | the same; StartScript 2969 (`rows:485`) | the key arrives with the accept (premise) | M | = | fe-kindal-saved, fe-kindal-lost |
| Q3 | 3520 "Screecher Spirits": 8612 x 3, 10699 / 12699 summon the spirit; 8579 gives and ends | base | the same | fe-screecher sets it by `.quest add` | M | = | fe-screecher |
| Q4 | 3909 "The Videre Elixir" gates Gregan's option | base | the same | fe-gregan | M | = | fe-gregan |
| T1 | the templates of the eight entries: `ai_name` '' in base | base | EventAI on six, gossip menus on two (`rows:37-44`) | W3 | M | = by design | all |
| T2 | the dormant vmangos EventAI rows of the three bosses (Summon Player 22951, a kill say 9500 ...) never run under the C++ (`ai_name` '') | base | deleted on rows worlds (`rows:108-139`), back by `rst` | none (6.4 reads which worlds hold them) | M | D14 | none |
| T3 | Gregan sells only Bait 11141 | base | the same | GR5 | M | = | fe-gregan |
| X1 | the three bosses live only inside events 35 / 36 / 37 (420 min of 1260, one at a time) | base | the same | the boss cards' Setup: no `.event` (refused under the lease); a `seen <entry>` wait stops the card outside its event's hours, `seen <entry>` (premise) (9.4 F1) | M | = | fe-mushgog, fe-razza, fe-skarr |
| X2 | the stands: Griniblix at z 159.7; the invocation needs z > 142 | base, `fe:389` | 777452 (`rows:58`) | the boss cards stand One at 50061 | M | = | fe-mushgog, fe-razza, fe-skarr |
| X3 | the Cage Door 50029 (lock 859) opens with the Bamboo Cage Key 12301 | base | the same | KI6's act | M | = | fe-kindal-saved, fe-kindal-lost |

### 1.11 Parity differences (D)

| D | What differs | C++ | Rows | Kind, severity | Seen by |
|---|---|---|---|---|---|
| D1 | Shay's follower faction | the player's own template, by race (`fe:256`) | 113 (`rows:452`, header (1)) | none in play (both friendly, passive to the party); stated | fe-shay records it |
| D2 | the bell's line | closed by FE2 item 2 (core c1ba6327a): ResumeFollowing says the line and sets the 60 s wander at the bell, while she escorts and before Rockbiter; before it, on her next line-of-sight tick (the self-distance check `fe:145`; with nobody moving, her own wander walk brought it, 9.5 R3) | at once (`rows:226`, header (2)) | none: C++ and rows now agree | fe-shay (window b..b+10 holds both) |
| D3 | a bell while she still follows | resets the wander timer to 60 s (`fe:147-148`) | leaves the timer running (header (3)) | **rows defect, low**: make identical (restart the 60 s repeat on the bell, e.g. a phase round trip) | nobody (the cards ring after a wander) |
| D4 | the wander distance | any 25-40 yd (`fe:230`) | 26.9 / 30.6 / 34.4 / 38.1 yd (`rows:352-355`, header (5)) | none: SH8's window 20-45 yd | nobody |
| D5 | Rockbiter's check | line of sight, as he or she moves (`fe:123`) | every 1 s within 20 yd (`rows:146`, header (6)) | none: at most 1 s later | nobody |
| D6 | whom she follows after the bell | the leader (FollowerAI's leader) | the bell-ringer (`rows:225`) | **rows defect, low**: only in a group where another member rings | nobody (one player) |
| D7 | the 910 s | an update-diff timer, `DisappearAndDie` (`fe:189-199`) | the map event's limit (`rows:454`, header (7)) | none: same outcome | nobody (E) |
| D8 | the lost check | every 300 ms (`fol:209-278`) | the map event's failure condition each tick (`rows:51-55`, header (4)) | none: SH17's window 3 s | nobody |
| D9 | an invocation that picks an attacker on the floor | asks again every update (`fe:380-398`) | goes quiet 5-10 s (SET_PHASE 1 runs whether the teleport step's condition held, `rows:234`) | **rows defect, low**: in a group with a floor attacker the next pull comes 5-10 s late; split the condition to the phase step too | nobody (One alone, always on the stands) |
| D10 | the invocation's visual 25681 | `SendSpellGo` (`fe:391`, `:478`, `:577`) | not reproduced (header) | **rows defect, cosmetic**: a CAST 25681 triggered on the target, or accepted | nobody |
| D11 | Mushgog's Enrage threshold | below 20.0 % (`fe:373`) | HP 19 % (`rows:150`) | **rows defect, low**: 19-20 % enrages only under the C++; make it 20 | fe-mushgog pushes to 18 % (both green) |
| D12 | the Black Lotus chance | 1/6 (`fe:328`) | 49 % x 34 % = 16.66 % (`rows:238`, `rows:367`) | none | nobody (E) |
| D13 | Skarr's 16033 rule | asked, never lands (`fe:557-563`) | not written | none: the same outcome; FE2 item 1 fixes both | fe-skarr (read of 11428 after FE2 item 1) |
| D14 | the dormant vmangos boss rows | present, never run | deleted (`rows:108-139`) | none: the rows replace them | nobody (6.4) |
| D15 | when the sprites are armed | at the accept, within 40 yd of the door (`fe:862-877`) | at the door's use (`rows:435`) | none in play: the twelve stand in the cage | nobody (U) |
| D16 | the sprites' 0-3 s and path picks | `urand(0, 3000)`, `urand(0, 10)` (`fe:734-744`) | quarter points 0 / 1 / 2 / 3 s, integer percents (`rows:373-412`) | none (at most 0.18 pp off 1/11) | nobody |
| D17 | a second accept while she follows | 4079 again, BeginEvent resets the counters and the sprites (FE2 item 4) | nothing (777454, `rows:459`) | **rows right, module wrong**: fix the module | nobody (U) |
| D18 | six sprites dead | FailQuest for the leader only (`fe:912`) | FAIL_QUEST for the group (`rows:424`) | **rows defect, low**: a group's other members keep an incomplete quest under the C++; make it the leader's | nobody (one player) |
| D19 | Kindal lost (distance / leader off the quest) and Kindal dead | lost: 5285, she is gone, 2969 stays incomplete until its 360 s limit; dead: the group's quest fails (`fol:119-145`) | both: 777508 fails the group's quest at once, 5285 if alive (`rows:370-372`) | **rows defect, medium** for the lost case: under the C++ the quest stays incomplete (as the rows already do for Shay, 777426 with 738); add condition 738 to 777508's FAIL_QUEST | fe-kindal-lost Away step (2969 done = nil: red on rows until fixed) |
| D20 | Kindal leaves after the success | `SetFollowComplete` then the 300 ms check (`fol:215-219`), about 0.3 s | at once (`rows:419`) | none | nobody |
| D21 | the sprites' Mana Burn | only on a mana victim (`fe:834`) | on any victim (`rows:340`; the spell fails on a no-mana target) | **rows defect, low**: add a power-type condition | nobody (no sprite fight) |
| D22 | a sprite saved after the success | counts on the idle Kindal (FE2 item 3) | ignored (777454) | **rows right, module wrong**: fix the module | nobody (U) |
| D23 | Kindal's despawn after the sixth sprite death | on the follower's next 300 ms tick out of combat (`fol:211-218`, `fe:906-918`) | at once, in combat too (777506, `rows:426`) | **rows defect, low** (code read, round 1, 9.4 F4): despawn out of combat, or accept as timing grain | fe-kindal-lost (k0..kz holds both) |

Equal by construction: Gregan's greeting, the option gate and the vendor (GR1-GR5), the spirit's three effects (SC1-SC4), Shay's accept,
flags, follow, wander lines, Rockbiter's lines and credit, the lost escort and her death (SH1, SH2, SH4, SH5, SH7, SH9, SH13-SH19), the
arena spells and yells (MU1-MU4, MU7, RZ1-RZ3, RZ5, SK1-SK3, SK6; the rows say 9504 / 9507 as yells, `rows:244`, `rows:251`, as the C++
does), Kindal's accept, follow, door, the sprites' saved / dead counts and the six-saved success (KI1-KI4, KI8, KI10, KI14), all base
data (Q, X).

### 1.12 Under the loaded module

On a C++ world the six AI units find their class by name first (`CreatureAISelector.cpp:37-87`): even where a world carries the
`ai_name` EventAI of `rows:37-44`, the rules never run. The two start scripts and gossip menu 1405's script could still run beside the
C++: 2845 and 2969 stop at their first step under 230121 (`rows:448`, `rows:458`). Gossip menus 1802 (Gregan) and 1405 (the spirit)
are replaced by the C++ hello (`fe:34-44`, `fe:62-69`), so their options and 777480 do not run either. The door's 50029 script runs on
both worlds but stops at once on a C++ world: map event 777500 never starts there (condition 777454, `rows:432`).

## 2. Existing cards (read)

| Old card | Covers | Measures what it claims? | Fate |
|---|---|---|---|
| b307m (175 lines, i3 rows) | MU1 (yell), MU6 (place "boss" in 2.5 s), MU3 / MU4 / MU2 (12747 by 4.5 s, 21748 by 6 s, 22948 by 18.5 s, forbids before), MU7 (second pull g1+3.5..g1+7.5), MU5 (`.modify hp 400000`, `.damage` after a Roots); X1 (`.event start 35`), X2 (One at 50061); "World (control)" | yes for the fight; the second pull's 7.5 s is short of the 10 s max (rewrite to g1+11); `.modify hp` on the boss sets its max too (memory) - rewrite with `.damage` only | **rewritten** as fe-mushgog |
| b307mc (i2 C++) | the same; differs in id, header, control step (expects the class), `world_noise = false` | the same | **removed**: fe-mushgog runs on both worlds |
| b307r / b307rc (142 lines) | RZ1, RZ4, RZ2 (4.2-15 s), RZ3 (8.2-18 s), RZ5; event 37, floor at 1173152 | yes | b307r **rewritten** as fe-razza; b307rc **removed** |
| b307u / b307uc (143 lines) | SK1, SK5, SK4 (forbid 16033 the whole card), SK2 (6.2-12.5 s), SK3 (7.2-14.5 s), SK6; event 36 | yes (SK4's forbid flips green-to-red once FE2 item 1 lands: rewrite to read 11428 then) | b307u **rewritten** as fe-skarr; b307uc **removed** |
| b305s1 / b305s1c (169 lines) | SH1, SH4 (npcFlags 2 -> 0), Q1 (quest log), SH3 (faction 113 on rows only), SH5; SH7 (emote, line, distance at 30 s); SH10, SH11 (bell, line, follow), SH12 (60 s later) | yes; the faction read is world-specific (rewrite: != 79, value recorded) | b305s1 **rewritten** as fe-shay; b305s1c **removed** |
| b305s2 / b305s2c (109 lines) | SH1, SH13 (`.npc summon 7765`, FALLBACK), SH14 (done = 1), SH15 (gone in 35 s) | yes | b305s2 **rewritten** as fe-shay-rockbiter; b305s2c **removed** |
| b305s9 / b305s9c (105 lines) | SH17 (`.go xyz -2971.3 2721.2 52.5`, gone, done = nil) | yes; SH18 and SH19 were not covered | b305s9 **rewritten** as fe-shay-lost (adds Death, Respawn); b305s9c **removed** |
| b307g / b307gc (90 lines) | GR1, GR2, GR3, GR4 ("Evoroot", "browse your goods"), GR5 (one item 11141); no world control step | yes; no W2 | b307g **rewritten** as fe-gregan (W2 at Shay); b307gc **removed** |
| b307s / b307sc (72 lines) | Q3 (`.quest add 3520`), `.npc summon 8612`, SC1, SC2 (1/3), SC3; no control step | yes; SC4 not covered; no W2 | b307s **rewritten** as fe-screecher (adds the no-quest spirit, W2 at Shay); b307sc **removed** |
| b307k1 / b307k1c (128 lines) | KI1 (4079, follow after 3 s), KI6 (`.go` to the cage, click 50029), KI8, KI9 (4080 "done it", done = 1, gone, back in about 10 s); Kindal HP set to 500000 | yes; KI2-KI4 not read | b307k1 **rewritten** as fe-kindal-saved; b307k1c **removed** |
| b307k2 / b307k2c (135 lines) | KI1, KI6, KI10, KI11 (a `.die` loop over 50062-50073: 4081 "making it", done = -1, forbid "done it") | yes; KI15, KI16 not read | b307k2 **rewritten** as fe-kindal-lost (adds Away, Death); b307k2c **removed** |

Rewritten 10, removed 10, none kept, none new beyond the rewrites (fe-shay-lost, fe-screecher and fe-kindal-lost gain steps).
`retire` removes the 20 folders with their `test-cases/MAP.tsv` (lines 157-176) and `test-cases/INDEX.md` (lines 522-541) entries,
and the flat `Claude outputs/karty/test/<id>.toml` on trt main where one exists (memory: retire removes the flat).

## 3. Gap classes (every E and U line)

- **E** (4): SH16 (a 910 s wait; the quest's 900 s limit fails it first), MU9 (a 1 in 6 Black Lotus behind a 7 h respawn), KI7 (the
  eleven paths: an eyes shot at o+10 in fe-kindal-saved), KI17 (a 360 s wait).
- **U** (5): SH21 (the rows' C++-gone gate: W2 proves the mode, nothing else shows it), KI5 (which sprites are armed: all twelve stand
  in the cage either way), KI12 (a sprite's evade: no fight with a faction-10 sprite is forced), KI18 (a sprite held back past the
  success: not playable on demand), KI19 (a second player's accept mid-run: the cards are one-player).

## 4. Party spec

One alone, an Alliance character (2845 and 2969: races 589), level 50+ (the Shay and Kindal cards) and 60 (the arena; `.levelup` in
Setup). A mana class for nothing (KI13 is not read). Two is not needed: no card reads a group (SH6, SH20, D6, D18 and KI19 need one
and are said so). One stays alive by `.modify hp 500000` heals in the arena fights (memory: `.modify hp` sets max too); `.god` is not
used there (it would stop the boss's melee and the Roots read on One). Shay and Kindal are kept alive by staying
out of fights (both are passive followers).

## 5. Card plan (10 cards)

| Card | Group | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|
| fe-gregan | `_events` | i2 (or i1 / w2) | i3 (or w1) | Setup (W2 at Shay); No quest; Quest; Browse; Out | W2, W3, GR1-GR5, Q4, T3 | 90 s |
| fe-screecher | `_events` | i2 | i3 | Setup (W2 at Shay); No quest; Quest; Out | W2, W3, SC1-SC4, Q3 | 90 s |
| fe-shay | `_events` | i2 | i3 | Setup; Accept; Wander; No second wander; Bell; Again | W2, W3, SH1, SH3-SH5, SH7-SH12, Q1 | 260 s |
| fe-shay-rockbiter | `_events` | i2 | i3 | Setup; Accept; Rockbiter | W2, W3, SH1, SH13-SH15, Q1 | 90 s |
| fe-shay-lost | `_events` | i2 | i3 | Setup; Accept; Lost; Respawn; Accept; Death | W2, W3, SH1, SH17-SH19, Q1 | 120 s |
| fe-mushgog | `Mushgog` | i2 | i3 | Setup (event 35); Pull; Second pull; Enrage; Out | W2, W3, MU1-MU7, X1, X2 | 180 s |
| fe-razza | `Razza` | i2 | i3 | Setup (event 37); Pull; Second pull; Out | W2, W3, RZ1-RZ5, X1, X2 | 150 s |
| fe-skarr | `Skarr` | i2 | i3 | Setup (event 36); Pull; Second pull; Out | W2, W3, SK1-SK6, X1, X2 | 150 s |
| fe-kindal-saved | `_events` | i2 | i3 | Setup; Accept; Door; Saved | W2, W3, KI1-KI4, KI6, KI8, KI9, Q2, X3 | 150 s |
| fe-kindal-lost | `_events` | i2 | i3 | Setup; Accept; Door; Lost; Respawn; Away; Respawn; Death | W2, W3, KI1, KI6, KI10, KI11, KI15, KI16, Q2, X3 | 220 s |

Ten cards, none built. Every card runs on both worlds and is written to the C++. Expected reds on the rows world until the rows are
fixed: fe-kindal-lost Away (2969 done = nil under the C++, failed under the rows: D19). The three arena cards share one arena and
never run in parallel on one instance; the Shay cards share Shay and the Kindal cards share Kindal and the sprites (one at a time per
instance, a `.respawn` in each Setup).

### 5.1 Card spec

A generator `test-cases/Feralas/fe_cards.py` on the pattern of `Hateforge-Quarry/hq_cards.py` (`render`, `write_card`, `update_map`,
`pick`, `pick_alive`, `gm_kill`, `hp_to`, `lab_proof`, `engage_at_spawn`, `back_off`, `gps_probe`, `trtheard`, `FERR`). Each card's
`[card]`: `dungeon = "Feralas"`, `suites = ["Feralas"]`, `covers = ["modules/mod-zone-feralas/"]`, `depends` = the module,
`rows:Feralas`, `trt:crates/trt/`; a header comment naming its C++ run and its rows run (a d6 core with G30 for the rows run). Quotes
cite the row ids. English text. `retire` removes the 20 old cards (section 2).

Rules every card keeps:
- **Setup premises, said, with room.** W2 waits for its reply (`wait_for` 20 s) in a 22 s window; `lab_proof` puts a `.gps` round trip
  between the pick and `.npc aiinfo`; the unit's `seen <entry>` at the hop. A premise failure is "nelze posoudit". FERR from Setup.
- **Played where a player can.** Gossip by click (`{ click = guid }`) and `SelectGossipOption`; quests accepted at the giver
  (`AcceptQuest()`); the bell used from the bag (`UseContainerItem`), the key by a click on the door; the arena pull by One's swing or
  `.damage 1` from the stands (FALLBACK marked, as b307m). GM only for the quest prerequisites (`.quest add` / `.quest remove`,
  2844 rewarded), items (`.additem 9189`), the event start, `.respawn`, the health pushes, the gated kills, Rockbiter's summon and the
  spirit's summon (FALLBACK marked; played: walk Shay 616 yd, use 10699 on a Screecher corpse).
- **Every window hangs on a mark** set by the act (`a` the accept, `w` the wander emote, `b` the bell, `r` Rockbiter's summon, `l` the
  hop away, `g` / `g1` the pulls, `h` the push to 18 %, `o` the door, `k` a sprite kill, `d` a death) and ends inside its step.

Per card:
- **fe-gregan.** Setup: W2 / W3 at Shay 2569561, then `.go creature 50145`, `.quest remove 3909`. No quest: click; text "Gregan" (GR1);
  no "Buy" option (GR2); close. Quest: `.quest add 3909`; click; "Buy somethin', will ya?" listed (GR3); select; "Evoroot" and "I want
  to browse your goods." (GR4); select; `GetMerchantNumItems()` = 1 and the link holds 11141 (GR5, T3). Out: `.quest remove 3909`.
- **fe-screecher.** Setup: W2 / W3 at Shay, then to a Screecher corpse spot (or Gregan's camp), `.quest remove 3520`. No quest:
  `.npc summon 8612` (FALLBACK), click: "hovers over" (SC1), no objective line, not selectable after (SC4, SC3). Quest: `.quest add
  3520`, a second spirit, click: "1/3" (SC2), not selectable (SC3). Out: quest removed, spirits `.die`.
- **fe-shay.** Setup: `.respawn` near 2569561, W2 / W3 at Shay, 2845 removed, 2844 rewarded, `.additem 9189`. Accept at a: SH1,
  `.npc info` faction != 79 and npcFlags 0 (SH3, SH4); One walks 20 yd, Shay within 8 yd (SH5). Wander: emote and a line in
  a+28..a+34 (SH7) at w; Shay 20-45 yd off at w+12 (SH8). No second wander: forbid the emote w..w+40 (SH9; the bell waits). Bell at
  b = w+40: Shay within 8 yd by b+10 (SH10), one of three lines in b..b+10 (SH11). Again: the emote in b+55..b+70 (SH12). Out: `.quest
  remove 2845`, `.respawn`.
- **fe-shay-rockbiter.** Setup as fe-shay. Accept at a (SH1). Rockbiter: at a+5 (before the wander) `.npc summon 7765` 10 yd off
  (FALLBACK, marked) at r; both lines in r..r+5 (SH13); 2845 done = 1 (SH14); `gone 7774` r+28..r+35 (SH15). Out: the summoned
  Rockbiter `.die`.
- **fe-shay-lost.** Setup as fe-shay. Accept. Lost: `.go xyz` 150 yd off at l; `gone 7774` l..l+3; 2845 done = nil (SH17). Respawn:
  `.go creature 2569561`, `.respawn`; `.npc info` faction 79, npcFlags 2 (SH19). Accept again (2845 removed first). Death: `.die` at
  Shay at d; 2845 done = -1 in d..d+3 (SH18). Out: `.respawn`, 2845 removed.
- **fe-mushgog.** Setup (inside event 35's hours, 9.4 F1): `.levelup` to 60, `seen 11447` (premise), W2 / W3 at 1173150, One to 50061 (the stands),
  stand and boss points measured. Pull at g (`.damage 1` from the stands, FALLBACK as b307m): yell `mn 1 mx 1` g..g+3 (MU1); place
  "boss" g..g+2.5 (MU6); Roots g+1.5..g+4.5 (MU3), Thorn Volley g+3..g+6 (MU4), Spore Cloud g+5..g+18.5 (MU2), forbids before each.
  Second pull: `.go creature 50061` at g1; place "boss" not before g1+3.5, by g1+11 (MU7). Enrage: after a Roots lands, `.damage` to
  18 % at h (never `.modify hp`); `aura+ 8599` h..h+3 (MU5). Out: gated kill, `.respawn` of the corpse (the event runs on).
- **fe-razza.** As fe-mushgog with event 37 and 1173152: yell 9504 (RZ1), place "boss" (RZ4), Poison Bolt g+4.2..g+15 (RZ2), Chain
  Lightning g+8.2..g+18 (RZ3), second pull (RZ5).
- **fe-skarr.** As fe-mushgog with event 36 and 1173151: yell 9507 (SK1), place "boss" (SK5), Cleave g+6.2..g+12.5 (SK2), Mortal Strike
  g+7.2..g+14.5 (SK3), Knockdown 11428 g..g+14.5, forbid before g+4.2 (SK4: the read after FE2 item 1 and fe-rows-4; the first lands after the second pull, One being out of melee range on the stand until then), second pull (SK6).
- **fe-kindal-saved.** Setup: `.respawn` near 50005, W2 / W3 at Kindal and at sprite 50062, 2969 removed, Kindal's health 500000
  (b307k1's guard). Accept at a: 4079 a..a+3 (KI1); faction 231, npcFlags 0 (KI2); door 50029 state 1 at a+2 (KI4); still at her spot
  at a+2, within 4 yd of One at a+8 (KI3). Door: walk to the door, click it with the key at o; a sprite moves by o+5 (KI6); an eyes
  shot at o+10 (KI7). Saved: `gone 7997` per_unit `mn 6` o..o+60 (KI8); "done it" `mn 1 mx 1`; 2969 done = 1; `gone 7956` then `seen
  7956` 8-15 s later (KI9).
- **fe-kindal-lost.** Setup as fe-kindal-saved. Accept, Door as above. Lost: `.die` at six running sprites k1..k6 (`.die` loop over
  50062-50073, alive ones); one `gone` 8-13 s after its kill (KI10); "making it" after k6, 2969 done = -1, forbid "done it", `gone
  7956` (KI11). Respawn: `.respawn` (Kindal and the sprites back). Away: accept at a, `.go xyz` 150 yd off at l, back at l+1; 5285 in
  l..l+3 (heard on return), `gone 7956`; 2969 done = nil (KI16, D19: red on rows until fixed). Respawn. Death: accept, `.die` at
  Kindal at d; 2969 done = -1; `seen 7956` d+8..d+15 (KI15).

## 6. Open SELECTs (the lab, read-only)

Fourteen points (thirteen SELECTs and one log read). Run each on the world DB of i1, i2, w2, i3 and w1 and answer per world in
the port notes, then a section 9.x here. Points 1, 2, 3 and 14 matter first.

1. The templates per world (W3, T1):
   ```sql
   SELECT `entry`, `name`, `ai_name`, `script_name`, `faction`, `npc_flags`, `unit_flags`, `gossip_menu_id`, `flags_extra`, `spell_list_id`, `mana_min`, `mana_max`, `spell_id1`, `spell_id2`, `spell_id3` FROM `creature_template` WHERE `entry` IN (7765, 7774, 7775, 7956, 7997, 8612, 11447, 11497, 11498, 14395);
   ```
2. Which worlds carry the rows (`rows`); expected on rows worlds: 33 conditions 777428-777475, 12 texts, 72 EventAI rules, StartScripts set:
   ```sql
   SELECT COUNT(*) AS `conds` FROM `conditions` WHERE `condition_entry` BETWEEN 777428 AND 777475;
   SELECT COUNT(*) AS `texts` FROM `broadcast_text` WHERE `entry` BETWEEN 777439 AND 777450;
   SELECT `creature_id`, COUNT(*) AS `rules` FROM `creature_ai_events` WHERE `creature_id` IN (7774, 7956, 7997, 11447, 11497, 11498) GROUP BY `creature_id`;
   SELECT `entry`, `StartScript` FROM `quest_template` WHERE `entry` IN (2845, 2969);
   SELECT `menu_id`, `id`, `option_text`, `option_broadcast_text`, `action_menu_id`, `condition_id` FROM `gossip_menu_option` WHERE `menu_id` IN (1405, 1801, 1802);
   SELECT `entry`, `text_id`, `script_id` FROM `gossip_menu` WHERE `entry` IN (1405, 1801, 1802);
   ```
3. The G30 condition and the shared gates (the invocation needs type 68 on the rows worlds' core):
   ```sql
   SELECT `condition_entry`, `type`, `value1`, `value2`, `value3`, `value4`, `flags` FROM `conditions` WHERE `condition_entry` IN (85, 738, 999, 1000, 230121, 230126, 230130, 777438, 777451, 777452, 777454, 777458);
   ```
4. The dormant vmangos boss rows (T2, D14): present on C++ worlds, absent on rows worlds:
   ```sql
   SELECT `id`, `creature_id`, `event_type`, `action1_script` FROM `creature_ai_events` WHERE `id` BETWEEN 1144701 AND 1144705 OR `id` BETWEEN 1149701 AND 1149707 OR `id` BETWEEN 1149801 AND 1149804;
   ```
5. The spawns the cards stand on:
   ```sql
   SELECT `guid`, `id`, `map`, `position_x`, `position_y`, `position_z`, `spawntimesecsmin`, `spawntimesecsmax`, `movement_type` FROM `creature` WHERE `guid` IN (50005, 50061, 50082, 50145, 1173150, 1173151, 1173152, 2569561) OR `guid` BETWEEN 50062 AND 50073 OR `id` = 8612;
   SELECT `id`, COUNT(*) FROM `creature` WHERE `id` IN (7765, 7774, 7775, 7956, 7997, 11447, 11497, 11498, 14395) GROUP BY `id`;
   ```
6. The arena events (X1):
   ```sql
   SELECT `entry`, `start_time`, `occurence`, `length`, `description` FROM `game_event` WHERE `entry` IN (35, 36, 37);
   SELECT `guid`, `event` FROM `game_event_creature` WHERE `guid` IN (1173150, 1173151, 1173152, 50061);
   ```
7. The quests and who gives / ends them (Q1-Q4, GR6):
   ```sql
   SELECT `entry`, `Title`, `RequiredRaces`, `SpecialFlags`, `LimitTime`, `PrevQuestId`, `SrcItemId`, `ReqItemId1`, `ReqCreatureOrGOId1`, `ReqCreatureOrGOCount1`, `StartScript` FROM `quest_template` WHERE `entry` IN (2844, 2845, 2969, 3520, 3909, 4041, 4142, 4143);
   SELECT 'start', `id`, `quest` FROM `creature_questrelation` WHERE `id` IN (7765, 7774, 7775, 7956, 8579) UNION ALL SELECT 'end', `id`, `quest` FROM `creature_involvedrelation` WHERE `id` IN (7765, 7774, 7775, 7956, 8579);
   ```
8. The texts the cards read:
   ```sql
   SELECT `entry`, `type`, LEFT(`content_default`, 60) FROM `script_texts` WHERE `entry` BETWEEN -1001116 AND -1001106;
   SELECT `entry`, `chat_type`, LEFT(`male_text`, 50), LEFT(`female_text`, 50) FROM `broadcast_text` WHERE `entry` IN (3370, 4079, 4080, 4081, 4122, 4123, 4124, 4125, 4512, 4719, 4720, 4722, 5285, 9504, 9507, 777439, 777447, 777448, 777450);
   SELECT `ID`, `BroadcastTextID0` FROM `npc_text` WHERE `ID` IN (2039, 2433, 2434);
   SELECT * FROM `npc_gossip` WHERE `npc_guid` = 50145;
   ```
9. Gregan's stock (GR5, T3):
   ```sql
   SELECT `entry`, `item`, `maxcount`, `condition_id` FROM `npc_vendor` WHERE `entry` = 7775;
   ```
10. The door, the key, the Lotus (X3, MU9):
    ```sql
    SELECT `guid`, `id`, `map`, `position_x`, `position_y`, `position_z`, `state`, `spawntimesecsmin` FROM `gameobject` WHERE `guid` = 50029 OR `id` = 176589 LIMIT 5;
    SELECT `entry`, `type`, `name`, `data0`, `data2`, `flags` FROM `gameobject_template` WHERE `entry` IN (143979, 176589);
    SELECT `entry`, `name`, `spellid_1`, `startquest` FROM `item_template` WHERE `entry` IN (9189, 10699, 11141, 12301);
    ```
11. The spells (MU2-MU6, RZ2, RZ3, SK2-SK4, KI13, SH10):
    ```sql
    SELECT `entry`, `name`, `castingTimeIndex`, `rangeIndex`, `powerType`, `manaCost`, `effect1`, `effectImplicitTargetA1`, `attributes` FROM `spell_template` WHERE `entry` IN (8599, 11402, 11428, 11981, 12699, 12747, 15496, 15708, 16033, 21748, 22937, 22948, 25681);
    ```
12. Kindal's spell list (KI20):
    ```sql
    SELECT * FROM `creature_spells` WHERE `entry` = 79560;
    ```
13. Any other script on the module's units or the door (expected none outside the ids above; a hit means rows written elsewhere):
    ```sql
    SELECT `id`, `creature_id`, `event_type` FROM `creature_ai_events` WHERE `creature_id` IN (7765, 7774, 7775, 7956, 7997, 8612, 11447, 11497, 11498, 14395) AND `id` NOT IN (777402, 777403, 777404, 795611, 795612) AND `id` NOT BETWEEN 799711 AND 799753 AND `id` NOT BETWEEN 1144701 AND 1144719 AND `id` NOT BETWEEN 1149701 AND 1149716 AND `id` NOT BETWEEN 1149801 AND 1149817;
    SELECT `id`, `command` FROM `gameobject_scripts` WHERE `id` = 50029;
    SELECT `id`, `command` FROM `event_scripts` WHERE `id` IN (2845, 2969);
    ```
14. The log read (W1, G30): in each world's last startup log, the module line (`ldr:17` or `ldr:21`) and any console error naming
    condition 777452 or type 68 (a core without G30 refuses it: the invocation then never fires on that rows world).

## 7. Notes for the first runs (guesses, said)

- A rows world needs the d6 core with G30 (`rows` header, `g30`); point 6.14 tells which. On a core without it the three invocation
  rules' teleport is refused and MU6 / RZ4 / SK5 are red for that reason (premise: "nelze posoudit", not a rows defect).
- The arena boss that cannot reach One on the stands may evade (phase 0) and bring him sooner than 5 s (b307m's calibration risk); such
  a run is "nelze posoudit".
- `.modify hp` on a boss sets his max as well: push Mushgog with `.damage` only, else his percent stays 100 and Enrage never comes.
- Mushgog's Roots on One pins him; the Enrage push waits for a Roots to have landed (a non-triggered Enrage during a refused cast is
  lost under both: FE2 item 5).
- Shay's bell has a 60 s cooldown (item 9189): fe-shay rings once.
- Kindal's sprites are faction 534 until they run; the door click needs the key in the bag (2969's source item arrives with the
  accept). Memory: key-locked objects need the key, `.additem 12301` as FALLBACK.
- 5285 after "Away" is said where One is not: return at l+1 so the line is heard (say range 40 yd), or read it in the server's chat
  log if One misses it.
- Shay and Kindal respawn in 300-360 s and 30 s; every card's Setup `.respawn`s near the unit so the cards follow each other.
- The Shay and Kindal quests are Alliance only (races 589): One must be Alliance.

## 8. Coverage check (Opus, 2026-11-02)

Board task FE1. An independent inventory of the module (eight registered names, 1044 lines) against `sql/base`: every entry naming one
of the eight scripts, the units they touch (Rockbiter 7765, Griniblix 14395), the door, the Lotus, the five quests they read (2844,
2845, 2969, 3520, 3909) and Gregan's own quests; against the d6 rows at 15c05c6ce (all eight names).

### 8.1 Every row to its card

Read by a card: W2, W3, GR1-GR5, SC1-SC4, SH1, SH3-SH5, SH7-SH15, SH17-SH19, MU1-MU7, RZ1-RZ5, SK1-SK6, KI1-KI4, KI6, KI8-KI11,
KI15, KI16, Q1-Q4, T1, T3, X1-X3.
No card (M, each with its reason): W1, GR6, SH2, SH6, SH20, MU8, RZ6, SK7, KI13, KI14, KI20, T2; E: SH16, MU9, KI7 (an eyes shot only),
KI17; U: SH21, KI5, KI12, KI18, KI19.

### 8.2 Rows defects and module defects

Rows defects (d6 / the rows wip; make the rows identical to the C++):
- D19 (medium): 777508 fails 2969 at once when Kindal is lost; the C++ keeps it incomplete (only her death fails it). Add 738 to the
  FAIL_QUEST step, as 777426 has for Shay. fe-kindal-lost Away reads it.
- D3 (low): a bell while Shay still follows does not restart the 60 s wander timer.
- D6 (low): after the bell she follows the bell-ringer, not the leader.
- D9 (low): a floor attacker picked by the invocation puts it to sleep for 5-10 s (the phase step lacks 777452).
- D11 (low): Enrage at 19 % instead of below 20 %.
- D18 (low): six dead sprites fail the group's quest; the C++ fails the leader's only.
- D21 (low): the sprites' Mana Burn has no mana-victim check.
- D10 (cosmetic): the invocation's 25681 visual is missing.
- Stated and accepted in the rows header (none in play): D1, D2, D4, D5, D7, D8, D12, D13 (follows the module), D14, D15, D16, D20.

Module defects, the **FE2 list** (a fix on a branch off fork/1181dev):
1. `fe:495` with `fe:557-563`: Skarr's `SPELL_KNOCKDOWN = 16033` is Chain Lightning, not Knockdown (11428, the template's spell 2).
   Skarr has no mana, so it is refused every update and Skarr never knocks anyone down. Medium (a lost ability). The rows copy the
   outcome (no rule, 701c92a4d). Fix: 11428 in both; SK4 and fe-skarr's forbid flip to a read.
2. `fe:145`: the bell's recall check `pWho->IsWithinDistInMap(pWho, INTERACTION_DISTANCE)` compares the player with himself (always
   true), so the line comes on her next line-of-sight tick at any distance. Low. The rows do not copy it (the line at once, D2).
   Measured consequence (9.5 R3, no new item): the tick needs a relocation in her sight. With One standing after the bell, her own 30 s
   wander walk brought the line, 1 s into the walk; said while she was paused, the line set the timer to 60 s again, so one bell rung
   before the first wander gave two wanders (a+28 and L+60).
3. `fe:880-898` with `fe:676-677`: `SpriteSaved` has no `m_eventStarted` guard, and the counters live on across a respawn (they are
   reset only in `BeginEvent`). A sprite reaching its end point after the success adds to the idle, respawned Kindal and calls
   `SetFollowComplete(true)`: the next accept's escort ends within 0.3 s. Low-medium. The rows do not copy it (777454 guard, D22).
4. `fe:946-951`: `QuestAccept` ignores `StartFollow`'s refusal (in combat `fol:316`, already following `fol:322`): 4079 is said again
   and `BeginEvent` shuts the door, zeroes the counters and resets every sprite in the cage mid-run (or, in combat, the escort never
   starts while the sprites are armed). Low (a second member's accept or an accept in a fight). The rows do not copy it (777454, D17).
5. `fe:373-377`: Enrage is a non-triggered cast and `m_bEnrage` is set even when the cast is refused (under Roots' GCD, silenced),
   so the Enrage is lost for the fight. Low. The rows copy it (event type 2 once, no repeat).
6. `fe:819-826`: a sprite at its end point whose Kindal is not found (dead, despawned) is not despawned and stands at the end point
   until its own respawn. Low. The rows despawn it either way (`rows:289`).
7. `fe:702-703`: 5285 "We've run out of time" is said on every non-death failure, a distance abort included. Cosmetic. The rows copy it
   (`rows:371`).
8. `fe:283`: `SPELL_INVOCATION` 26446 is never used (the invocation sends 25681). Cosmetic.
9. `fe:20`: the header names only quest 3520 and Gregan; `fe:527-531` is misindented. Cosmetic.

Not module defects, said: `SpriteDied` keeps counting after the failure (`fe:906-918`, harmless: the escort is over); Mushgog's Spore
Cloud on a random attacker is re-armed only on CAST_OK and retried every update otherwise (`fe:348-355`, as written); Kindal's failure
by sprites despawns her with her spawn's 30 s respawn, not 10 s (`fe:917`, `EndEvent` runs only after a success: as the rows do).

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`), the ten questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | every yell `mn 1 mx 1`; every spell read has a forbid before its window; the Lotus is not read; quest states read as numbers (1 / nil / -1); the sprite count `mn 6`; Kindal's return needs `gone` then `seen` |
| 2. GM-set vs played | played: the clicks, options, accepts, the bell, the key on the door, the walks, the pulls. GM-set: quest prerequisites, items, the event start, `.respawn`, the summons (Rockbiter, the spirit), the health pushes, the sprite and NPC kills (FALLBACK marked) |
| 3. places a player cannot reach | the stands and the arena floor are walkable; the cage is open ground; `.go xyz` only to open ground 150 yd off |
| 4. which world | W2 in every Setup (at Shay for Gregan and the spirit), W3 recorded; the header names each card's C++ and rows run |
| 5. shortcut kills | the bosses are killed only in Out; the sprites by `.die` only in fe-kindal-lost (the point of KI10 / KI11); Shay and Kindal die only in their Death steps |
| 6. anchored windows | `a`, `w`, `b`, `r`, `l`, `g`, `g1`, `h`, `o`, `k`, `d`, each set by the act and ending inside its step |
| 7. scaled | nothing scaled; the 900 / 910 s, 360 s and the 7 h boss respawn are not waited on |
| 8. what the card does not see | the U rows (section 3); the E rows; the group rows SH6, SH20, D6, D18 |
| 9. console errors | FERR from Setup in every card; 6.14 for G30 |
| 10. staleness | `depends` = the module, `rows:Feralas`, `trt:crates/trt/` |

## Mechanic count

86 rows: M 77, E 4 (SH16, MU9, KI7, KI17), U 5 (SH21, KI5, KI12, KI18, KI19) (W1-W3, GR1-GR6, SC1-SC4, SH1-SH21, MU1-MU9, RZ1-RZ6,
SK1-SK7, KI1-KI20, Q1-Q4, T1-T3, X1-X3). 65 M read by a card, 12 M with no card (W1, GR6, SH2, SH6, SH20, MU8, RZ6, SK7, KI13,
KI14, KI20, T2). D: 22 (D1-D22; rows defects D3, D6, D9, D10, D11, D18, D19, D21; rows right, module wrong D17, D22; none D1, D2,
D4, D5, D7, D8, D12, D13, D14, D15, D16, D20). FE2: 9 items. Rows: all eight names in d6 `sql/d6/feralas_as_rows.sql` (a G30 core).
Cards: 10, none built; old cards: 10 rewritten, 10 `c` twins removed, retired by `fe_cards.py`.

## 9. Notes

### 9.1 What was built (FE1 box 2, build half; the Opus review follows)

`fe_cards.py` (a `--check` switch; modelled on `Azshara/az_cards.py`) writes the ten cards below; it retires the 20 old folders and keeps
`MAP.tsv` and `INDEX.md` in step. The cards are CRLF, `lint-cards test-cases/Feralas` is clean (10 cards, 0 errors) and every card's
`play --dry` says ok. NOT RUN on any world: every window below is derived from the C++ (`feralas.cpp`) and from the calibrations the 20
old cards left (their run ids, 2026-10-24 .. 25), and is to be calibrated on the first lab run. Group folders follow section 5: seven
cards in `_events`, the three arena bosses in `Mushgog`, `Razza`, `Skarr`. Quest availability is the `[setup]` section (2844 rewarded and
2845 absent for the Shay cards, 2969 / 3520 absent for Kindal / the spirit).

| Card | Steps | expect | premise | forbid | forbid_err | eyes | Expected reds on a rows world |
|---|---|---|---|---|---|---|---|
| fe-gregan | 4 (Setup, No quest, Quest, Out) | 8 | 6 | 1 | 4 | 0 | none |
| fe-screecher | 4 (Setup, No quest, Quest, Out) | 8 | 5 | 0 | 4 | 0 | none |
| fe-shay | 7 (Setup, Accept, Wander, No second wander, Bell, Again, Out) | 11 | 7 | 2 | 7 | 0 | none |
| fe-shay-rockbiter | 4 (Setup, Accept, Rockbiter, Out) | 7 | 4 | 0 | 4 | 0 | none |
| fe-shay-lost | 8 (Setup, Accept, Lost, Respawn, Accept again, Early bell, Death, Out) | 13 | 9 | 2 | 8 | 0 | Early bell, 2 clauses (D3: the forbid a+27..a+52 and the expect a+66..a+90) |
| fe-mushgog | 4 (Setup, Pull and second pull, Enrage, Out) | 9 | 11 | 7 | 4 | 3 | D10 (the 25681 expect) and D11 (the Enrage at h) |
| fe-razza | 3 (Setup, Pull and second pull, Out) | 6 | 8 | 5 | 3 | 2 | D10 |
| fe-skarr | 3 (Setup, Pull and second pull, Out) | 6 | 8 | 7 | 3 | 2 | D10 |
| fe-kindal-saved | 5 (Setup, Accept, Door, Saved, Out) | 14 | 9 | 0 | 5 | 1 | none |
| fe-kindal-lost | 11 (Setup, Accept, Door, Lost, Respawn, Away, Respawn again, Abandon, Respawn once more, Death, Out) | 19 | 13 | 1 | 11 | 1 | Away: `qlog ... done=nil` (D19) |

On a C++ world (i1 / i2 / w2) every clause is expected green: the C++ side is judged strictly. A rows run is green except the reds in the
last column; a premise that fails is "nelze posoudit". W2 reads the class substring `npc_shay_leafrunnerAI`, `npc_kindal_moonweaverAI`,
`npc_captured_sprite_darterAI`, `MushgogAI`, `TheRazzaAI`, `SkarrTheUnbreakableAI` (the struct names of `feralas.cpp`; section 1.4's
`boss_mushgogAI` was a placeholder) against `CreatureEventAI`; W3 (`AIName: `) is recorded, not asserted.

**the lab’s answers (the port notes), applied.** (1) The rows are on i3 / w1 only; the C++ module is on i1 / i2 / w2. (2) The
conditions are 31, not 33, and the EventAI rules 69, not 72 (3 + 2 + 43 + 9 + 6 + 6 across the six units): wherever section 1 or 8 says
33 / 72 it is superseded; no card quotes the totals. (3) Condition 777452 is type 68 (G30) on i3 / w1 only: the arena cards' D9 / D10 reads need a
d6 core with G30 on the rows world. (4) The C++ world's startup line is `[mod-zone-feralas] Feralas's scripts registered from the module` plus
`Loaded dynamic module mod-zone-feralas` (no `ldr:` token): W1 stays a log read for the lab, not a card clause. (5) No creature 8612 is spawned on
any world: fe-screecher puts the spirit at One's feet (`.npc summon 8612`, FALLBACK, marked). (6) 230 reports no gameobject guid 50029 on any world
while `gameobject_scripts` 50029 exists on i3 / w1: see 9.2 point 5. (7) game_event 35 / 36 / 37 start one hour later on w1 than on the other
worlds: the arena Setups no longer start or stop an event (refused under the lease, 9.4 F1); each card plays in its own event's hours. Other facts used: Shay's template
faction is 80 (the SHEET said 79; fe-shay forbids 80 while she follows, fe-shay-lost expects 80 at her respawn); Kindal's template faction is 124
(KI2 still expects 231 while she follows, see 9.2); the dormant vmangos boss rows (16) are on C++ worlds only; Skarr's spells are 15496 / 11428 /
13737 (see 9.2 point 12); sprites and Kindal respawn in 30 s (the Respawn steps `.respawn` at her spot and wait for her); `ai_name` is '' on C++
worlds and EventAI on rows worlds for 7774 / 7956 / 7997 / 11447 / 11497 / 11498; `gossip_menu_id` 1802 on 7775 and 1405 on 8612 exist on rows
worlds only (the C++ hello replaces them, section 1.12).

### 9.2 Open points, guesses, unbuilt items

Guesses (said, to be settled on the first run):
1. **The wire line of the invocation's visual 25681** (D10): `spell 25681 by <boss>` or `start 25681 by <boss>` within 3 s of the pull. If
   `SendSpellGo` writes another shape, the clause is red on the C++ world too (a card defect, not a module one).
2. **The bell's line window** (SH11, D2): the C++ says the line on her next line-of-sight tick, in the old runs 24-28 s after the bell's hit, so
   the window runs from the ring to the heard line (up to 45 s) and holds both worlds.
3. **fe-shay-lost Early bell** (D3): the bell goes at a+4, One walks in 2 s pulses until the recall line (or a+26). If the line is not heard
   before a+27 the clause is a premise failure ("nelze posoudit"), not red; the forbid window a+27..a+52 and the expect a+66..a+90 are derived
   from the 30 s accept timer and the 60 s reset.
4. **The door**: One walks to (-4531.3, 806.4) with `walk_to` (the navmesh) and, if the `.gps` read says more than 5.5 yd from the door, `.go xyz`
   puts him there (FALLBACK marked). The click is `{ click = { object = 50029 } }`; if the lock refuses it, `{ use = { object = 50029 } }` is the GM verb.
5. **Gameobject 50029**: 230 reports none on any world (very likely a `LIMIT 5` artifact of section 6.10.1: the base sql has it and the old
   b307k1c / b307k2c clicked it and passed). 230 is asked to rerun 10.1 without `LIMIT`; if 50029 really is absent, the Door steps of both Kindal
   cards are unbuildable as written (they would need another anchor: `.gobject near` for template 143979).
6. **fe-screecher** uses the `.npc summon 8612` FALLBACK for both spirits (no spawn exists); the played route (walk Shay 616 yd, use 10699 on a
   Screecher corpse) is not built.
7. **`.god on` in the arena**: SHEET 5.1 said no `.god`; the old b307 cards kept it and passed (a god cannot die, the bosses still see a player
   with `.gm visible on`).
8. **Pull and second pull are one step** (SHEET 5 listed two): the second invocation is armed only when the first teleport lands and fires 5-10 s
   later, so the hop back to the stand must be inside the pull's own timeline; windows of both marks run to g+19.7.
9. **KI10's `gone 7997`** in k1+8..k1+13 cannot tell a killed sprite from a saved one that reached its end point in the same window; a saved one
   makes it green. The sprite kills are a GM loop (`.go creature` + `.die` over 50062-50073); the quest fails on the sixth death, the lost line is 4081.
10. **The 5285 line** is heard only in say range: the Away step (a 121 yd hop, 1.5 s, back) reads D19 and `gone 7956`; the Abandon step (the leader
    leaves the quest next to her) reads the line. Kindal's faction while she follows (KI2) is expected 231 on both worlds from the SHEET; if the
    `.npc info` reply shows another number on a C++ world, the SHEET row is wrong, not the module.
11. **Distances**: Shay's lost hop is 144 yd (`.go xyz -2971.3 2721.2 52.5`, not the SHEET's 150) and Kindal's 121 yd (`-4589.5 914.7 61.1`): both
    inside the 250 yd the map updates, over the 100 yd of the lost check. The wander band 20-45 yd can be missed when the random point is
    unreachable (the old i3 run: 3 yd at 6 s).
12. **Skarr's spells**: 230 lists 15496 / 11428 / 13737 for Skarr; the card reads Cleave 15496 and Mortal Strike 15708 per SHEET 1.8 (as the old
    b307u did). If 15708 is not what the module casts, SK3's two windows are red on the C++ world.
13. **Window ends**: a lua read is followed by a wait of at least 0.5 s before its window's end mark; chat forbids sit beside `.gps` replies so the
    silence is read.

Unbuilt (one player cannot do them, or nothing observable): D6 (the bell-ringer vs the leader), D9 (an invocation victim on the floor), D18 (group
vs leader on a fail), D21 (a sprite's Mana Burn on a no-mana victim), KI13, KI18, KI19, SH6, SH16, SH20, KI5, KI12, KI14, KI17, KI20, MU8, MU9,
RZ6, SK7, D12. SHEET 8.1 stays the row-to-card list; the cards above close every row that section marks measurable except these.

### 9.3 Opus review (FE1 box 2, review half, 2026-11-02)

The ten cards were read cold against `feralas.cpp` (fork/1181dev), `sql/d6/feralas_as_rows.sql` (15c05c6ce), the core (CreatureEventAI,
FollowerAI, Spell.cpp, Player.cpp, Commands.cpp), trt's wire formats and the lab’s answers. The fixes are in `fe_cards.py`; the cards are
regenerated. This section supersedes 1.11, 8.2, 9.1 and 9.2 where they disagree.

Findings and their fixes:
- **F1, D11 is no defect.** CreatureEventAI's EVENT_T_HP compares the integer percent `(health * 100) / max`, so the rows' HP 19..0 (1144714,
  `rows:150`) fires at 19.5 % exactly as the C++'s `GetHealthPercent() < 20.0f` (`fe:373`); the two differ only in the 500 ms tick. Fix:
  MU5's Enrage expect at 19.5 % is quoted green on both worlds, the step text and fe-mushgog's header no longer name D11 as a red. D11 in
  1.11, 8.2 and 9.1 reads "none" (timing grain only).
- **F2, GM on in the middle of the Mushgog fight.** The Enrage step said `.gm on` before its pushes. `Player::SetGameMaster(true)` sets the
  threat references offline and stops One's combat: Mushgog would evade and reset to full health, and the Roots `wait_for`s would time out.
  Fix: the Enrage step stays GM off (One is god; `.damage` needs no GM mode). In the arena Out step the kill also runs with GM off, and
  `.gm on` comes after it.
- **F3, D9 can be shown by one player.** The rows' invocation sets phase 1 whether the teleport's condition held, so a try refused with One on
  the floor keeps them quiet for 5-10 s. EventAI timers do not run while their phase is masked. The C++ asks again on every update. Fix: a
  **Floor wait** step in all three arena cards:
  - One stays on the floor 12 s after the second pull (stamped trtP2 from his own client), then hops up to the stand;
  - expect `=boss` in u+1..u+2: green on C++; red on rows until the phase step carries 777452, unless the two 5-10 s draws sum to under
    about 12 s (about 1 run in 20).
- **F4, the second-pull windows were unsafe on a C++ world.** The hop came after five polls and a shot (g1 ≈ g+3.5..4.5), and the earliest C++
  second pull is g+6. So the forbid g1+1..g1+3.5 could catch it, and the expect g1+3.5..g1+11 could start after it. Fix: the hop comes right
  after the polls (the "pulled" shot and its eyes are gone; "again" stays). The forbid is g1+1..g6 (g+5.5), the expect g6..g+14.5 (C++
  g+6..g+11.3, rows g+7..g+13.5).
- **F5, the D3 expect missed early recall lines.** fe-shay-lost's Early bell expected the wander in a+66..a+90. The C++ wanders 60 s after the
  recall line L, which can come as early as a+4. Fix: the expect is anchored on the line itself (`anchor_on = "Shay Leafrunner says:"`, after
  eb, L+57..L+66). The header's numbers now match the code (forbid a+27..a+52), and the bell is at a+3, not a+4.
- **F6, D10's wire line settled (9.2 guess 1).** `Unit::SendSpellGo(target, 25681)` sends an SMSG_SPELL_GO with One as the hit target, which
  the wire writes as `spell 25681 by <boss> hit on ...`. The expect stands; its quote no longer says "guess".
- **F7, D21 can be shown by one player.** One is a warrior (rage). A creature's power burn on a no-mana target is not refused, because
  Spell.cpp's CheckCast checks the power type only for a player caster and EffectPowerBurn just does nothing. So the rows' 799745 shows on the
  wire; 1.11's "the spell fails on a no-mana target" was wrong. Fix: a **Sprite fight** step in fe-kindal-lost (after Death):
  - One, GM off, hits a caged sprite with `.damage 1` and lets it fight him for 13 s;
  - premises: the sprite is selected, and `attack start by 7997 on` (or `melee by 7997 on`) shows;
  - forbid `11981 by 7997`: green on C++ (`fe:834`, mana victims only), red on rows. KI13 is now measured.
- **F8, gameobject 50029 resolved (9.2 guess 5).** the lab’s 10.1b: the Cage Door 143979 at (-4533.17, 808.743, 60.2918), state 1, 900 s, on all
  five worlds. The earlier "none" was a LIMIT 5 artifact. The Door steps stand; the card text says so (DOOR_GO_TXT).
- **F9, both states in every header.** ROWS_PENDING (after the az_cards.py convention) names the clauses that are red on a rows world before
  the rows fix (D3, D9, D10, D19, D21) and the five fixes that turn them green. Each D clause's quote starts "Dn: red on a rows world until the
  rows fix, green on a C++ world", and each card's line says C++ / rows-before / rows-after.
- **F10, `.quest remove` once.** `.quest add` over a quest already held makes a second log slot (Azshara 9.4 R3). Fix: `quest_clear`, an
  until that says `.quest remove N` every 2 s until trtq shows the quest absent, at all 13 remove sites.
- **F11, accept premises.** The second, third and fourth Kindal accepts set their `ka` mark 0.5 s after the AcceptQuest press, and her line's
  premise ran to that mark. Fix: 1.5 s, with the following wait shortened to keep the timing.

The 9.2 guesses, settled:
- 1 (D10's wire line): F6.
- 2 (the 45 s bell window): code. The C++ says the line in MoveInLineOfSight, which a moving player or her own run back triggers. The pulses
  and the walk come before the wait, so 45 s is a ceiling, not an estimate.
- 3 (Early bell): F5.
- 4 (the door): F8; `{ use = ... }` stays the marked fallback.
- 5 (50029): F8.
- 6 (`.npc summon 8612`): a FALLBACK by necessity, since no 8612 is spawned on any world (230 point 5).
- 8 (pull and second pull as one step): code. The next try is 5-10 s from the first teleport, so they share one timeline; the windows now hang
  on g / g6 (F4) and the Floor wait on trtP2.
- 10 (KI2's faction): 231 on both worlds. The C++ does `StartFollow(pPlayer, FACTION_ESCORTEE_KINDAL = 231)` (`fe:630`, `fe:950`); the rows'
  start script sets faction 231 (`rows:464`). The template's 124 is her faction before the accept.
- 11 (the hops): code. The lost check is 100 yd (FollowerAI). 144 yd (Shay) and 121 yd (Kindal) are over it and well inside the loaded grid
  around One; Shay's spot is the old b305s9c's, which passed.
- 12 (SK3): 15708. The C++'s SPELL_MORTAL_STRIKE is 15708 (`fe:494`) and the rows' 1149812 casts 15708 (`rows:247`). the lab’s 15496 / 11428 /
  13737 are creature_template spell_id1-3, which a ScriptedAI never reads.

Open for the first runs:
- The Floor wait (D9) is a timing read. On a rows world it is green about 1 run in 20, so a single green rows run there is not proof that D9 is
  fixed. On a C++ world it rests on the pull coming within a second of the hop.
- The Sprite fight rests on a `.damage 1` making the caged sprite (template faction 534) fight One. If the `attack start` premise fails, the
  step is nelze posoudit; the fallback is a run-out sprite after the door.
- The arena's `teleport: snapped to` reads take every server teleport, the GM hops included. The forbid starts at g1+1, so the hop's own snap
  (if trt logs one) lies before it.
- D6 and D18 need a second player and stay unbuilt. KI18, KI19, SH6, SH16, SH20, KI5, KI12, KI14, KI17, KI20, MU8, MU9, RZ6, SK7 and D12 stay as
  9.2 lists them.

Clauses per card after the review (steps; expect / forbid / premise / forbid_err / eyes):

| card | steps | expect | forbid | premise | forbid_err | eyes |
|---|---|---|---|---|---|---|
| fe-gregan | 4 | 8 | 1 | 6 | 4 | 0 |
| fe-screecher | 4 | 8 | 0 | 5 | 4 | 0 |
| fe-shay | 7 | 11 | 2 | 7 | 7 | 0 |
| fe-shay-rockbiter | 4 | 7 | 0 | 4 | 4 | 0 |
| fe-shay-lost | 8 | 13 | 2 | 9 | 8 | 0 |
| fe-kindal-saved | 5 | 14 | 0 | 9 | 5 | 1 |
| fe-kindal-lost | 12 | 19 | 2 | 15 | 12 | 1 |
| fe-mushgog | 5 | 10 | 7 | 13 | 5 | 2 |
| fe-razza | 4 | 7 | 5 | 10 | 4 | 1 |
| fe-skarr | 4 | 7 | 7 | 10 | 4 | 1 |

Expected reds per mode:

| card | C++ world | rows world, before the rows fix | rows world, after |
|---|---|---|---|
| fe-gregan, fe-screecher, fe-shay, fe-shay-rockbiter, fe-kindal-saved | none | none | none |
| fe-shay-lost | none | Early bell: the D3 forbid (a+27..a+52) and the D3 expect (L+57..L+66) | none |
| fe-kindal-lost | none | Away: D19 (`done=nil`); Sprite fight: D21 (no Mana Burn) | none |
| fe-mushgog, fe-razza, fe-skarr | none | Pull: D10 (25681); Floor wait: D9 | none |

### 9.4 Round 1 on the C++ worlds (i1 / i2, 2026-11-02), the failures

Rule: measure the C++ first, then make the rows identical. Classes: (a) card defect, (b) the C++ does otherwise than the card expected
(the card follows the C++), (c) module defect (FE2). Rejudges: `rejudge_a_new_card_over_a_recorded_run` over the recorded run.

- **F1, fe-mushgog / fe-razza / fe-skarr refused at load (a).** The Setups said `.event stop` / `.event start`, refused under any lease
  (`lease.rs` WORLD_WIDE_CHAT). game_event 35 / 36 / 37 (`sql/base`) start 2010-03-24 17:00, 2010-03-25 00:00 and 07:00, each 420 min of every
  1260: exactly one boss is up at any hour. Server-clock minutes since 2010-03-24 17:00, modulo 1260: 0-419 Mushgog, 420-839 Skarr,
  840-1259 The Razza; w1 runs one hour later. Fix: no `.event` line in any card. The Setup hops to the boss's floor and waits for
  `seen <entry>` (12 s). Outside the hours the card stops there, and the stop names the hours. A `.respawn` at the floor raises a boss an
  earlier run left dead; it is a no-op on a living one. The Out step `.respawn`s the corpse (`hp+` / `seen`), because his own respawn is 25200 s,
  the rest of the event. Rejudge: none, the cards never played. **The lab proves it**, each card inside its hours. The sweep: no Feralas
  card says `.event`, `.server`, `.reload`, `.module` or any other WORLD_WIDE_CHAT word. The chat words in use are go, gm, god, gps, npc,
  quest, additem, levelup, damage, die, modify and respawn. Rows: nothing changes (the events are base data on both worlds).
- **F2, fe-shay Again (a).** SH12 got 0 in r55..r66. The bell's line came at 17:02:59.9 and the wander at 17:03:59.9, exactly L+60 (the C++
  sets the wander timer to 60 s at the recall line, `fe:147-148`). trtBL, though, was stamped when the card's poll heard the line
  (17:03:13), so r55 fell after the wander. Fix: a chat frame stamps trtBL when the client gets her first say after the bell (BELL_CLOCK);
  the heard moment is only the fallback. The window stays r55..r66. Rejudge: a scratch copy with the window at `s5+31.46` (= L+55) for
  11 s gives Again **green** (the emote 36 s after s5). The live clock **needs the lab**. Rows: match. 777402 is frozen in phase 2
  (CreatureEventAI does not decrement a timer outside its phase) and the bell's 777403 sets phase 1 with the line at once, so the rows also
  wander at L+60. No change to `feralas_as_rows.sql`.
- **F3, fe-kindal-saved Door (a).** The key's lock is a 5 s cast (3366): `start 3366` came at o+0.1 and `go~ 143979 state 1 -> 0` at o+5.0 (both
  Kindal runs). KI4's 3 s was short. KI6's `move 7997` passed only because it fell inside its o..o+6. The shot faced Kindal, whose back filled
  02-freed.png. Fix: KI4 in o..o+9. KI6 is anchored on the opening, `move 7997` within 4 s. For the shot, a sprite is selected, faced and
  zoomed out (CameraZoomOut 10) before it is taken. Rejudge: KI4 and KI6 **green** on i2-20261102-165819 and on -171023. The eyes shot
  **needs the lab**. Rows: match (the door opens at the cast's end on both; the sprites run from the door's use, D15).
- **F4, fe-kindal-lost (a).** The Lost step ran under `.gm on`. A GM sees the dead and the despawned (`Creature::IsVisibleInGridForPlayer`),
  so the wire wrote no `gone 7997` (KI10). Six `.die` at 17:15:11-17:15:23 did fail 2969 ("Freedom for All Creatures failed." 17:15:23.0),
  but Kindal was fighting a Grimtotem (7726, not in CAMP) about 50 yd off. Her 4081 is a say (40 yd), so "making it" was never heard (KI11).
  Because the loop ended on that line, kl was never set. The Respawn premise and KI15 read `seen 7956`, which a GM never gets for a
  respawn: KI15's respawn came as `hp+ 7956 2179/2179` at d+10.1. Fixes:
  - The Lost step runs GM off (god on).
  - From the sixth kill on, each kill round hops One to Kindal (`.go creature 50005`) before the `.die`.
  - The loop ends on the line or 8 kills.
  - "making it" and `gone 7956` read k0..kz, where kz is 10 s after the loop.
  - The Door step drops its shot so the kills start while the sprites run.
  - The Respawn premise is a Lua read of a living Kindal (`kback ... alive`).
  - KI15 takes `hp+ 7956` or `seen 7956 hp` in d+8..d+16.

  Rejudge: Door and Death **green**. The Lost step (KI10, KI11) and the Respawn premise are new actions and **need the lab**.
  Rows, from the C++: the sixth counted death fails the leader's quest and says 4081 to him (`fe:906-918`). Kindal then despawns only on
  the follower's 300 ms tick **out of combat** (`fol:211-218`: `!GetVictim()`), with a respawn of 10 s (`fe:693-698`). The rows' 777506 despawns
  her at once (`rows:426`), in combat too. This is **D23 (new, code read, unmeasured)**: the rows should wait for her combat to end. That is a
  change to `feralas_as_rows.sql` 777506 step 6 (for example the despawn in an out-of-combat event of phase "over"), or D23 is accepted as
  timing grain. The card's k0..kz window holds both. KI15's 10 s respawn matches (795612, `rows:212`, `rows:345`).
- **F5, fe-screecher Quest aborted (a).** The second `.npc summon 8612` put the spirit on the first one's spot (-3551.3 2306.0, both `seen`
  there). trt's click by name and TargetByName take the nearest of the name, and on a tie they took the first spirit, unselectable since
  its talk ("pre sel=nil", then "no service"). Fix: One walks 6 yd east (walk_to -3545.3 2306.0) before the second summon, so the new spirit
  is the nearest. Rejudge: the step never played; **the lab proves it**. Rows: match (`fe:66`, 777480 flag 33554432, the same unselectable).
- **F6, fe-shay-lost Early bell (a).** "bell=no item" at 17:26:01. The Respawn step's `.quest remove 2845` destroyed Shay's Bell 9189, because
  `Player::RemoveQuestAtSlot` destroys a quest's quest-bound ReqItems. No `.additem` followed before the second accept. Fix: `.additem 9189`
  (FALLBACK) after the remove. Rejudge: the step's premise stays nelze posoudit on the recorded run; **needs the lab**. Rows: core
  behaviour, the same on both worlds. D3 is unchanged.

FE2: no additions, since no failure was a module defect. D23 is a rows difference (the rows despawn sooner), not a module one.
fe-gregan and fe-shay-rockbiter: their cards are byte-identical after the regeneration.

### 9.5 Round 2 on the C++ worlds (i1 / i2, 2026-11-02), the failures

Same rule and classes as 9.4. Every cause below is read from the run's logs; the times are the judge's (local). Rejudges:
`rejudge_a_new_card_over_a_recorded_run` with the regenerated card over the recorded run; where a clause hangs on a new mark, a scratch copy
points it at an existing one. A fix that changes actions **needs the lab**. Two hollow greens came to light: a Lua `MoveForwardStart` moves
nobody in benilla (it is bound to the keys), so fe-kindal-saved's and fe-kindal-lost's accept walk never walked (round 2's kfollow read
`one at -4481.819824`, her spawn, and `d=0`), and the same pulses in fe-shay-lost never walked either. fe-shay's own accept walk has the same
hole; the card is green and stays byte-identical (noted only).

- **R1, fe-kindal-saved Saved (a).** i2-20261102-175926: five sprites were saved (`gone 7997` 18:04:04.9-18:04:07.4); then Grimtotems outside
  CAMP fought the running sprites (faction 10, `fe:734-744`), from 18:03:56.991 `attack start by 7726 on 7997 [...c364]`. The attackers are
  spawns 50020 (c364), 50036 (c374), 50015 (c35f), 50018 (c362) and 50048 (c380), at their `seen` spots of 18:01:47 within about 40 yd of the
  sprites' paths: 15 attacks against 4 in round 1. Six or more sprites died: "No! The faerie dragons aren't making it" and "Freedom for All
  Creatures failed." at 18:04:59.796, lua `done=-1` at 18:05:15. Kindal was `gone` at 18:05:01.9 (the failure path) and `seen` again at
  18:05:29.0, her spawn's 30 s respawn, not the success's 10 s: KI9's `seen` window was right to stay empty. Round 1 (-165819) had 4 attacks and
  passed by luck. Fix: the camp clear also takes CAMP_PATH = 50015, 50018, 50020, 50036, 50038, 50048, 50050 (every Grimtotem within about
  40 yd of a path; 50038 and 50050 by distance, not seen attacking), its loop 4 x 19 + 12 ticks; the accept walks for real (walk_to
  -4493.7 842.2, a point of her round-2 follow, 20 yd from her spot). Est 230 -> 245. Rejudge: the new card over -165819 is **green** (Door
  only waits for its eyes); over -175926 Saved stays red, its recording having the old camp, so the path clear **needs the lab**, as does the
  walk (kfollow). Rows: match: the Grimtotems and the sprites' faction 10 are the world's on both, `rows:373-412` run the same paths.
- **R2, fe-kindal-lost Lost (a).** i2-20261102-180915: the outcomes were not swapped and nothing carried over (FE2 item 3 does not apply).
  The door opened at 18:13:27.0; the kill loop (2-3 s a spawn, ending kills=8 skips=11) killed only three by 18:13:38.8 (c390 33.17, c392
  34.7, c398 38.8), while six other sprites reached their end points (`gone` c391, c399, c394, c393, c38f at 40.3-42.6, c397 at 46.63; the
  wire's `gone` lags the server by about 2 s). "We've done it!" at 18:13:44.662 matches the sixth save, so the counters started at 0
  (`BeginEvent` zeroes them at the accept, `fe:849-878`); lua `done=1` at 18:14:17. Fix: the card no longer uses the key. A Cage step walks
  to the door (Kindal follows, `hp2` guard) and the six sprites are killed in the shut cage by the same kill loop. The deaths count from the
  accept on, both worlds: the C++ arms every sprite within 40 yd of the door in `BeginEvent` at the accept (`m_uiKindalGUID`, `m_eventStarted`;
  `JustDied` -> `SpriteDied`, `fe:759-771`, `fe:900-918`); the rows' 799746 counts under 777454, "while the escort runs" (`rows:210`). A shut
  door also keeps the C++ sprites from running with no escort after the failure (FE2 item 3). KI4 / KI6 / X3 are fe-kindal-saved's alone
  (rows KI4, KI6 updated). Est 540 -> 590. Rejudge over -180915: Cage **green**, every step after Lost green as before; Lost stays red on
  the recording (the door was opened there), so it **needs the lab**. Rows: match, no change to `feralas_as_rows.sql`.
- **R3, fe-shay-lost Early bell (a; the C++ consequence goes to FE2 item 2).** i1-20261102-180915: the bell started at 18:12:57.989 and hit
  her at 18:13:02.380 (`spell 11402 by player hit on 7774`), so the item was there (9.4 F6 held). One never moved: `.gps` at 18:13:21.6 read
  X -2841.94 Y 2785.45, her spot, and she had no `move` after the accept. Nothing moved in her sight, so no `MoveInLineOfSight` came and no
  recall line before e27. Her own 30 s wander came first (emote and `move 7774` at 18:13:23.874); the line "This is quite an adventure!"
  followed at 18:13:24.942, 1 s into that walk. She was paused then, so the line set the timer to 60 s (`fe:145-164`, `fe:147-148`) and a
  second wander came at 18:14:24.775 (`move 7774 walk to -2791.0 2817.8`, 33 yd off, its emote unheard). Fix: after the bell One walks
  10 yd on her plateau and back (walk_to -2850.0 2793.0, then -2843.0 2786.0, points of her earlier follows at z 95), then waits for the
  line or a+26. Rejudge over -180915: Early bell stays nelze posoudit (the recording never walked); **needs the lab**. Rows: the rows say
  the line at once at the bell (`rows:226`), so they need no walk; the second wander is FE2 item 2's consequence on the C++, which the rows
  need not copy. D2 / D3 unchanged; D2's row now names the relocation.
- **R4, fe-razza (and fe-mushgog, fe-skarr: the same arena code) (a, the probe).** i1-20261102-181950. Coordinator's eyes on 01-again.png:
  **MET** (One right under The Razza in the arena corridor, the target frame says The Razza, Griniblix yells "They are into it now!"): the
  movement is fine, the probe missed. (1) The `pre=stand` read came at 18:22:03.111 and its mark `pre` at 18:22:03.636, after it. (2)
  `trtwhere` compares map positions only: the second pull put One at -3759.49 1144.62 133.95 (`teleport: snapped to` 18:22:11), under the
  stand's point -3762.79 1135.47 159.675; 9.7 yd on the map against a quarter span of 10.7 reads "stand", so p2 was never reached and
  floorpre read "stand". (3) The boss died at 18:22:53 (`hp- 11497 0/80586`); the client drops a dead target ("face target -> no target"
  1.4 s later), so the `.damage` loop got "You should select a character or a creature" and the lua read `dead=nil`; the `.respawn` still
  worked (`hp+ 11497 80586/80586` 18:23:07). Fixes, all three arena cards: a probe `trtat()` defined in the arena Setup (LUA_FE untouched):
  'boss' when the boss is selected and `CheckInteractDistance('target', 2)` holds (11.1 yd, 3D in benilla), 'stand' when selected and
  farther, 'none' unselected; it serves pre, the pull / up / floor polls, the p2 wait, floorpre and the floor wait. The boss is selected
  before `pre` and the mark comes before the read. D9 reads the trt log: two `teleport: snapped to` in u..u+2, the hop and the pull. Out:
  a mark zk before the loop, the loop ends on a dead or a dropped target, the premise is the wire's `hp- <entry> 0/` in zk..zz. Rejudge, a
  scratch copy over -181950 (pre after s1, floorpre's premise dropped, Out's after s3): Pull **green** but its eyes (MET above), Floor wait
  **green** (snaps 18:22:31.020 and 18:22:31.096, 76 ms apart: the C++ D9 behaviour measured), Out **green**. The real card's pre, floorpre
  and zk need the lab. fe-mushgog and fe-skarr have no round-2 run: the same change, **the lab proves it**. Rows: D9 / D10 unchanged; the
  rows must still ask again every update after a refused try (D9), now read as one snap where the C++ gives two.
- **Eyes, fe-kindal-saved 02-freed.png (round 2):** **MET** as far as the picture shows (coordinator): three Captured Sprite Darters
  outside around One; the door's state is the wire's `go~ 143979 state 1 -> 0`, green.

FE2: no new module defect. Item 2 gains the measured consequence of R3. Item 3 was checked against R2 and did not act there.
`feralas_as_rows.sql`: no change from round 2 (D23 stands as in 9.4). fe-gregan, fe-screecher, fe-shay and fe-shay-rockbiter are
byte-identical after the regeneration.

### 9.6 Rows round 1 on i3 (2026-11-02), the card fixes

Runs i3-20261102-204758 (fe-shay, fe-kindal-saved, fe-razza) and i3-20261102-210056 (fe-kindal-lost, fe-shay-lost) on the rows of d6
7e0a6ea54. Green: fe-shay, fe-shay-lost. Root causes in trt `Claude outputs/d6-wip/fe-rows-2/README.md` (a1811d1a):

- fe-kindal-lost, Death (console `FindScriptTargets` for 795611): a rows defect, fixed in fe-rows-2 (795611 target_type 1 -> 0, the
  aggro invoker, as the C++'s EnterCombat pVictim, `fe:706-709`). No card change.
- fe-kindal-saved, Saved (KI9 `seen 7956 hp` 0x): card. The rows respawn her 9.8 s after "We've done it" (C++ 11.6 s); the wire's
  `gone` comes about 2 s after the despawn, so the window anchored on it (gone + 8 s) opened after she was back. KI9's return is now
  anchored on her chat line (after s3, +8 s, within 7 s). Rejudged green over the i3 run and over the C++ run i2-20261102-184427.
- fe-razza, Out (`hp+ 11497` 0x after `rs`): card. The clean-up killed the boss 92.8 yd from his spawn and the wire reports health
  only within 60 yd of One (wire.rs:93). Each arena card now goes (`.go xyz`, FALLBACK) to its boss's spawn before the `.respawn`
  (homes from sql/base: The Razza 1173152 -3753.2 1097.89 131.97, Mushgog 1173150 and Skarr 1173151 -3758.47 1096.15 131.97). Needs the lab.

### 9.7 Round r161 (fe-mushgog on i1 and i3, 2026-11-03), the root causes and fixes

Runs i1-20261103-001028 (C++, `fe-mushgog__lab-linux-234__i1__20261103-001147`) and i3-20261103-001026 (rows,
`fe-mushgog__lab-linux-234__i3__20261103-001131`). Red: Floor wait on i1; nelze posoudit: the Enrage step on both. Same classes as 9.4. The
arena code is shared, so F2 and F3 change fe-razza and fe-skarr too (the same actions; their clauses only gain words).

- **F1, the Enrage premises (fe-mushgog only; card).** The card assumed Mushgog's maximum health is the template's 61040. Both worlds show
  67144 = 61040 x 1.1 (the worlds' creature health rate): `seen 11447 hp 67144/67144` in the Setup (i1 00:12:30, i3 00:11:51) and the Out's
  respawn `hp+ 11447 67144/67144 (+67144)` (i1 00:14:06, i3 00:13:13). So the first push left 30474/67144 on i1 (`hp- 11447 30474/67144
  (-36670)` 00:13:32.124: the `.damage 36623` plus a swing of One's, `melee by player on 11447 47`, in one update) and 30521/67144 on i3; the
  "19.5 %" push left 17655/67144 = 26.3 % on i1 (00:13:42.000) and 17789/67144 = 26.5 % on i3 (00:12:51.929): no Enrage on either world,
  and every premise missed. Besides, One swings after every `.damage` (the GM hit starts his auto-attack; i1 `melee by player on 11447` 49,
  63, 90, 44, 60, 120 ... between the pushes), so the health drifts by tens to hundreds a swing and an exact `hp-` text can never hold.
  Fix: the step **sets** the health instead of pushing it. `.modify hp <health> <max>` on the selected boss: `HandleModifyHPCommand`
  (`Commands.cpp:7457-7490`) does `SetMaxHealth(hpm)`, then `SetHealth(hp)`, so `.modify hp 24416 61040` (40.0 %), `.modify hp 11903 61040`
  (19.5 %) and `.modify hp 10376 61040` (17 %) land exactly on a base both worlds share, whatever One's swings did before. Both thresholds
  read the live maximum and poll it, so a set health counts as damage would: the C++'s `GetHealthPercent()` is `GetHealth() * 100.0f /
  GetMaxHealth()` (`Unit.h:446`), asked every `UpdateAI` (`fe:373`); the rows' EVENT_T_HP is `(GetHealth() * 100) / GetMaxHealth()`
  (`CreatureEventAI.cpp:173`), asked in the periodic event loop while in combat (`CreatureEventAI.cpp:1009-1020`). At 11903/61040 the rows'
  integer percent is 19 (inside HP 19..0 of 1144714), the C++'s 19.5 < 20.0; at 24416/61040 it is 40 on both. The premises: the command's
  reply in chat (`to 24416/61040`, `to 11903/61040`, `to 10376/61040`) and the wire's line as a range by `any` prefixes (`hp- 11447 24`;
  `hp- 11447 119` / `118` / `117` = 11700-11999, 19.2-19.7 %, below 20 % = 12208; `hp- 11447 103` / `102` / `101` = 10100-10399, 16.5-17.0 %),
  because a swing of One's in the same server update is folded into the same health update. New: a forbid of the Enrage from h0 to h (none
  at 40 %). The Roots waits stay (the Enrage is one try, `fe:373-377`). A `melee by player on 11447 <amount>` premise per push no longer
  applies: no push deals damage.
- **F2, the shots (all three arena cards; card).** i1's `01-again.png` is One's faded head filling the frame: `face target -> turned 172 deg
  (0.5 yd), camera 3.8 yd ... arm clipped self fade 0.38` (trt.log 23:13:12.764 UTC) and the shot 0.3 s later. A face sets its own camera
  distance. Fix: `wait 1`, `CameraZoomOut(10)`, `wait 0.5`, then the shot, after the last face (as fe-kindal's freed shot).
  The "enraged" shot (i3 `02-enraged.png`: the boss filling the frame at 1.9 yd, `camera 9.9 yd`, a red ring, no buff to see) gets the same
  zoom, and its claim moves to the log: `aura+ 11447 8599` on the wire in h..h+3 (the wire writes a creature's auras as `aura+ <entry>
  <spell>`). A lua `buffs` line before the shot records the selected boss's buff icons. The eyes clause asks only what a picture can show:
  Mushgog beside One, the target frame naming him. (Neither run enraged him, F1, so neither shot could have shown it.)
- **F3, the Floor wait on the C++ world (all three arena cards; card).** Expected two `teleport: snapped to` in u..u+2, got one: the hop
  (23:13:24.337 UTC); the pull came at 00:13:29.709 (`spell 25681 by 11447 hit on player`), 5.4 s later. The wire: after the hop back at
  00:13:03.3 the boss set off for the stand, `move 11447 run to -3770.6 1165.7 155.8 82 pts 47628 ms` (00:13:04.682); the second pull at
  00:13:11.595 dropped One 5 yd above him where he was on that path, `teleport: snapped to [-3760.7415, 1160.6794, 133.11569]`, the boss
  at z 128.1 (`move 11447 run to -3760.8 1161.2 128.1 2 pts 81 ms`, 00:13:11.731), the low corridor under the stands. From then on 12 s with
  no cast and no swing, though Roots (8-12 s from 00:13:03.173), Thorn Volley (5-9 s from 00:13:04.682) and Spore Cloud (7.5-12 s from
  00:13:07.143) all came due, and `hp+ 11447 67144/67144 (+54)` at 00:13:15.802 while still in combat. A creature in combat regenerates only
  under `IsEvadeBecauseTargetNotReachable()` (`RegenerateAll(update_diff, IsEvadeBecauseTargetNotReachable())`, `Creature.cpp:992`,
  `Creature.cpp:1022-1035`), which is `m_TargetNotReachableTimer > 3000` (`Creature.h:979`); the timer runs while the chase path is not
  reachable and the victim is out of melee reach or line of sight (`Creature.cpp:947-966`); and while it is over 3 s, **the AI is not
  called at all** (`else if (!IsEvadeBecauseTargetNotReachable()) AI()->UpdateAI(diff)`, `Creature.cpp:974-977`). MushgogAI's
  `SelectHostileTarget` early return (`fe:345`) was not the cause: UpdateAI never ran, so the invocation timer (5-10 s from the second pull)
  froze about 3 s in. The hop at 00:13:24.329 gave a new, reachable chase (`attack stop` / `attack start`, `move 11447 run to -3757.0 1148.4
  163.2 82 pts`), the timer reset (`Creature.cpp:965`), UpdateAI ran again, and the frozen rest of the invocation timer ran out 5.4 s later.
  The rows world froze the same way after its second pull (i3: One at `[-3762.2249, 1142.175, 134.64452]`, the boss at z 129.4, nothing from
  00:12:30.0 to the first swing at 00:12:37.144, `hp+ 11447 67144/67144 (+62)` at 00:12:34.678); its Floor wait was green by its draw. Round
  2's green fe-razza (i1-20261102-232119; the 76 ms of SHEET 9.5 R4 is i1-20261102-181950) dropped One in a taller part of the corridor
  (`[-3761.821, 1174.6953, 133.05652]`, 01-again.png shows him on its floor), and The Razza cast on through the wait (`start 22937`
  23:23:59.415, `start 16033` 23:24:01.908, ...): his AI ran, so the pull followed the hop by 40 ms (`snapped to` 22:24:10.926 and
  22:24:10.966 UTC). Where One lands is the boss's place on his walk to the stand at the 5-10 s draw, so the result was a lottery. This is
  the card's doing: a player pulled down in a real fight stands where the boss reaches him; the card's hop back to the stand sends the boss
  on that walk. The world does what the C++ says once its AI runs, so the clause stays. Fix: right after the second pull (p2, well inside
  the 3 s) the card hops One onto the boss's own ground spot (`.go creature <the boss's guid>` takes his live spot, the Setup's hop shows it:
  `snapped to [-3756.3809, 1095.0593, 132.55652]` with the boss at `-3756.4 1095.1 132.6`, i3), so he reaches One and his AI keeps running;
  fe-mushgog's Enrage step starts with the same hop after the third pull (its Roots waits need his AI). D9's quote says the condition.
  Rejudge over i1: Floor wait stays red (the recording has no hop); **needs the lab**.

Rejudges with the regenerated fe-mushgog card (`rejudge_a_new_card_over_a_recorded_run`):

| Step | i1-20261103-001028 (C++) | i3-20261103-001026 (rows) |
|---|---|---|
| Setup | PASSED (was PASSED) | PASSED (was PASSED) |
| Pull and second pull | nelze posoudit, only its eyes (was the same) | nelze posoudit, only its eyes (was the same) |
| Floor wait | FAILED (was FAILED; the recording has no hop, F3) | PASSED (was PASSED) |
| Enrage | nelze posoudit: the new premises find no `.modify hp` (was nelze posoudit) | nelze posoudit, the same |
| Out | PASSED (was PASSED) | PASSED (was PASSED) |

Nothing regressed. The Enrage step, the hop and the zoom need the lab. fe-razza and fe-skarr: the same two action changes (the hop after
p2, the zoom before 01-again), the again eyes and the Floor wait's quotes reworded; no clause's text or window changed. FE2: no new module
defect; the unreachable evade is the core's, the same on both worlds. `feralas_as_rows.sql`: no change.

### 9.8 Round r166 (fe-kindal-lost on i3, 2026-11-03), the root cause and fixes

Source: i3-20261103-014450 (rows), the C++ twin i2-20261102-185137 (green), analysis in fe-rows-3's README "Red 2".

- **R1, Lost KI11 `gone 7956` 0x, then the Away step aborted (card).** The Setup's `camp_clear` killed 18 of 19 Grimtotem
  (`camp killed=18 skips=1`). A round does `.go creature <guid>`, then `TargetNearestEnemy()`, and `.die`s what that selects: the nearest
  living enemy, not the round's guid, so one round picked no living Grimtotem and one unit (50025, a Naturalist 7726) was never selected.
  It fought Kindal from the Cage step on (`attack start by 7726 on 7956`, 01:48:49) until after kz. Both worlds hold her despawn while
  she fights (C++ `fol:211-218` `!GetVictim()`; rows 795613 condition 117), so `gone 7956` could not come: the same as the C++ does, no rows
  defect. The Respawn step then went `.gm on`, and its own camp clear `.die`d 50025 in the same packet that ended her combat and despawned
  her; under `.gm on` the wire wrote no `gone`, One's client kept the stale cage object, `kback ... alive` passed on it, `.go creature` took
  One to her live spot 72 yd away and the click hit `OutOfRange`: abort in the Away step (KI16 and D19 unjudged, Death not reached).
- **Fix 1, `camp_clear`:** it repeats the list while a pass had a skip: it ends when a pass has no skip, when a pass kills nothing, or after
  3 passes; mx is 3 times the one-pass bound; the summary line reads `camp killed=K skips=S passes=P`. A clean pass costs nothing extra.
  The change reaches every card that calls it: fe-kindal-lost and fe-kindal-saved (their tomls changed; the other eight regenerate identically).
- **Fix 2, a premise in the Lost step:** `F("attack start by 7725 on 7956", any_=[7726, 7727 starts, "melee by 7956 on 7725/7726/7727"],
  after="k0", before="kz", premise=True)`. A `forbid` can carry `premise = true` (card.rs: a premise clause that fails makes the step
  "nelze posoudit" with "predpoklad nesplnen", not red), so no `when` was needed. If a Grimtotem fights her in k0..kz, KI11 is
  cannot-judge on both worlds.
- **Fix 3, `kindal_back`:** the `kb` until also requires `CheckInteractDistance('target', 4)` (30 yd), so a stale client object fails the
  Respawn premise "kback ... alive" instead of aborting the Away step.

Rejudges with the regenerated fe-kindal-lost card (`rejudge_a_new_card_over_a_recorded_run`):

| Step | i3-20261103-014450 (rows) | i2-20261102-185137 (C++, green) |
|---|---|---|
| Setup, Accept, Cage | PASSED (was PASSED) | PASSED (was PASSED) |
| Lost | cannot be judged: the new premise failed (`attack start by 7726 on 7956` at 01:49:07; was FAILED) | PASSED (was PASSED), the premise holds |
| Respawn | PASSED (was PASSED; the run's stale object has no distance read) | PASSED (was PASSED) |
| Away, Respawn again, Abandon, Respawn once more, Death, Sprite fight, Out | cannot be judged (was the same: the run aborted) | PASSED (was PASSED) |

The rows run is not a rerun: the Away to Out steps and the `passes=` line need the lab. Rejudge cannot show fix 1 or 3 working.

### 9.9 fe-skarr on i2 / i3 (2026-11-03 07:10), a C++ red that a rerun cleared: known flake, not fixed

- Rows i3-20261103-071035: PASSED. C++ i2-20261103-071037: FAILED, SK3 (`spell 15708 by 11498` 0x in g..g+14.5).
  The rerun i2-20261103-071516 PASSED, with Mortal Strike 1.1 s after Cleave. FE1 closes on these runs (C++ and rows each green once).
- The red: after the second pull One went `.go creature 50061` (the stand) at g+2.1, then `.go creature 1173151` (the boss's own
  spot) at g+8.4. One melee by the boss came at g+9.5, a step to One at g+10.3, and then **nothing from 11498 for 10.4 s**
  (07:13:11.351 to 07:13:21.809): no melee, no move, no spell, with One 1.3 yd away ("face target -> 1.3 yd"). The next
  invocation (25681) at g+20.9 restarted him, and Cleave plus Mortal Strike came at once (g+21.2).
- Reading: the core's unreachable-target evade (IsEvadeBecauseTargetNotReachable, timer > 3 s, armed while One stood on the stand
  g+2..g+8) still held after the hop onto the boss's spot. With no AI update there is no swing and no timer, as on fe-mushgog's
  floor wait (9.7). Not a module or rows defect: the C++ timers are right whenever the AI runs.
- Not fixed (2026-11-03: fewer card runs). If it comes back: after the `.go creature 1173151` hop, wait for
  `melee by 11498` (a `wait_for` with `{ melee = true }`) before SK3's window opens, or anchor SK3 on the first melee after g+8.
