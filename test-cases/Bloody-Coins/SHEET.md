# Bloody Coins (map 0, the Gurubashi Arena, area 2177): the audit sheet

Opus 5.5 (the coverage check of the event module). Same structure as `test-cases/Westfall/SHEET.md`,
`test-cases/Moonglade/SHEET.md`, `test-cases/Stormwind-City/SHEET.md` and `test-cases/Silithus/SHEET.md`; the model for a module
with no in-card world proof is `test-cases/Shadowfang-Keep/SHEET.md`, and the model for a client notification the rows cannot send
is `test-cases/Hinterlands/SHEET.md` (D11 there). the owner’s rule: an event is done like a dungeon, by its module and not by the
flat cards; measure the C++ first, then make the rows identical (rows that differ from the C++ are a rows defect unless the C++ is
proven wrong). Row ids (V2, A1 ...) are cited in the quotes of the cards to be generated; D-numbers are the parity differences of
section 1.7.

It covers the whole module `modules/mod-event-bloody-coins`: **two registered names**, both legacy gossip scripts with no `GetAI`
(`bc:139-154`):
- `npc_arena_vendor` (Trixy Gollavix 50015, in the Gurubashi Arena): a hello with page 90316 and six options, and a select that
  sells a buff for Bloody Coins (item 50015): Speed 2379 for 1 coin, and Stamina 12178, Intellect 12176, Agility 12174, Strength
  12179 or Spirit 12177 for 3 coins each. A buy destroys the coins, saves the inventory at once, makes Trixy cast 14867 (a visual)
  on herself and the player cast the buff on himself; too few coins give the notification "Not enough Blood Coins." and nothing
  else (`bc:25-136`).
- `npc_arena_ambassador` (Goroth 80926 and Fergus 80927, "Fight Promoter"): a hello with page 90004 and one option, "Take me to the
  arena!", which teleports the player to the arena (map 0, -13233.06 218.71 31.87) with no gate at all (`bc:10-23`).

**The module is an event in name only.** It hooks no `game_event`: there is no `GameEventScript` anywhere for any event, and the
event of its name, 33 "Arena Tournament", has no start or end date and no creature, gameobject, quest or spawn data rows; it never
starts by itself and starting it by hand changes nothing the module does (section 1.6). The Bloody Coins themselves come from the
**core**, not from the module: a PvP kill inside the arena gives the killer one coin (`P:22148-22153`). No struct, no timer and no
stored creature or player pointer exist in the module, so there is no dangling-pointer risk.

**Count:** 30 mechanic rows: M 13, E 11, U 6 (12 M read by a new card; W1 is a log read for the lab). **Cards: 2** new (`bc-` prefix,
free in `test-cases/` and in the flat cards): bc-vendor and bc-ambassador. No old card covers the module. **Rows today**
(fork/1181dev **d469e4a28**, the base world and every dated update): Trixy, Goroth and Fergus have `npc_flags` 1, `gossip_menu_id` 0
and `ai_name` ''; no `gossip_menu` row names pages 90004 or 90316; no gossip, script, condition or EventAI row names 50015, 80926 or
80927. On a rows world Trixy shows the core's default page with no option, so **no coin can ever be spent**, and a Fight Promoter
(if a GM summons one: neither is spawned in any world row) offers nothing. **A rows wip package is needed** (R1, section 8.2; free
ids **5501601-5501699**; no quest scripts). **D: 10** (rows wrong 3, open 2, accepted 1, equal on both 4). **Module defects: 7
items** (low 4, trivial 2, doc 1). **Rows defects: 2** (R1 high: no gossip rows; R2 low, not the module's: two coin quests no one
gives). **Lead faction (4.1):** both cards play **One**, the level 60 Human Paladin (Alliance, alone): Trixy (faction 1690) is
neutral to both factions, and Fergus is the Alliance Fight Promoter (faction 12); Goroth, the Horde twin (faction 29), runs the same
code and the same rows (A4, DECISIONS 1).

Research only: no run, no MySQL, no lab, no trt.exe. Live-only facts are open checks in section 6; lab questions in section 7.
Sources:

- **C++** = `modules/mod-event-bloody-coins/` on fork/1181dev **d469e4a28** (the module's last commit **bfc12d0a1**, docs), read by
  `git show`. This worktree is tc/bc-sheet off fork tc/cards-new-way 7da7458c3. 156 + 22 lines of C++, the README and the conf:
  - `bc` = `src/event_bloody_coins.cpp` (156):
    - `bc:3` the namespace `mod_event_bloody_coins`; `bc:7-8` `ARENA_AMBASSADOR_INVITATION_TEXT` 90004, `BLOODY_COIN` 50015.
    - `GossipHello_npc_arena_ambassador` `bc:10-15`: `ADD_GOSSIP_ITEM(GOSSIP_ICON_CHAT, "Take me to the arena!",
      GOSSIP_SENDER_MAIN, GOSSIP_ACTION_INFO_DEF + 1)`, `SEND_GOSSIP_MENU(90004, ...)`, true.
    - `GossipSelect_npc_arena_ambassador` `bc:17-23`: action 1001 -> `TeleportTo(0, -13233.059570, 218.713669, 31.868229,
      1.079525)`; then `CLOSE_GOSSIP_MENU`, true. No level, faction, combat or state check.
    - `GossipHello_npc_arena_vendor` `bc:25-35`: six `GOSSIP_ICON_TRAINER` options, actions 1001-1006: "Speed (15 seconds): 1
      Bloody Coin", "Stamina (30 minutes): 3 Bloody Coins", "Intellect (30 minutes): 3 Bloody Coins", "Agility (30 minutes): 3
      Bloody Coins", "Strength (30 minutes): 3 Bloody Coins", "Spirit (30 minutes): 3 Bloody Coins"; `SEND_GOSSIP_MENU(90316, ...)`,
      true.
    - `GossipSelect_npc_arena_vendor` `bc:37-136`: six copies of one block (Speed `bc:39-53`, Stamina `bc:55-69`, Intellect
      `bc:71-85`, Agility `bc:87-101`, Strength `bc:103-117`, Spirit `bc:119-133`): `HasItemCount(50015, n, false)` -> 
      `DestroyItemCount(50015, n, true)`, `SaveInventoryAndGoldToDB()`, `creature->CastSpell(creature, 14867, true)`,
      `player->CastSpell(player, <buff>, true)`; else `SendNotification("Not enough Blood Coins.")` and **return false** (the
      window is not closed). After the blocks `bc:135-136`: `CLOSE_GOSSIP_MENU`, true (an unknown action just closes).
    - `AddSC_arena_tournament` `bc:139-154`: `npc_arena_ambassador` (hello, select) and `npc_arena_vendor` (hello, select).
  - `ldr` = `src/mod_event_bloody_coins_loader.cpp` (22): `ldr:15` reads `mod-event-bloody-coins.Enable` (default true); `ldr:17`
    "[mod-event-bloody-coins] disabled by mod-event-bloody-coins.Enable -- no script registered"; `ldr:20` `AddSC_arena_tournament()`;
    `ldr:21` "[mod-event-bloody-coins] Bloody Coins's scripts registered from the module".
  - `conf` = `conf/mod-event-bloody-coins.conf.dist`: `Enable = 1`.
  - `readme` = `README.md`: taken from `src/scripts/events/event_bloody_coins.cpp`; "unloaded ... the core gives the creatures their
    `ai_name`".
- **Core** (fork/1181dev d469e4a28, `src/game/`):
  - `NH` = `Handlers/NPCHandler.cpp`: the hello `NH:371-410` (the script first, else `PrepareGossipMenu` on the creature's
    `gossip_menu_id` and `SendPreparedGossip`), the select `NH:411-469` (sender and action read from the prepared menu, the script
    first, else `Player::OnGossipSelect`).
  - `SM` = `ScriptMgr.cpp:4825-4941`: `OnGossipHello` / `OnGossipSelect` clear the player's menu before the script hook.
  - `P` = `Objects/Player.cpp`: `PrepareGossipMenu` `P:14062-14110`, `SendPreparedGossip` `P:14253-14297`, `OnGossipSelect`
    `P:14299-14421` (GOSSIP_OPTION_GOSSIP `P:14322-14341`: `action_menu_id` > 0 a new menu, < 0 close, 0 stay; the option's
    `gossip_scripts` with the creature as source and the player as target `P:14415-14420`), `HasItemCount` `P:10825`,
    `DestroyItemCount` `P:12808`, the coin `P:22148-22153` (`RewardSinglePlayerAtKill`: a PvP kill in the arena where the victim
    gives honor or XP -> "Arena Spectator throws you a coin.", sound 1204, `AddItem(50015, 1)`), `InGurubashiArena`
    `P:24684-24687` (area 2177; 1741 too when asked).
  - `GE` = `GameEventMgr.cpp`: `CheckOneGameEvent` `GE:40-48`, `StartEvent` `GE:73-100` (`overwrite`: start = now, end = start +
    `length`), `ApplyNewEvent` `GE:702-735` (`game_event_status`, the world announce when configured, the spawns, the mails).
  - `Cmd` = `Commands/Commands.cpp`: `.npc summon` `Cmd:10574-10588` (`TEMPSUMMON_DEAD_DESPAWN`, no DB write), `.npc delete`
    `Cmd:10838-10905` (a temporary summon is unsummoned, `Cmd:10896-10898`), `.additem` with a negative count `Cmd:1496-1501`
    (needs the full count, bank included), `.event start` `Cmd:13012-13056`, `.event stop` `Cmd:13058-13098`.
  - `SMh` = `ScriptMgr.h`: the script commands (TELEPORT_TO 6, CAST_SPELL 15, TERMINATE_CONDITION 32 with
    `SF_TERMINATECONDITION_WHEN_FALSE`, REMOVE_ITEM 40, SEND_GOSSIP_MENU 186, CLOSE_GOSSIP 187, RESERVED 188-191).
  - `Cond` = `Conditions.cpp:281-284`: CONDITION_ITEM 2 = `HasItemCount(value1, value2)` on the target player (bags only).
  - `SC` = `Maps/ScriptCommands.cpp`: TERMINATE_CONDITION `SC:1977-2000`, REMOVE_ITEM `SC:2242-2255` (`DestroyItemCount(item,
    amount, true)`, no save).
- **Rows** (fork/1181dev, read as files):
  - `ctb` = `sql/base/tw_world_creature_template.sql:119` (50015, 80926, 80927); `w0510` = `sql/database_updates/world/
    20260510092659_world.sql:2243` (rows 14072-14073: 80926, 80927 health 13528); `w0518` = `20260518050203_world.sql:1612`
    (row 1713: 50015 again, unchanged in the columns cited here).
  - `cre` = `sql/base/tw_world_creature.sql:61`: guid **2562353**, id 50015, map 0, (-13239.2, 228.144, 33.2431), o 1.16371,
    respawn 300-600, wander 0, movement 0. No `creature` row for 80926 or 80927 in any file (the creature guids 80926 / 80927 are
    unrelated wolves, entry 1949).
  - `it` = `sql/base/tw_world_item_template.sql:173` and `w0505` = `20260505222630_world.sql:5` (row 18024): 50015 "Bloody Coin",
    class 15, quality 2, bind on pickup, stack 200, "Local currency used in some bloody events."; `w0513` =
    `20260513084003_world.sql:13339` (its icon).
  - `nt` = `sql/base/tw_world_npc_text.sql:54`, `bt` = `sql/base/tw_world_broadcast_text.sql:50`: page 90004 "Even the best blade
    will rust and grow dull unless it is cared for. You have chosen your weapon, so fight!"; page 90316 "Peace is bad for
    business.".
  - `qt` = `sql/base/tw_world_quest_template.sql:170`: 50215 "Shadow Panther Hide Gloves" (100 coins -> 20259) and 50220 "Band of
    Servitude" (250 coins -> 22721); no `creature_questrelation`, `gameobject_questrelation` or `*_involvedrelation` row names
    either.
  - `ge` = `sql/base/tw_world_game_event.sql:47`: 16 "Gurubashi Arena Booty Run" (2021-01-01 .. 2031, every 180 min for 120);
    33 "Arena Tournament" (start and end 0000-00-00, occurence 5184000, length 2592000); 50 "Call to Arms: Blood Ring" (2020-05-04
    .. 2031, every 7200 min for 1440, holiday 286). The only dated `game_event` change (20260905183441) disables event 13.
  - `gec` = `tw_world_game_event_creature.sql`, `geg` = `tw_world_game_event_gameobject.sql`, `ged` =
    `tw_world_game_event_creature_data.sql`: event 50 has 53 creatures and 28 gameobjects (the Stormwind and Orgrimmar Call to Arms,
    e.g. gameobject 47284 at -8842.9 654.5); event 16 has one `creature_data` row (guid 636, entry 14508 at -13184.5 332.7 40.3,
    spell 33013), 124 yd from the landing point; event 33 has none. None of the 18 spawns within 90 yd of the landing point is
    in any event table.
  - `st` = `sql/base/tw_world_spell_template.sql`: 2379 Speed (`st:1781`: +50 % run speed, 15 s, self); 12174 Agility +17,
    12176 Intellect +16, 12177 Spirit +15 (`st:9419`), 12178 Stamina +16, 12179 Strength +17 (`st:9620`): aura 29, 1800 s, single
    friend; 14867 "Untalent Visual Effect" (`st:11429`, a dummy; the core casts it too, for the talent reset). No dated update
    touches them.
  - `fac` = `faction_template` (base): 12 (Stormwind: friendly to the Alliance, hostile to the Horde), 29 (Orgrimmar: the other
    way), 1690 (faction 1008, no hostile mask: neutral to both).
  - Base tables cited by name: `gossip_menu`, `gossip_menu_option`, `gossip_scripts`, `conditions`, `npc_vendor`, `npc_gossip`,
    `creature_ai_events`, the loot tables (none names 50015, 80926 or 80927, nor page 90004 / 90316 in a menu; `conditions` 90004 is
    an unrelated condition id).
- **Old cards:** trt `Claude outputs/karty/test/*.toml` and every `test-cases/**` card on fork/tc/cards-new-way (section 2).

## 1. Inventory

### 1.1 Units, items, texts (map 0)

| Entry | Name | Facts | Spawns | Gossip on a C++ world | Gossip on a rows world |
|---|---|---|---|---|---|
| 50015 | Trixy Gollavix | 60, 12298 hp, faction 1690, `npc_flags` 1, `gossip_menu_id` 0, `ai_name` '', 'npc_arena_vendor' (`ctb`, `w0518`) | 2562353 (`cre:61`), 11.3 yd from the landing point, respawn 300-600 s | `npc_arena_vendor` (`bc:25-136`) | the core's default page, no option |
| 80927 | Fergus "Fight Promoter" | 60, 13528 hp, faction 12, `npc_flags` 1, `gossip_menu_id` 0, 'npc_arena_ambassador' (`w0510`) | **none** | `npc_arena_ambassador` (`bc:10-23`) | the default page, no option |
| 80926 | Goroth "Fight Promoter" | the same, faction 29 (`w0510`) | **none** | the same | the same |
| 50015 (item) | Bloody Coin | BoP, stack 200 (`it`, `w0505`) | the core's arena PvP kill only (`P:22148-22153`): no loot, vendor or quest row | spent by the vendor | never spent |
| 90004, 90316 (npc_text) | the pages | `nt:54` | | sent by the scripts | in no menu |
| 2379, 12174-12179 (spells) | the buffs | `st` | | cast by the player at a buy | none |
| 14867 (spell) | Untalent Visual Effect | `st:11429` | | cast by Trixy at a buy | none |
| 50215, 50220 (quests) | the coin quests | `qt:170` | no giver, no ender | unreachable | unreachable |

Near the landing point (all within 90 yd): Grenthor 61638 (12.5 yd), Gorug 50099 "Arena Battlemaster" ('arena_master', 18.2 yd),
Vizlow 40049 (18.5 yd), five vendors 61616-61639 (18.6-29.5 yd), the Spirit Guides 13116 / 13117 (32.1 / 35.6 yd) and the Arena
Spectators 50017-50025 (49-80 yd). Every one is faction 1690 or 35: nothing hostile stands there, so a level 60 draws no aggro. The
arena is free-for-all PvP for players; the lab has no other player there.

### 1.2 The way in and the way

- **Trixy:** `.go creature 2562353` lands on her spot in the arena's south-west gallery; she stands still (wander 0, movement 0).
  The dialog is the player's: One opens it at her side.
- **The coins:** the only legal source is a PvP kill inside the arena (`P:22148-22153`): a second player of the other faction,
  flagged, worth honor or XP. That is the core's, not this module's (C1), so the cards give the coins by `.additem 50015 <n>` (a GM
  premise, said as a FALLBACK, DECISIONS 2). A bag slot must be free (one stack).
- **The Fight Promoters:** neither has a spawn in any world row (A5), so no player can reach the script. The card makes Fergus by
  `.npc summon 80927` (a temporary summon at the GM's spot, `TEMPSUMMON_DEAD_DESPAWN`, no DB write) and removes him with `.npc
  delete` (`Cmd:10896-10898`) in its Restore. A summon is not saved: a restart removes one left behind.
- **The summon spot:** the spawn of Arena Spectator 50017 (guid 2554874, -13252.1 265.141 33.2318), in the arena's stands 50.2 yd
  from the landing point: open, hostile-free, and far enough that the teleport is unmistakable within 3 yd. One gets there by
  `.go creature 2554874` (a lab point, 7.6).

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the module's startup line | `ldr:17` / `ldr:21` | none (not loaded) or `ldr:17` (Enable 0); a "Script not found" line for `npc_arena_vendor` and `npc_arena_ambassador` | the world log at start: a log read for the lab (6.8) | M | n/a | none |
| W2 | the AI class does **not** tell the worlds apart | neither script has a `GetAI`: Trixy and the Promoters get their `ai_name` AI on both | the same class | none: **no in-card world proof** (as Shadowfang Keep). The run's world is the lab's dispatch; every clause expects the C++ value, and a red rows run is a rows defect. `.npc aiinfo` on Trixy in Setup is recorded only | E | equal | none (recorded in bc-vendor) |
| W3 | the module unloaded while running | the hooks stop at once | the rows from the next hello | none: `module unload` is a console command | U | D8 | none |

### 1.4 The vendor, "V" (Trixy 50015)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| V1 | the hello: page 90316 and six trainer-icon options, actions 1001-1006 | `bc:25-35`, `nt:54` | the default page, no option (R1) | Broke: `GetGossipText()` (90316 "Peace is bad for business.", benilla, unverified) and `GetGossipOptions()`: six options, the first "Speed (15 seconds): 1 Bloody Coin" | M | D1 | bc-vendor |
| V2 | Speed: with at least 1 coin, 1 coin goes and the player has 2379 | `bc:39-53` | none (R1) | Buys: at b1 the bag scan 16 -> 15 (b1+2); `.list auras` on One "id: 2379 " (b1+2) | M | D2 | bc-vendor |
| V3 | Stamina: 3 coins, 12178 | `bc:55-69` | none (R1) | Buys: 15 -> 12; "id: 12178 " | M | D2 | bc-vendor |
| V4 | Intellect: 3 coins, 12176 | `bc:71-85` | none (R1) | Buys: 12 -> 9; "id: 12176 " | M | D2 | bc-vendor |
| V5 | Agility: 3 coins, 12174 | `bc:87-101` | none (R1) | Buys: 9 -> 6; "id: 12174 " | M | D2 | bc-vendor |
| V6 | Strength: 3 coins, 12179 | `bc:103-117` | none (R1) | Buys: 6 -> 3; "id: 12179 " | M | D2 | bc-vendor |
| V7 | Spirit: 3 coins, 12177 | `bc:119-133` | none (R1) | Buys: 3 -> 0; "id: 12177 " | M | D2 | bc-vendor |
| V8 | a buy closes the window | `bc:135` | none (R1: CLOSE_GOSSIP 187) | Buys: `GossipFrame:IsVisible()` nil at bk+1 after each buy | M | D2 | bc-vendor |
| V9 | too few coins: the notification "Not enough Blood Coins.", no coin taken, no buff, no visual | `bc:48-51` (and the five others) | none today; R1 ends the script with nothing done, and **no notification** (no script command sends one) | Broke (0 coins, Stamina) and Short (2 coins, Stamina): the notification recorded by a UI_ERROR_MESSAGE / CHAT_MSG_SYSTEM hook (as Hinterlands); the bag scan unchanged; `.list auras` without "id: 12178 "; a forbid wire `spell 14867 by 50015` in f..f+4 with a `gps_probe` | M | D3 (the notification) | bc-vendor |
| V10 | after a failure the window stays open, its options stale | `bc:51` (return false), `SM:4825-4941` (the menu cleared before the hook) | R1: option `action_menu_id` 0 keeps the window (`P:14322-14341`) | recorded: `GossipFrame:IsVisible()` at f+1; the card then closes it (`CloseGossip()`) and opens a new one | U (recorded) | D5 | bc-vendor (record) |
| V11 | a re-click on the stale window does nothing and closes it (the cleared menu gives action 0, `bc:135-136`) | `NH:426-427`, `bc:135-136` | R1: the menu is kept, so a re-click buys or fails again | none: not played (the card reopens the dialog) | U | D5 | none |
| V12 | the inventory is saved at once after a buy | `bc:44` (and the five others) | R1: REMOVE_ITEM does not save (`SC:2242-2255`); the next periodic save or logout writes it | none: only a crash between the buy and the next save shows it | U | D4 | none |
| V13 | the coins go before the buff cast, whose result is not checked (item 2) | `bc:43-46` | R1: the same order | none: a triggered self-buff is not refused in the lab | U | D10 | none |
| V14 | Trixy casts 14867 on herself at each buy | `bc:45` (and the five others), `st:11429` | none (R1: CAST_SPELL) | Buys: wire `spell 14867 by 50015` in bk..bk+3, once per buy | M | D2 | bc-vendor |
| V15 | the coins are counted in the bags only, not the bank | `bc:41` (`HasItemCount(..., false)`) | R1: CONDITION_ITEM, bags only (`Cond:281-284`) | none: reading | E | equal | none |

### 1.5 The Fight Promoters, "A" (Fergus 80927, Goroth 80926)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| A1 | the hello: page 90004 and one chat option, "Take me to the arena!" | `bc:10-15`, `nt:54` | the default page, no option (R1) | Ask: `GetGossipText()` (90004, benilla, unverified) and `GetGossipOptions()` = one option "Take me to the arena!" | M | D6 | bc-ambassador |
| A2 | the pick teleports the player to (0, -13233.06, 218.71, 31.87) and closes the window | `bc:17-23` | none (R1: TELEPORT_TO 6) | Ask: at t+3 a `gps_probe` (`TargetUnit('player')`, `.gps`): "Map: 0", X and Y within 3 yd of (-13233.06, 218.71); `GossipFrame:IsVisible()` nil at t+2 | M | D6 | bc-ambassador |
| A3 | no gate: any level, faction, combat state | `bc:17-23` | R1 copies none | none: reading (item 5) | E | equal | none |
| A4 | Goroth is the same script and the same R1 menu, for the Horde (faction 29: a player of the Alliance cannot open his dialog) | `bc:139-154`, `w0510` | the same rows | none: the same code and rows; a Horde twin per DECISIONS 1 | E | equal | none |
| A5 | neither Promoter is spawned: the script is registered but unreachable in the shipped world | `bc:143-147` | no `creature` row (`cre`) | none: reading (item 4) | E | equal | none |

### 1.6 The coins, the event and the data, "C", "G", "S"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| C1 | the coin source: a PvP kill in the arena gives one coin and a yellow line | core `P:22148-22153` (not the module's) | the same core | none: needs a second, hostile, flagged player; not this module (DECISIONS 2) | U | D9 | none |
| C2 | the coin: BoP, stack 200, no other source or use but the vendor | `bc:8` | `it:173`, `w0505:5` | none: data, the same on both | E | equal | none |
| C3 | the coin quests 50215 and 50220 have no giver and no ender | not the module's | `qt:170` (rows defect R2) | none: unreachable on both | E | equal | none |
| G1 | event 33 "Arena Tournament" is not the module's hook: no `GameEventScript`, no event rows; start and end 0000-00-00, so its window never opens by itself (`GE:40-48`) | no hook | `ge:47`, `gec`, `geg`, `ged` (none for 33) | none: no card starts it | E | equal | none |
| G2 | `.event start 33` by a GM: `game_event_status` row, the world announce if configured, nothing spawns; the end is set to start + `length` read as seconds (2592000 s = 30 days, a core note); `.event stop 33` removes it | `Cmd:13012-13098`, `GE:73-100`, `GE:702-735` | the same core | none: no card needs it; open check 6.5 that it is not running | E | equal | none |
| G3 | the events that do run by themselves at the arena (16, every 3 h for 2 h; 50, a day every five days) touch none of the module's units: no event row for 2562353, 80926 or 80927, no event spawn within 90 yd of the landing point | none | `ge`, `gec`, `geg`, `ged` | none: reading; any `seen 14508` recorded (7.8) | E | equal | none |
| S1 | the buff spells' data: Speed +50 % for 15 s, five stats for 30 min | `bc:46` and the five others | `st:1781`, `st:9419`, `st:9620` | none: data, the same on both | E | equal | none |

**The event in the lab** (the brief's questions): no card needs event 33 running, so no card starts or stops it. If someone
started it, the module does nothing different: it never reads the event state. If it stops in the middle of a card, nothing
happens. Its time window (start and end 0000-00-00) can never start it by itself during a run. Events 16 and 50 run on their own
schedule and touch nothing the cards use (G3). Nothing a card does starts anything that keeps running: the Restore of each card
removes the coins, the buffs and the summon.

### 1.7 Parity differences (D)

| D | What differs | C++ | Rows | Kind | Seen by |
|---|---|---|---|---|---|
| D1 | Trixy's hello | page 90316, six options | the default page, no option: no coin can be spent | **rows wrong** (R1) | V1 |
| D2 | the buys | the coins taken, the buff, the visual, the window closed | nothing | **rows wrong** (R1) | V2-V8, V14 |
| D3 | the failure's notification | "Not enough Blood Coins." (`SendNotification`) | none, after R1 too: no script command sends a client notification (core need N18 of the core short list) | **open** (core) | V9 |
| D4 | the save after a buy | at once (`SaveInventoryAndGoldToDB`) | at the next periodic save or logout | **accepted** (DECISIONS 6): a player never sees it | V12 (U) |
| D5 | the window after a failure | open with a cleared menu: a re-click closes it and does nothing | R1: open with the menu kept: a re-click buys or fails again | **open** (module item 1, DECISIONS 4) | V10 (recorded), V11 (U) |
| D6 | the Promoters' hello and teleport | page 90004, the option, the teleport | the default page, no option | **rows wrong** (R1) | A1, A2 |
| D7 | the rows on a C++ world | the scripts' hooks | R1's menus inert (1.8) | **equal on both** by design | 1.8 |
| D8 | the module unloaded at run time | the hooks stop at once | the rows from the next hello | **equal on both** by design | W3 |
| D9 | the coin source | the core's arena kill | the same core | **equal on both** | C1 (U) |
| D10 | a buff refused after the coins went (item 2) | coins lost | R1 copies the order | **equal on both** (R1 copies it) | V13 (U) |

### 1.8 Under the loaded module (what the rows do on a C++ world)

| Rows (R1) | Acts on a C++ world? | Why |
|---|---|---|
| `creature_template.gossip_menu_id` of 50015, 80926, 80927 | no | the hello runs the script first; it sends its own menu and returns true (`NH:371-410`, `SM:4825-4941`), so `PrepareGossipMenu` on the template's menu never runs |
| R1's `gossip_menu_option` rows and their `gossip_scripts` | no | the select runs the script first; it returns true for a buy, the teleport and every unknown action, and false only for a failure, after which `Player::OnGossipSelect` finds the menu already cleared and returns at once (`P:14299-14303`): no option script runs |
| R1's `conditions` | no | read only by R1's scripts |

Verdict: nothing doubles; R1 needs no "the C++ runs" gate.

## 2. Existing cards (read)

Searched trt `Claude outputs/karty/test/*.toml` (the flat cards) and every `test-cases/**` card on fork/tc/cards-new-way for Bloody,
coin, Trixy, Gollavix, Goroth, Fergus, Fight Promoter, arena_vendor, arena_ambassador, Arena Tournament, Gurubashi Arena, and the
ids 50015, 80926, 80927, 2562353, 90004, 90316, 2379, 12174-12179, 14867, 50215, 50220.

| Card | What it is | Verdict | Why |
|---|---|---|---|
| (none of the module's) | | | no card names Trixy, the Promoters, the coin or the buffs |

Every hit is another thing: the `a25*` flat cards (the Gurubashi trolls of Zul'Gurub), `ar10b` (a Naxxramas line "What a bloody
waste"), the Feralas `fe-kindal-lost` card and its SHEET (creature **guid** 50015, a different unit), and the Blackrock Depths Ring
of Law cards ("arena", another module). No green card of another folder names this module's units, item or spells. Nothing to keep,
rewrite or delete.

## 3. Gap classes (every E and U line)

- **E** (11): W2 (no in-card world proof, as Shadowfang Keep), V15, A3, A4, A5 (reading), C2, C3, S1 (data), G1, G2, G3 (the event
  machinery, reading).
- **U** (6):
  - W3: `module unload` is a console command.
  - V10: the window state after a failure is recorded, not judged (a module defect, item 1, DECISIONS 4).
  - V11: the stale re-click is not played (the card reopens the dialog).
  - V12: the save shows only in a crash.
  - V13: a refused triggered self-buff cannot be made in the lab.
  - C1: the coin source is the core's and needs a second player.
- **M without a card** (1): W1, a log read for the lab (6.8).

## 4. Party

- **One alone** (`party = ["One"]`, `group = false`, no `companion`): the level 60 Human Paladin, Alliance (4.1).
- `.god on` in each Setup.
- GM only for the setup and the reads: `.gm on/off`, `.god on`, `.go creature`, `.additem` (the coins, FALLBACK: the source is a
  core PvP kill), `.npc summon` / `.npc delete` (Fergus has no spawn), `.npc info`, `.npc aiinfo` (recorded), `.list auras`,
  `.gps`, `.unaura`. The dialogs, the picks and the teleport are a player's, GM off.

### 4.1 Character and faction

| Unit | Role | Faction (`fac`) | For One (Alliance) | For a Horde lead |
|---|---|---|---|---|
| Trixy Gollavix 50015 | the vendor | 1690 (neutral to both) | talks | talks |
| Fergus 80927 | the Alliance Fight Promoter | 12 (Stormwind) | talks | hostile: no dialog |
| Goroth 80926 | the Horde Fight Promoter | 29 (Orgrimmar) | hostile: no dialog | talks |

Lead faction: **One** (Alliance) for both cards. The vendor is neutral content (One by default); the Promoter card uses Fergus, the
Alliance one. Goroth is the faction branch: the same code (`bc:143-147`) and the same R1 menu, so A4 is E by reading and no Horde
card is planned (DECISIONS 1: a Horde twin with Orko and Goroth is the alternative).

## 5. Card plan (2 cards)

| Card | Folder | Lead | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|---|
| bc-vendor | `Trixy-Gollavix` | One | i1 / i2 / w2 | i3 / w1 | Setup; Broke; Short; Buys; Restore | V1-V9, V14 (V10 and W2 recorded) | about 2 min |
| bc-ambassador | `Fight-Promoter` | One | i1 / i2 / w2 | i3 / w1 | Setup; Ask; Restore | A1, A2 | about 1 min |

One card per subject for both modes: no `-cpp` twin. There is no in-card world proof (W2): every clause expects the C++ value, and
the checks the rows do not meet today carry a per-world `expect_fail` on i3 / w1 naming R1 (lifted when R1 is applied and its run
is green). The notification clause of V9 keeps an `expect_fail` on i3 / w1 naming the core's notification command (D3) after R1
too (DECISIONS 5). No check reads a module defect of 8.2: those are recorded (V10), not expect-failed.

Expected:
- bc-vendor: green on C++. **Red on rows** today at Broke (V1: no option), expect-failed on i3 / w1 by R1; Short and Buys "nelze
  posoudit" by their premise (six options). After R1: green but for the V9 notification (expect-failed by D3).
- bc-ambassador: green on C++. **Red on rows** today at Ask (A1: no option), expect-failed by R1; A2 "nelze posoudit" by its
  premise (the option). Green after R1.

**Split across worlds:** yes. Each card is one file run on a C++ world and on a rows world; the runs share nothing. **Within one
world:** the cards share the arena but no unit (bc-ambassador's landing point is 11.3 yd from Trixy): run them one after the other
on one world, bc-vendor first. **No cut into sub-cards:** each card is already one subject and under 2 min.

### 5.1 Card spec

Build them with a generator `test-cases/Bloody-Coins/bc_cards.py` that copies, as they stand, the bag scan `bag` (`BAG_COUNT`,
`trtcount`) of `test-cases/Gnomeregan/gn_cards.py`, the `.list auras` read `self_auras` / `ult_has` / `ult_not` of
`test-cases/Stratholme/st_cards.py`, the notification record (`UI_ERROR_MESSAGE` and `CHAT_MSG_SYSTEM` into `trtNt`) of
`test-cases/Hinterlands/hl_cards.py`, the `gps_probe` of `test-cases/Blackrock-Spire/bs_cards.py` (`TargetUnit('player')` first,
then `.gps`, then a plain wait) and the gossip reads (`GetGossipText()`, `GetGossipOptions()`, `SelectGossipOption(n)`) of the
newer zone generators.

Each card's `[card]`:
- `dungeon = "Bloody-Coins"`, `family = "bc"`, `suites = ["Bloody-Coins"]`, `covers = ["modules/mod-event-bloody-coins/"]`;
- `depends` = `core:modules/mod-event-bloody-coins/`, the rows update `rows:<stamp of bc-rows>` (once R1 has its dated update), and
  `trt:crates/trt/`;
- a header comment naming the C++ run (i1 / i2 / w2), the rows run (i3 / w1), the absent world proof (W2), the `expect_fail`s (R1
  and D3 on i3 / w1) and the lead faction line (`Lead faction: One (Alliance): Trixy is neutral to both factions` /
  `Lead faction: One (Alliance): Fergus is the Alliance Fight Promoter`);
- `trash = "none"` with the reason: nothing hostile stands within 90 yd of the landing point.

Quotes cite the row ids. English text. No task ids in code comments.

Rules every card keeps:
- **Setup = the shortest legal way to the subject**: `.gm on`, `.god on`, one `.go creature`, wait 8 s; the subject targeted by
  name (a frame late, then re-read); premises by `.npc info`; `ClearTarget()`; `.gm off`, then **2 s before any `seen` / `gone`
  check** (a GM is sent objects a player is not; they leave the client only at the next visibility pass).
- **No `.event start`**: no card needs event 33 (1.6); a forbid on the announce is not needed either.
- **benilla is the client**: the pages 90004 and 90316, the option texts and the notification as the client shows them are
  assumptions until a first run records them; every quote of a text says "benilla, unverified" until then (7.1).
- **A chat forbid needs a chat line in its window**: every step with a forbid ends with a `gps_probe` before its last mark. Windows
  close on the end mark.
- **No `wait_for` on a line one mode may never produce**: the notification never comes on a rows world, the option list not today;
  every window is a clock window from the act's mark.
- **Played where a player can**: the dialogs by the click, the picks by `SelectGossipOption`, the teleport by the pick.
- **Every window hangs on a mark set by the act and ends inside its step.**
- Do not run between 02:00 and 03:00 (event 152's map-0 console errors).

Per card (played by One, 4.1):
- **bc-vendor** (Trixy 2562353). Lead faction: One (Alliance), because Trixy is neutral to both factions.
  - Setup: `.go creature 2562353`; `TargetByName('Trixy Gollavix')`: alive, within 6 yd; `.npc info` "Faction: 1690." and
    "npcFlags: 1."; `.npc aiinfo` recorded (W2); the bag scan `bag c0` and, if it is not 0, a Lua-built `.additem 50015 -<n>`
    (FALLBACK, a leftover of an aborted run; lab point 7.7), then a second scan "bag c0b 50015=0 end" as a premise; `.list auras`
    on One without 2379 and 12174-12179 (a premise; `.unaura` each first, FALLBACK); the notification record armed; `.gm off`.
    `forbid_err` from Setup.
  - Broke (0 coins, V1, V9): One opens her dialog (mark h). Premise: a gossip frame within 3 s. Checks: `GetGossipText()` 90316
    (V1, unverified); `GetGossipOptions()` six options, the second "Stamina (30 minutes): 3 Bloody Coins" (V1, unverified). One
    picks option 2 (Stamina, mark f1). Checks: the notification record holds "Not enough Blood Coins." in f1..f1+3 (V9; `expect_fail`
    i3 / w1: R1, then D3); bag scan at f1+2 "50015=0 end"; `.list auras` at f1+2 without "id: 12178 "; a forbid wire `spell 14867
    by 50015` in f1..f1+4 ending on a `gps_probe`. Recorded: `GossipFrame:IsVisible()` at f1+1 (V10). `CloseGossip()`.
  - Short (2 coins, V9's threshold): `.additem 50015 2` on One (`TargetUnit('player')` first; FALLBACK, setup: the coin source is a
    core PvP kill). One opens the dialog again and picks option 2 (mark f2). Checks as Broke, with the bag scan "50015=2 end".
    `CloseGossip()`.
  - Buys (V2-V8, V14): `.additem 50015 14` (FALLBACK as above; the scan "50015=16 end" as a premise). Six rounds k = 1..6 in the
    option order (Speed first, so its 15 s aura is read in time): One opens the dialog, picks option k (mark bk). Checks per round:
    wire `spell 14867 by 50015` in bk..bk+3 (V14); `GossipFrame:IsVisible()` nil at bk+1 (V8); bag scan at bk+2: 15, 12, 9, 6, 3, 0
    (V2-V7); `.list auras` at bk+2 with "id: 2379 ", "id: 12178 ", "id: 12176 ", "id: 12174 ", "id: 12179 ", "id: 12177 " in turn
    (V2-V7). The premise of each round: a gossip frame within 3 s.
  - Restore: `CloseGossip()`; `.unaura` 2379 and 12174-12179 on One; the bag scan and a Lua-built `.additem 50015 -<n>` when it is
    not 0. Nothing else to undo (no summon, no event).
- **bc-ambassador** (Fergus, summoned). Lead faction: One (Alliance), because Fergus is the Alliance Fight Promoter.
  - Setup: `.go creature 2554874` (the spectator's spot in the stands, 1.2); `.npc summon 80927` (FALLBACK, setup: no Promoter is
    spawned in any world row, A5), wait 2 s; `TargetByName('Fergus')`: alive, within 3 yd; `.npc info` "Faction: 12." and "npcFlags:
    1."; a `gps_probe` (s0): X and Y within 3 yd of (-13252.1, 265.14), so the start is 50 yd from the landing point; `.gm off`.
    `forbid_err` from Setup.
  - Ask (A1, A2): One opens Fergus's dialog (mark h; the summon has no DB guid: by the target, lab point 7.6). Premise: a gossip
    frame within 3 s. Checks: `GetGossipText()` 90004 (A1, unverified); `GetGossipOptions()` exactly one option "Take me to the
    arena!" (A1). One picks it (mark t). Checks: `GossipFrame:IsVisible()` nil at t+2 (A2); a `gps_probe` at t+3: "Map: 0", X and Y
    within 3 yd of (-13233.06, 218.71) (A2; `expect_fail` i3 / w1: R1).
  - Restore: `.gm on`; `.go creature 2554874`; `TargetByName('Fergus')`, `.npc delete` (the summon unsummoned); a forbid wire `seen
    80927` over the 3 s after a `.gm off` and the visibility pass, ending on a `gps_probe` (Fergus is gone).

## 6. Open checks (the lab, read-only)

Eight points (seven SELECT groups and one log read). Answer per world in the port notes, then a
section 9.x here. Points 1, 2 and 3 decide whether a world can run the cards.

1. The templates as each world has them (1.1, 4.1):
   ```sql
   SELECT `entry`, `name`, `subname`, `level_min`, `faction`, `npc_flags`, `gossip_menu_id`, `ai_name`, `script_name` FROM `creature_template` WHERE `entry` IN (50015, 80926, 80927);
   ```
   Expected: as `ctb` / `w0510` / `w0518`: 50015 faction 1690, 80927 faction 12, 80926 faction 29; `npc_flags` 1, `gossip_menu_id`
   0, `ai_name` '' for all three; scripts 'npc_arena_vendor', 'npc_arena_ambassador' twice.
2. The spawns and any event tie (1.2, A5, G3):
   ```sql
   SELECT `guid`, `id`, `map`, `position_x`, `position_y`, `position_z`, `spawntimesecsmin`, `spawntimesecsmax`, `movement_type` FROM `creature` WHERE `id` IN (50015, 80926, 80927) OR `guid` = 2554874;
   SELECT * FROM `game_event_creature` WHERE `guid` IN (2562353, 2554874);
   ```
   Expected: 2562353 at (-13239.2, 228.144, 33.2431); 2554874 (entry 50017) at (-13252.1, 265.141, 33.2318); no 80926 / 80927; no
   event row.
3. The gossip rows (D1, D6, R1's block):
   ```sql
   SELECT `entry`, `text_id` FROM `gossip_menu` WHERE `text_id` IN (90004, 90316) OR `entry` BETWEEN 5501601 AND 5501699;
   SELECT `menu_id`, `id`, `option_text` FROM `gossip_menu_option` WHERE `menu_id` BETWEEN 5501601 AND 5501699;
   SELECT `ID` FROM `npc_text` WHERE `ID` IN (90004, 90316);
   ```
   Expected today: no menu, no option; both pages present.
4. The coin and its uses (C2, C3):
   ```sql
   SELECT `entry`, `name`, `bonding`, `stackable` FROM `item_template` WHERE `entry` = 50015;
   SELECT 'npc_vendor', COUNT(*) FROM `npc_vendor` WHERE `item` = 50015 UNION ALL SELECT 'creature_loot', COUNT(*) FROM `creature_loot_template` WHERE `item` = 50015;
   SELECT `entry`, `Title`, `ReqItemId1`, `ReqItemCount1` FROM `quest_template` WHERE `entry` IN (50215, 50220);
   SELECT 'qr', `id`, `quest` FROM `creature_questrelation` WHERE `quest` IN (50215, 50220) UNION ALL SELECT 'ir', `id`, `quest` FROM `creature_involvedrelation` WHERE `quest` IN (50215, 50220);
   ```
   Expected: bonding 1, stack 200; 0 and 0; the two quests with 100 and 250 coins; no relation.
5. The events (G1-G3; **nothing left running**):
   ```sql
   SELECT `entry`, `start_time`, `end_time`, `occurence`, `length`, `description`, `disabled` FROM `game_event` WHERE `entry` IN (16, 33, 50);
   -- the characters database:
   SELECT * FROM `game_event_status` WHERE `event` = 33;
   ```
   Expected: as `ge:47`; no status row for 33 (if one is there, someone started it by hand: say so, and `.event stop 33` by the
   maintainer).
6. The id block free in each world (R1):
   ```sql
   SELECT 'cond', COUNT(*) FROM `conditions` WHERE `condition_entry` BETWEEN 5501601 AND 5501699 UNION ALL SELECT 'gossip_scripts', COUNT(*) FROM `gossip_scripts` WHERE `id` BETWEEN 5501601 AND 5501699 UNION ALL SELECT 'generic', COUNT(*) FROM `generic_scripts` WHERE `id` BETWEEN 5501601 AND 5501699;
   ```
   Expected: 0, 0, 0.
7. The spells (S1, V14):
   ```sql
   SELECT `entry`, `name`, `durationIndex`, `effect1`, `effectApplyAuraName1`, `effectBasePoints1`, `effectImplicitTargetA1` FROM `spell_template` WHERE `entry` IN (2379, 12174, 12176, 12177, 12178, 12179, 14867);
   ```
   Expected: as `st` (durations 15 s and 30 min).
8. The world log at start (W1): `ldr:21` on i1 / i2 / w2; on i3 / w1 no module line (or `ldr:17`) and a "Script not found" line
   (or none) for `npc_arena_vendor` and `npc_arena_ambassador`; record what each says.

## 7. Notes for the first runs, lab questions

1. **The texts:** pages 90316 and 90004, the six option texts and the Promoter's option as One sees them. Set the quotes from the
   first runs and drop "unverified".
2. **The notification:** whether trt's record holds "Not enough Blood Coins." on C++ (Hinterlands read its notifications on C++ by
   the same hook); its event (UI error or system message).
3. **The window after a failure** (V10): open or closed on each mode; whether a stale re-click (V11) closes it on C++ (not played,
   one manual try for the record if cheap).
4. **The auras:** the `.list auras` lines for 2379 and 12174-12179; whether the six stack (all six present at the end of Buys);
   whether Speed is still on at b1+2.
5. **The visual:** the wire form of Trixy's 14867 (`spell 14867 by 50015`, a triggered self-cast: the cast line only).
6. **Fergus:** whether `.go creature 2554874` lands in the stands on open floor; how One opens a summon's dialog (no DB guid: the
   target, or the guid from `.npc info`); that `.npc delete` removes the summon and nothing else.
7. **The coins:** that `.additem 50015 -<n>` built in Lua removes a leftover (it needs the full count, `Cmd:1496-1501`); the bag
   scan's count after each buy.
8. Anything else that comes in: every `attack start by` line, and Short John Mithril 14508 (event 16) if seen during a run
   (recorded; he is 124 yd off).
9. A free bag slot on One (the coins are one stack).

## 8. Coverage check (Opus)

Independent inventory of the module (2 names, 4 hooks, 156 + 22 lines of C++, the README and the conf) against the world rows on
fork/1181dev d469e4a28 and the core gossip and game event code.

### 8.1 Every row to its card

Read by a card: V1, V2, V3, V4, V5, V6, V7, V8, V9, V14 (bc-vendor); A1, A2 (bc-ambassador).

No card: M: W1 (log read, 6.8); E: W2 (recorded), V15, A3, A4, A5, C2, C3, G1, G2, G3, S1; U: W3, V10 (recorded), V11, V12, V13,
C1.

### 8.2 Module defects and rows defects

The module defects are a fix on a branch off fork/1181dev (`fix/bc-module`), and none changes what a card judges; each is a
gameplay note or a clean-up that needs a decision before any change (the C++ is the reference until proven wrong). No timer and no
stored creature or player pointer: no dangling-pointer risk, and nothing for R1 to copy instead.

1. **Low.** `bc:48-51` (and the five others): a buy with too few coins returns false without closing the window. The core cleared
   the menu before the hook (`SM:4825-4941`), so the window shows six options that no longer exist: a re-click reads action 0 and
   only closes (`bc:135-136`), even with enough coins by then. Fix: `CLOSE_GOSSIP_MENU` (or re-send the menu) before the return.
2. **Low.** `bc:43-46` (and the five others): the coins are destroyed and saved before the buff cast, and the cast's result is not
   checked: a refused cast eats the coins. Fix: cast first, and destroy only when it returned `SPELL_CAST_OK`.
3. **Trivial.** `bc:50` (and the five others): the notification says "Blood Coins"; the item is "Bloody Coin". Fix: the wording.
4. **Low (content).** `bc:143-147`: `npc_arena_ambassador` is registered, but neither Promoter (80926, 80927) has a spawn in any
   world row: the script is dead in the world as shipped. Fix: spawn rows for Fergus and Goroth (a design question: where), or
   drop the script.
5. **Low.** `bc:17-23`: the teleport has no gate: a player in combat, of any level, is moved to the arena at once (an escape from
   any fight near a Promoter). Fix: refuse in combat (and a level floor if wanted).
6. **Trivial.** `bc:37-133`: six copies of one block; `bc:145-146` registers the Promoter's hooks with `&` and `bc:151-152` the vendor's without. Fix: one
   table of (action, coins, spell) and one block.
7. **Doc.** `readme`: "the core gives the creatures their `ai_name`" (true, but the point is that their gossip goes dead and no
   coin can be spent); the module is named an event but hooks no game event (event 33 is empty); the README carries a task token.
   Fix: say what an unloaded module leaves, name R1 once it exists, drop the token.

A core note (not counted, not this module's): `GE:94-96` sets the end of a hand-started event to start + `length`, where `length`
is in minutes: a `.event start 33` stays active 30 days instead of the 2592000 minutes the row says, until `.event stop`.

Rows defects: **2**. R1 in one rows wip package `bc-rows` (none exists on fork/1181dev, in `sql/d6`, in `sql/wip_updates` or under
trt `Claude outputs/d6-wip/`). The ids: **5501601-5501699**. Checked: no `\b55016[0-9]{2}\b` in `sql/`, `modules/` or `src/` on
fork/1181dev (the highest `5501xxx` in `sql/` is 5501399); no `test-cases/*/SHEET.md` names a `55016xx` id (the claims nearby are
Moonglade 5501201-5501299 and Silithus 5501301-5501399, 5501401-5501499 and its overflow 5501501-5501566); no package under
`d6-wip/` uses one; every id stays at or below 16777215 (`gossip_menu.entry`, `gossip_scripts.id` and `condition_entry` are
mediumint). Inside it: menus **5501601** (Trixy) and **5501602** (the Promoters); conditions **5501603** (CONDITION_ITEM 2, 50015,
1) and **5501604** (CONDITION_ITEM 2, 50015, 3); gossip scripts **5501611-5501616** (the six buys) and **5501621** (the teleport);
5501605-5501610, 5501617-5501620 and 5501622-5501699 spare. **No quest scripts** (the module touches no quest). One dated update in
`sql/database_updates/world/` (the next free stamp at build time), a copy in `sql/d6/bloody_coins_as_rows.sql` and its restore
file; each id deleted before it is inserted; the template updates guarded by `script_name` ('npc_arena_vendor' /
'npc_arena_ambassador') and `gossip_menu_id = 0`. Described here in prose; the SQL is the wip step's.

- **R1 (high): no rows for either gossip** (D1, D2, D6; D3 and D5 per their decisions). The package:
  1. `creature_template.gossip_menu_id`: 50015 -> 5501601; 80926 and 80927 -> 5501602 (inert on a C++ world, 1.8).
  2. `gossip_menu` 5501601 on the existing page **90316**, 5501602 on the existing page **90004** (both `npc_text` rows exist,
     `nt:54`, so `LoadGossipMenus` keeps the menus).
  3. `gossip_menu_option` 5501601, ids 0-5: icon 3 (trainer), the six C++ texts (`bc:27-32`), `option_id` 1 (GOSSIP),
     `npc_option_npcflag` 1, `action_menu_id` 0 (the window stays, as the C++ leaves it on a failure; a buy closes it from its
     script), `action_script_id` 5501611-5501616, no condition (the C++ shows all six always).
  4. `gossip_menu_option` 5501602, id 0: icon 0 (chat), "Take me to the arena!", `option_id` 1, `npc_option_npcflag` 1,
     `action_menu_id` -1 (close, as the C++), `action_script_id` 5501621.
  5. Each buy script (5501611 Speed with condition 5501603; 5501612-5501616 Stamina, Intellect, Agility, Strength, Spirit with
     5501604): step 1 TERMINATE_CONDITION 32 with `SF_TERMINATECONDITION_WHEN_FALSE` on the coin condition (too few coins: the
     script ends with nothing done, V9); step 2 REMOVE_ITEM 40 (50015, 1 or 3); step 3 CAST_SPELL 15 of 14867 by Trixy on herself
     (V14); step 4 CAST_SPELL 15 of the buff (2379, 12178, 12176, 12174, 12179, 12177) by the player on himself, triggered (the
     sources swapped: the gossip script's source is the creature, `P:14415-14420`; Trixy's faction 1690 is not friendly enough to
     cast a single-friend buff on a player, so the player must be the caster); step 5 CLOSE_GOSSIP 187 (V8). The order of steps 2
     and 4 copies the C++ (D10).
  6. The teleport script 5501621: TELEPORT_TO 6, map 0, (-13233.059570, 218.713669, 31.868229), o 1.079525, the sources swapped so
     the player moves (TELEPORT_TO moves its source).
  7. Wip checks: the swap flags of CAST_SPELL and TELEPORT_TO from a gossip script; that a GOSSIP option with `action_menu_id` 0
     leaves the client window open after a failed buy; that the conditions read the player as the target; on i1, that the menus
     never show (the scripts answer first).
  - Not copied: the notification (D3: no script command sends one; **the exact core request:** a script command in a spare slot
    188-191, "SEND_NOTIFICATION: send the target player (or the source when it is one) `SMSG_NOTIFICATION` with the text of
    `broadcast_text` `datalong`", the need N18 of the core short list; with it, a step before step 1 under the negated coin
    condition sends a new broadcast text "Not enough Blood Coins."); the immediate save (D4, accepted; a "save now" flag on
    REMOVE_ITEM would be the core request if DECISIONS 6 goes the other way); the stale-window quirk (D5).
  - **What rows cannot express here:** only the notification and the immediate save. The module has no game event hook, so the
    "event" needs nothing from the rows (G1).
- **R2 (low, not the module's): the coin quests 50215 and 50220 have no giver and no ender** (`qt:170`): 100 and 250 coins for an
  item no one can ever turn in. A data clean-up outside this package (DECISIONS 8).
- Post-check: on a rows world Trixy shows page 90316 with six options and a summoned Fergus page 90004 with one; bc-vendor and
  bc-ambassador turn green with the same windows and their R1 `expect_fail`s are lifted (V9's notification stays expect-failed
  until the core command exists).

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | V1 on no or other options (rows today); V2-V7 on a bag count that does not drop by 1 or 3, or no aura; V8 on a window left open; V9 on a coin taken, a buff, a visual or no notification; V14 on no `spell 14867 by 50015`; A1 on no option; A2 on a `.gps` away from the landing point or a window left open |
| 2. GM-set vs played | (the character: 4.1) played: the dialogs, the picks, the teleport; GM-set: the hops, god mode, the coins (`.additem`, FALLBACK: a core PvP kill is the only source), Fergus (`.npc summon`: no spawn exists), the reads, the Restore |
| 3. places a player cannot reach | none: Trixy's gallery and the stands are open; Fergus exists nowhere for a player (A5, item 4) |
| 4. which world | no in-card proof (W2: the same AI class on both); the lab's dispatch, as Shadowfang Keep |
| 5. shortcut kills | none: nothing is fought |
| 6. anchored windows | `h`, `f1`, `f2`, `b1`-`b6`, `t`, each set by the act and inside its step; clock windows only (no `wait_for`) |
| 7. scaled | none (the real prices and the real buffs; the 30 min buffs are read at once, not waited out) |
| 8. what the card does not see | the E and U rows (section 3); the window after a failure (recorded); the save; the coin source; items 1-7 |
| 9. console errors | `forbid_err` from Setup; none expected on C++ ("Script not found" on a rows world is the start's, before the run) |
| 10. staleness | `depends` = `core:modules/mod-event-bloody-coins/`, `rows:<stamp of bc-rows>`, `trt:crates/trt/` |
| 11. Setup does only its subject | one hop (`.go creature 2562353` / `2554874`), the premises, `.god on`; the coins and Fergus as the only GM-made subjects; no clear (nothing hostile), no event start |
| 12. the lead's faction | One (Alliance): Trixy neutral, Fergus the Alliance Promoter (4.1); Goroth by reading (A4) |

## DECISIONS (for the reviewer; the default first)

1. The lead faction and Goroth.
   - Default: **One** (Alliance) for both cards; Goroth (Horde) is E by reading (A4: the same code, the same R1 menu).
   - Alternative: a Horde twin `bc-ambassador-horde` with Orko and a summoned Goroth.
2. The coin premise.
   - Default: `.additem 50015 <n>` (a GM premise, FALLBACK): the coin source is the core's arena PvP kill (C1), not this module.
   - Alternative: a two-character card in which One kills a flagged Horde bot in the arena (C1 measured too; a core card, not this
     module's).
3. The Promoters' reach (A5, item 4).
   - Default: card Fergus by a GM summon (the script is registered and R1 copies it), and note item 4.
   - Alternative: declare the script dead content: A1 and A2 become E by reading, no bc-ambassador, R1 still copies the menu.
4. The window after a failure (V10, V11, D5, item 1).
   - Default: a note; R1 leaves the window open with `action_menu_id` 0 as the C++ does; the stale re-click differs (recorded, U).
   - Alternative: fix the module (close on a failure) and R1 closes too (a CLOSE_GOSSIP step before the terminate under the
     negated condition): D5 closes as equal and V10 becomes a judged check.
5. The notification on rows (V9, D3).
   - Default: a judged clause on C++, with an `expect_fail` on i3 / w1 naming the core notification command until it exists.
   - Alternative: recorded only on both modes (as Hinterlands D11).
6. The immediate save (V12, D4).
   - Default: accepted: a player cannot see it; the next periodic save or logout writes the coins.
   - Alternative: a "save now" flag on REMOVE_ITEM in the core, used by R1.
7. Module defects 2-7.
   - Default: notes; the cards never meet them.
   - Alternative: fix the module (items 2 and 5 change behaviour) and copy each fix to the rows in the same package.
8. The coin quests (R2).
   - Default: leave them (not the module's); noted here only.
   - Alternative: a data clean-up outside this package (relations for a giver, or the quests deleted).
9. Event 33.
   - Default: no card, no `.event start`, nothing in R1; open check 6.5 that it is not running.
   - Alternative: delete or disable the empty event row (not the module's).

## Counts

30 mechanic rows: M 13, E 11, U 6. 12 of the 13 M are read by a card; W1 has none (a log read).

| Class | Rows |
|---|---|
| M (13) | W1, V1, V2, V3, V4, V5, V6, V7, V8, V9, V14, A1, A2 |
| E (11) | W2, V15, A3, A4, A5, C2, C3, G1, G2, G3, S1 |
| U (6) | W3, V10, V11, V12, V13, C1 |

D: 10:

| Class | Count | D |
|---|---|---|
| open | 2 | D3, D5 |
| module wrong | 0 | |
| rows wrong | 3 | D1, D2, D6 |
| accepted | 1 | D4 |
| equal on both | 4 | D7, D8, D9, D10 |

Module defects: 7 items: low 4 (items 1, 2, 4, 5), trivial 2 (items 3, 6), doc 1 (item 7); plus one core note (not counted). No
dangling-pointer risk (no timer, no stored pointer). Rows defects: 2 (R1 high, R2 low and not the module's). Rows wip: **needed** (R1,
one package `bc-rows`, ids 5501601-5501699, no quest scripts; core request: a notification script command).

Old cards: none of the module's (section 2).

Open checks: 8 (6.1-6.8).

New cards: 2, both led by One (Alliance):

| Folder | Cards |
|---|---|
| `Trixy-Gollavix` | bc-vendor |
| `Fight-Promoter` | bc-ambassador |
