# Easter (the Holiday Cache 92010 and Gizbert Eggwell 60150): the audit sheet

Opus 5.5 (the coverage check of the event module). Same structure as `test-cases/Fireworks-Show/SHEET.md` (the newest event
sheet), with the style of `Scourge-Invasion`, `Elemental-Invasions`, `Bloody-Coins` and `Snowball`. the owner’s rule: an event
is done like a dungeon, by its module and not by the flat cards; measure the C++ first, then make the rows identical (rows that
differ from the C++ are a rows defect unless the C++ is proven wrong). This is an EVENT module (board decision). Row ids
(W1, O2, G3 ...) are cited in the quotes of the cards to be generated; D-numbers are the parity differences of section 1.7.

It covers the whole module `modules/mod-event-easter` (formerly `mod-easter-egg-loot`): **two registered names** on legacy
`Script` structs, `item_easter_egg` (`pItemUseSpell`, the Holiday Cache 92010) and `npc_egg_hunter` (`pGossipHello` /
`pGossipSelect`, Gizbert Eggwell 60150). No AI struct, no timer, no event, no spawn. Its whole behaviour: using a Holiday Cache
rolls one item of a 56-item pool (weights from the shop prices), stores it with `Player::AddItem`, destroys the egg and writes a
**loot ledger** record (`character_egg_loot` and the core's in-memory `playerEggLoot`); a full bag gives "Try again!" and keeps
the egg. Gizbert lists one gossip option per unrefunded ledger record whose item the player still carries ("<item> -> 40
tokens"); picking one destroys the item and adds 40 shop tokens to the account.

**The module owns neither the ledger nor the refund on death.** The core holds `playerEggLoot` / `currentEggId` (`W:1950-1953`),
loads them once at start (`W:1955-1972`, called at `:2546`), audits them against `shop_logs` at start (`W:1866-1948`), and pays a
hardcore character's death (`P:5933-6043`) and a hardcore character's deletion (`P:5465-5538`) from them. Those are core
mechanics read here because the owner names the hardcore death refund as a card, and because the rows twin writes the same
ledger (G22-G24, `docs/b297-generic-core.md`).

**Count:** 32 mechanic rows: M 9, E 17, U 6. **Cards: 4** new, single for both modes, prefix `eg-` (free in `test-cases/`,
`MAP.tsv` and the flat cards), all led by **One**: eg-open, eg-refund, eg-bags, eg-death. **Old cards: 2** (b297, b297q), both
green on both modes (2026-10-25); carried by the four and retired 2026-11-23, when all four were green once per mode. **Rows today**
(fork/1181dev, the module's `sql/easter_as_rows.sql`): Gizbert's gossip menu 6015000 (text 64000, one option of type 19), the
item script 92010 (one CREATE_ITEM with flags 7, datalong4 92010, fail text 6471) and the reference loot 9201000 (the 56 items).
**Equal by reading** for the gossip and the use; the 56 weights checked against 1181dev's `shop_items`: **56 / 56 equal**. **D: 14**
(open 3, equal on both 11; rows wrong 0, module wrong 0, accepted 0). **Module defects: 5 items** (medium 1, low 2, open 1, doc
1), plus 4 core notes and 1 world-rows note. **Rows defects: 0.** **No rows delta package** (block 5503901-5503999 checked free and
left unused). **Core needs: 1** (C1, a read-only GM view of a character's loot ledger) for eg-death; C2 only if the lab overlay
row of DECISIONS 2 is refused.

Research only: no run, no MySQL, no lab, no trt.exe. Live-only facts are open checks in section 6; lab questions in section 7.
Sources:

- **C++** = `modules/mod-event-easter/` on fork/1181dev **629727d39** (= fork/fix/mod-event-easter, the rename, at the read), read by
  `git show`. This worktree is tc/easter-sheet off fork tc/cards-new-way 52e008aa5.
  - `ees` = `src/event_easter.cpp` (216):
    - `ees:11` `GOSSIP_REFUND_EGG_ITEMS` 64000 (the menu text).
    - `ees:15-59` `GossipHello_EggRefundNPC`: for each record of `playerEggLoot[guid]`, `ApplyForAllItems` (no bank) looks for an
      item with the record's **item guid** that is not equipped (`:23-30`); unrefunded and found: `ADD_GOSSIP_ITEM(GOSSIP_ICON_MONEY_BAG,
      "<localized name> -> 40 tokens", GOSSIP_SENDER_MAIN, record id)` (`:34-49`), at most `GOSSIP_MAX_MENU_ITEMS` (32, `:51`);
      `SEND_GOSSIP_MENU(64000)` (`:56`).
    - `ees:62-93` `GossipSelect_EggRefundNPC`: the record by action = id (`:66`), the item by guid, not equipped (`:69-78`);
      unrefunded and found (`:80-86`): `DestroyItem`, refunded true, `shop_coins` +40, `character_egg_loot.refunded` 1; the record
      found: `SaveInventoryAndGoldToDB` (`:87`); always `CLOSE_GOSSIP_MENU` (`:90`).
    - `ees:96-200` `ItemUseSpell_easter_egg`:
      - `ees:98-177` static `weightedDrops` / `currentKey`, built once per process at the first open: the pool `:104-112` (56 items);
        on `CONFIG_BOOL_SEA_NETWORK` also 81239, 81240 (`:114-119`); per item `currentKey += ceil(10000 / Price)` from `shop_items`
        (`:121-127`, integer division: the `ceil` does nothing), else the hardcoded prices (`:129-158`): pets 13582, 50081, 69001,
        69002, 81152, 92016 100; 51700, 51891 150; shirts 92011-92014, 92019 250; socks 60982 300; the rest 300.
      - `ees:179-180` `urand(0, currentKey)` inclusive and `lower_bound`: the first item gets one extra value; 4554 values in all.
      - `ees:184` `player->AddItem(item)`; success (`:185-193`): `++currentEggId`, `preventCancel`, `DestroyItem` of the used egg, the
        ledger push, `INSERT character_egg_loot (id, guid, entry, item guid, 0)`, `SaveInventoryAndGoldToDB`; failure (`:195-196`):
        "Try again!" (a literal). Returns true (`:199`).
    - `ees:202-214` `AddSC_event_easter`: the two names, `RegisterSelf`.
  - `ldr` = `src/mod_event_easter_loader.cpp` (22): `mod-event-easter.Enable` (default true); off logs "[mod-event-easter] disabled
    by mod-event-easter.Enable -- no script registered", on logs "[mod-event-easter] the easter eggs' scripts registered from the
    module". `cnf` = `conf/mod-event-easter.conf.dist` (`Enable = 1`). `rdm` = `README.md` (45).
  - `asr` = `sql/easter_as_rows.sql` (372): `:18` 60150 `gossip_menu_id` 6015000; `:20-24` `item_scripts` 92010 (command 17
    CREATE_ITEM, datalong 9201000, datalong2 1, datalong3 7 = FROM_REFERENCE | LEDGER | ADD_ITEM, datalong4 92010, dataint 6471);
    `:26-30` `gossip_menu` (6015000, 64000); `:32-36` `gossip_menu_option` (6015000, 0, icon 6, ' -> 40 tokens', option_id 19,
    npcflag 1); `:38-372` `reference_loot_template` 9201000 group 1, 56 rows, chance = weight / 4554 * 100, 92019 at 0 (the
    remainder). Its header names D1-D4 (open, none accepted). `rst` = `sql/easter_restore.sql` (63): 60150 back to gossip 0 and
    the added rows deleted.
- **Core** on fork/1181dev:
  - `SM` = `src/game/ScriptMgr.cpp:5818-5839` `OnItemUseSpell`: a script found by name answers first; else, if `item_scripts` has
    the entry, `SetItemScriptItem` and `ScriptsStart` on the **next map script pass** (G22). `:5351` `OnGossipHello` (the script
    first, then the DB menu).
  - `SC` = `src/game/Maps/ScriptCommands.cpp:1329-1439` CREATE_ITEM 17 (G23): the roll of the reference (FROM_REFERENCE 0x1), the
    item to consume found first (`:1360-1390`; spell 50900 has charges 0, so not taken by the cast), `AddItem` (ADD_ITEM 0x4,
    `:1401-1402`), on failure the fail text and abort (`:1406-1418`), `DestroyItemCount` one (`:1420-1430`),
    `ClearItemScriptItem` (`:1432`), `RecordLootLedger` (LEDGER 0x2, `:1435-1436`).
  - `P` = `src/game/Objects/Player.cpp`:
    - `P:5465-5538` `DeleteFromDB` (charDelete_method 0, hardcore): the death-style refund on deletion.
    - `P:5909` `KillPlayer`; `P:5933-6043` the hardcore block: status DEAD, "YOU HAVE DIED.\nYou will be disconnected in 120
      seconds." (`:5937-5938`), the gravestone (`:5954`, `P:6046-6079`: a summoned "Grave of <name> (level 60)", 7200 min, in
      memory), the kick timer 300 s (`:5957`); the refund: N records, R refunded (`:5963-5976`); for each unrefunded `shop_logs`
      row of this character, in order: item 92010 with R and N left: 0, R-1, N-1; 92010 with N left: +40, N-1; 92010 else: its
      price; any other item: its price; every such row set refunded (`:5984-6022`); `shop_coins` += total; after the commit
      "%i tokens have been refunded to your account." (`:6039`), printed even for 0.
    - `P:9102-9141` `CastItemUseSpell`: `OnItemUseSpell` (`:9140`) only after a successful cast.
    - `P:10530` `ApplyForAllItems(func, inBank = false)`: inventory, keyring, bags; the bank only on request.
    - `P:14174-14175` option 19 shown with no checks; `P:14240-14250` the option row expands to one item per refundable record
      (`AddLootLedgerRefundOptions`); `P:14416-14420` the pick: `RefundLootLedgerRecord(sender)`, `CloseGossip`.
    - `P:24158-24180` `Player::AddItem`: any store failure prints "You don't have any space in your bags." (also for a unique item
      already carried).
    - `P:24182-24194` `FindLedgerItem` (guid, not equipped; **no entry check**), `P:24196-24205` `RecordLootLedger`, `P:24207-24227`
      `RefundLootLedgerRecord` (+`LOOT_LEDGER_REFUND_TOKENS` 40, `Player.h`), `P:24229-24266` `AddLootLedgerRefundOptions` (cap 32,
      sender = record id). `Player.h:2471` `IsHardcore()`: ALIVE, DEAD or HC60.
  - `W` = `src/game/World.cpp`: `CheckEggExploit` `:1866-1948` (writes `egglog.txt` once, comparing `character_egg_loot` with
    `shop_logs` 92010; called at `:2044`); `playerEggLoot`, `currentEggId` `:1950-1953`; `LoadPlayerEggLoot` `:1955-1972` (at `:2546`).
  - `Cmd` = `src/game/Commands/Commands.cpp`: `.balance <account> [coins]` `:15031-15075` (SEC_DEVELOPER; no coins: "Current coins
    on account %s is : %i"; coins: **adds** them, "Account %s now has %i coins."); `.shop refund <id>` `:15785-15815` (marks one
    `shop_logs` row refunded, no tokens); `.toggleinferno` `:15817-15830` (the selected player to HC60, "Inferno mode is now ON";
    again: IMMORTAL at 60 or ALIVE, "OFF"); `.shop log` `:15882-15958` (the selected player's account: "Current tokens on accouns
    %s : %i", then one line per row "... | (ID n) | <char> (GUID:g) spent p tokens on item i ([REFUNDED])"). `.die`, `.fear`,
    `.damage` refuse a hardcore target (`:2879`, `:2919`, `:3018`). `Chat.cpp:547` `.reload shop` (SEC_ADMINISTRATOR, world-wide).
  - `Shop` = `src/game/Shop/ShopMgr.cpp`: `RequestPurchase` `:157-190` (92010: refused at level 1, for a hardcore character under
    10, with item 50745; one pending request per account, guid and item: "Purchase in progress. Please wait."); `BuyItem` `:236-300`
    (no `shop_items` row: "BuyResult:itemnotinshop"; else coins - price, `INSERT shop_logs`, the in-memory entry, then
    `ShopSendItemTask` `:94-130`: `StoreNewItem` into the bags and "BuyResult:ok", or "BuyResult:bagsfulloralreadyhaveitem").
    `CH` = `src/game/Handlers/ChatHandler.cpp:1287-1380`: an addon message containing "TW_SHOP" and "Buy:<id>" (LANG_ADDON) asks
    for the purchase. `OM` = `src/game/ObjectMgr.cpp:~9961-10010` the `shop_items` loader (region filter, price 0 skipped).
- **Rows / world** = `sql/base/tw_world_*.sql` and `sql/database_updates/world/*.sql` on fork/1181dev, read as files:
  - `it` = item 92010: base 'Noblegarden Egg'; `20260505222630_world.sql` REPLACEs it as 'Holiday Cache' (display 12331, quality
    2, stack 1, spell 50900 on use, charges 0, bonding 1, "Happy Holidays!"); `20260614124739_world.sql` sets `script_name`
    'item_easter_egg' again. Spell 50900 'Dummy Spell' (dummy, self, instant); its other items (92090, 92110, 92210, 93092, 93093) do
    not use the script.
  - `ilt` = `item_loot_template` 92010: 56 rows at about 1.8 % each, **dead** (the item has no lootable flag; nothing opens it as
    loot).
  - `ct` = `creature_template` 60150 Gizbert Eggwell 'Egg-hunting Expert' (faction 35, npc_flags 1, gossip 0, EventAI,
    'npc_egg_hunter', level 42; re-REPLACEd by `20260510092659_world.sql`). **No spawn**, no `creature_ai_events`, no quest.
  - `nt` = `npc_text` 64000 ("Finding eggs is my specialty ..."); `bt` = `broadcast_text` 6471 'Try again!'.
  - `si` = `tw_world_shop_items.sql`: 40 of the 56 pool items have a row (region 0, price > 0); **92010 has none**, and no dated
    update adds one.
  - `game_event` 9 Noblegarden (2020, no spawns) and 28 Noblegarden (2024-03-30, 186 Brightly Colored Eggs 113768-113772): not the
    module's (1.8).
  - `item_scripts` exists since `20261024120000_world.sql` (G22). The rows 6015000 / 9201000 live only in the module's `asr` (no
    dated update).
- **Weights check** (this sheet, from `si` and `ees:121-158`): every one of the 56 chances in `asr` equals weight / 4554 * 100
  within 1e-6 (12303 shop 100 -> 100 + 1; 51700 150 -> 66; 81232 shop 80 -> 125; 80430 shop 2000 -> 5; 92019 the remainder
  0.8783 %). 40 from `shop_items`, 16 hardcoded; no pool item has two shop rows.

## 1. Inventory

### 1.1 Units, items, texts

| What | Entry | Rows | Notes |
|---|---|---|---|
| Holiday Cache | item 92010 | `it`, `asr:20-24`, `ilt` | the egg; a shop item on live (no `shop_items` row on the line) |
| Gizbert Eggwell | creature 60150 | `ct`, `asr:18-36` | the refund vendor; no spawn: a card summons him |
| the pool | 56 items (pets, mounts, shirts, socks) | `asr:38-372`, `si` | plus 81239, 81240 on the SEA network |
| menu text | npc_text 64000 | `nt` | the C++ and the rows send the same id |
| fail text | "Try again!" | `ees:196`, `bt` 6471 | a literal in C++, a broadcast text in rows |
| the ledger | `character_egg_loot` (characters DB), `playerEggLoot` (memory) | `W:1950-1972` | the core's; the module and G23 write it |
| the shop | `shop_items` (world), `shop_logs`, `shop_coins` (logon) | `Shop`, `Cmd` | the core's; the refunds pay into `shop_coins` |

### 1.2 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the loader's line at boot | `ldr` | none (module off) | the world log | E | D12 | open check 6.2 |
| W2 | `Enable = 0` registers nothing; both names find no script and the rows run | `ldr`, `SM:5818-5839` | `asr` | | E | equal | |
| W3 | under the loaded module the rows do nothing (a script found by name answers first, 1.9) | `SM:5818-5839`, `SM:5351` | `asr` | | E | equal | |

### 1.3 Opening the egg, "O" (`ees:96-200`; rows `asr:20-24`, `SC:1329-1439`)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| O1 | the use casts 50900 (instant dummy); the script runs only after a successful cast | `P:9102-9141` | the same call | | E | equal | |
| O2 | one item of the 56 per egg: exactly one "You receive item: [X]." and X in the pool | `ees:179-184` | `SC` FROM_REFERENCE + ADD_ITEM, `asr:38-372` | one loot line in 3 s; the bag diff is one item, in the 56 | M | D3, D4 | eg-open, eg-refund |
| O3 | the odds: weight 10000 / price (or the hardcoded price), the first item +1, 4554 in all | `ees:121-158`, `:179` | `asr` chances | needs thousands of opens | U | D2, D3 | (the weights check above) |
| O4 | the SEA pool adds 81239, 81240 | `ees:114-119` | none | the lab is not SEA (6.4) | U | D1 | |
| O5 | the used egg is consumed (one; the egg's stack size is 1) | `ees:189` | `SC:1420-1430` datalong4 | the egg count drops by one | M | D10 | eg-open |
| O6 | the ledger record: id `++currentEggId`, the item's entry and guid, unrefunded; the DB row; the inventory saved | `ees:188-193` | `SC:1435`, `P:24196-24205` | C1's view (one new record, X's entry); without C1 Gizbert's new option (G3) | M | D9 | eg-open (C1), eg-refund |
| O7 | full bags: "You don't have any space in your bags." and "Try again!", the egg kept, nothing created, no record | `ees:184`, `:195-196`, `P:24158-24180` | `SC:1406-1418`, `bt` 6471 | both lines once; egg count unchanged; no loot line; C1: no new record | M | D5, D8 | eg-bags |
| O8 | a unique pool item already carried: the same two lines, the egg kept | `P:24158-24180` | the same `AddItem` | the roll cannot be chosen | U | D8 | (item 2) |
| O9 | when the roll runs: in the use packet (C++), on the next map script pass (rows) | `ees:96` | `SM:5830-5835` | not separable in a 3 s window | E | D4 | |
| O10 | the weights are built once per process at the first open (a later price change is not seen) | `ees:98-177` | frozen at generation | | E | D2 | (item 5) |
| O11 | a failed rows open leaves the item-script record set (harmless: no other row consumes 92010) | none | `SC:1406-1418` before `:1432` | | E | D11 | |
| O12 | the static weights and `++currentEggId` are touched from map threads unsynchronised | `ees:98-177`, `:188` | `P:24196-24205` the same counter | | E | equal | (item 3) |

### 1.4 Gizbert Eggwell, "G" (`ees:15-93`; rows `asr:18-36`, `P:14174-14420`, `P:24182-24266`)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| G1 | Gizbert: no spawn, faction 35, gossip flag, EventAI with no events on both modes (the script has no `GetAI`) | `ct`, `ees:209-212` | `ct`, `asr:18` | `.npc summon 60150` (Setup) | E | D14 | |
| G2 | hello sends menu text 64000 | `ees:56` | `asr:26-30` | the gossip frame's text (`GetGossipText()`) starts "Finding eggs" | M | equal | eg-refund |
| G3 | one option per unrefunded record whose item is carried (bags, keyring, inventory; not bank, not equipped): "<name> -> 40 tokens", icon money bag | `ees:19-53` | `asr:32-36`, `P:24229-24266` | the option list after the open = the list before + "<X> -> 40 tokens" | M | D6, D7 | eg-refund |
| G4 | the cap: 32 options | `ees:51` | `P:24238`, `P:14251` | 33 opens | E | D7 | |
| G5 | an equipped or banked item gets no option | `ees:28` | `P:24182-24194` | the roll cannot be chosen (5 % equippable) | U | equal | |
| G6 | the item name is the session's locale | `ees:36-46` | `P:24249-24257` | enUS only | E | equal | |
| G7 | the pick: the item destroyed, the record refunded (memory and DB), `shop_coins` +40, the inventory saved, the frame closed | `ees:62-93` | `P:14416-14420`, `P:24207-24227` | `GOSSIP_CLOSED`; X gone from the bags; `.balance <acct>` = before + 40 | M | D6 | eg-refund |
| G8 | a refunded record's option is gone | `ees:32` | `P:24241` | hello again: the list = the list before the open | M | equal | eg-refund |
| G9 | a stale pick (the item gone since hello): nothing paid, the frame closes | `ees:80`, `:90` | `P:24216`, `P:14419` | | E | equal | |
| G10 | a reused item guid: an old record offers its own item's name against another item, and the pick destroys that item | `ees:28`, `:76` | `P:24190` (copied) | a guid reuse cannot be forced; the lab saw one (2.1) | U | equal (both wrong) | (item 1) |

### 1.5 The hardcore refunds and the shop, "H" (the core's, both modes)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| H1 | a hardcore death refunds every unrefunded shop row of the character: 92010 rows 0 / 40 / price by the ledger's R and N in order, other items their price; rows set refunded; "N tokens have been refunded to your account." | `P:5958-6043` | the same | the line's N = the Lua prediction from `.shop log` and C1; `.shop log` rows [REFUNDED]; `.balance` + N | M | D13 | eg-death |
| H2 | the death itself: status DEAD, "YOU HAVE DIED.", the gravestone, the kick after 300 s | `P:5933-5957`, `P:6046-6079` | the same | "YOU HAVE DIED." as the step's state | E | equal | |
| H3 | a hardcore character's deletion pays the same refund | `P:5465-5538` | the same | a lab character is never deleted | U | D13 | |
| H4 | the ledger is loaded once at start; an SQL change needs a restart | `W:1955-1972`, `:2546` | the same | | E | equal | (core note 1) |
| H5 | `CheckEggExploit` writes `egglog.txt` once at start | `W:1866-1948` | the same | | E | equal | (core note 2) |
| H6 | buying 92010: refused at level 1, hardcore under 10, with item 50745; one pending request | `Shop:157-190` | the same | One is 60 and not hardcore at the buy | E | equal | |
| H7 | the shop sells 92010 only with a `shop_items` row (none on the line) | `Shop:236-245`, `OM` | the same | "BuyResult:itemnotinshop" without the lab row | E | equal | open check 6.3 |

### 1.6 Under the module: nothing else

No struct holds a pointer (the hooks are stateless; the static weights hold item ids). No timer, no creature AI, no quest, no
spawn, no saved variable except the core's ledger.

### 1.7 Parity differences (D)

| D | What | C++ | Rows today | Class |
|---|---|---|---|---|
| D1 | the SEA pool | +81239, +81240 on `CONFIG_BOOL_SEA_NETWORK` | not carried | open (the lab is not SEA, 6.4; DECISIONS 4) |
| D2 | the weights' source | `shop_items` at the first open per process | frozen at generation | open (equal today: 56 / 56 against 1181dev; differs after a price change until `asr` is regenerated) |
| D3 | the odds' grain | integer weights of 4554 | float chances to 7 decimals | equal (error under 1e-6 % per item; no card can see it) |
| D4 | when the roll runs | in the use packet | the next map script pass | open (default: accept, DECISIONS 3; the 3 s window holds both) |
| D5 | "Try again!" | a literal | broadcast text 6471 | equal (enUS) |
| D6 | the option's sender / action | SENDER_MAIN, action = record id | sender = record id | equal (the client sees neither) |
| D7 | the cap | 32, own count | 32, the menu's count | equal (the menu has no other option) |
| D8 | the no-space path | `Player::AddItem` | ADD_ITEM 0x4, the same `AddItem` | equal |
| D9 | the ledger write | `ees:188-193` | `RecordLootLedger`, the same fields and counter | equal |
| D10 | the consume | `DestroyItem` (the whole stack) | `DestroyItemCount` one | equal (the egg's stack size is 1) |
| D11 | the item-script record after a failed open | none | left set | equal (no other row consumes 92010) |
| D12 | the world proof | the loader's line | no line | equal on both (W1) |
| D13 | the death and deletion refunds | the core | the core | equal on both |
| D14 | Gizbert's AI | EventAI, no events | the same | equal on both |

### 1.8 Other content (out of scope: world rows, not the module's)

- `game_event` 9 and 28 Noblegarden and the 186 Brightly Colored Eggs (113768-113772) of 28: world events with no script of the
  module (a later Noblegarden sheet, if any).
- `ilt`: 56 dead `item_loot_template` rows of 92010 (world-rows note, 8.2).
- The TW_SHOP addon's other requests (Balance, Categories, Entries) and `.shop` / `.balance` themselves: the core's shop; used by
  the cards as tools only.
- Spell 50900 on 92090, 92110, 92210, 93092, 93093: other items, no script of the module.

### 1.9 Under the loaded module (what `asr` does on a C++ world)

| Rows | On a C++ world | Why |
|---|---|---|
| `item_scripts` 92010 | never started | `item_easter_egg` answers first and returns true (`SM:5822-5823`) |
| `gossip_menu` 6015000 and its option 19 | never sent | `npc_egg_hunter`'s hello answers first (`SM:5351`) and its select (`ees:62`) |
| `reference_loot_template` 9201000 | never read | only the item script reads it |

Verdict: nothing doubles; `asr` may stand on every world. `rst` puts back the template's `gossip_menu_id` 0.

## 2. Existing cards (read)

| Card | Where | Touches | Verdict |
|---|---|---|---|
| b297 | fork `test-cases/_general/_events/b297/card.toml`; trt `Claude outputs/karty/test/b297.toml` | O2, O5, G2, G3, G7, G8, O7; S7 a 231 SELECT of `character_egg_loot` | green 6/6 on both modes (i1-20261025-103123 off, i2-20261025-103608 on); carried by eg-open, eg-refund, eg-bags; retire when they are green once per mode (fork card + the flat `b297.toml`) |
| b297q | fork `.../b297q/card.toml` + `sql/b297q_setup_logon.sql`, `sql/b297q_revert.sql`; trt `b297q.toml` | H1, H2 | green on (i2-20261025-110725 / 111418) and off (i1-20261025-114042), "340 tokens"; carried by eg-death; retire with it |

### 2.1 What the old cards needed by hand, and how the new ones avoid it

| Old setup | Why it was there | New card | How |
|---|---|---|---|
| b297q `b297q_setup_logon.sql`: INSERT two `shop_logs` rows (9000001, 9000002; 92010; price 300; @guid, @account) | the death refund pays only for shop rows | eg-death | two real purchases: `.balance <acct> 600` (GM), then the player's TW_SHOP "Buy:92010" twice. Needs the shop to sell 92010: a **lab overlay** `shop_items` row, once per lab world, not a step of the card (DECISIONS 2); without it C2 |
| b297q: `.reload shop` after the INSERT | the in-memory log | eg-death | not needed: `BuyItem` adds the in-memory entry itself. (`.reload shop` is world-wide and would race parallel cards) |
| b297q: DELETE One's `character_egg_loot` with the world stopped, then a restart | the expected total needs a known ledger, and the ledger is in memory, loaded only at start (H4) | eg-death | **C1**: the card reads the ledger (N, R) and predicts the total in Lua. **Cannot be avoided without C1**: no GM or player way reads or empties the ledger, and the slot's ledger grows with every run. Until C1 lands the old way stays, and then eg-death is **alone on its world** for the world restart (the in-memory ledger reload, DECISIONS 1) |
| b297q `b297q_revert.sql`: DELETE the two `shop_logs` rows | leftovers | eg-death | not needed: the death marks the card's own rows refunded; rows left unrefunded by earlier runs or other cards are marked at Setup by `.shop refund <id>` (GM) |
| b297 S7: a 231 SELECT of `character_egg_loot` | the record's refunded flag | eg-open, eg-refund | C1's view; without C1 the record is read through Gizbert's options (G3, G8) |
| b297: the account name from `.pinfo` (and "Account not exist: ADMIN") | `.balance` needs the slot's account | all | `.shop log` on the selected self prints the account name in its first line |

Lab history worth keeping (maintainer `tasks/trt.md`, the b297 runs of 2026-10-25): a stale record (Core Hound Pup, playerGuid 20)
matched a new Tabard of Fury through a reused item guid 103001406: G10, item 1.

## 3. Gap classes (every E and U line)

| Class | Rows | Why |
|---|---|---|
| unreachable by a card | O3, O8, G5, G10, H3 | a roll cannot be chosen; the odds need thousands of opens; a guid reuse cannot be forced; a lab character is never deleted |
| not on the lab | O4 | the SEA network (6.4) |
| equal by reading | W1, W2, W3, O1, O9, O10, O11, O12, G1, G4, G6, G9, H2, H4, H5, H6, H7 | the same code or the same core call on both modes; no clause can fall on one only |

## 4. Party

One character per card, alone, no bot party: nothing is fought except eg-death's killer, a summoned mob. The spot is the old cards'
(Dustwallow, `.go xyz -4708 -3727 54 1`, green twice); Gizbert is summoned there (`.npc summon 60150`, the only module
prerequisite: he has no spawn). Steps are judged with `.gm off`.

### 4.1 Character and faction

| Card | Lead | Why |
|---|---|---|
| eg-open, eg-refund, eg-bags, eg-death | **One** (level 60 Human Paladin) | Gizbert is faction 35 (friendly to both) with no spawn, and the egg is a shop item: the content has no faction; One by default (the lead-faction audit gave b297 / b297q One) |

## 5. Card plan (4 cards)

| Card | Title | Folder | Lead | C++ run | Rows run | Measures | Est |
|---|---|---|---|---|---|---|---|
| eg-open | Easter: open the Holiday Cache | `Alliance` | One | i1 | i3 | O2, O5, O6 (C1) | 2 min |
| eg-refund | Easter: the refund at Gizbert Eggwell | `Alliance` | One | i1 | i3 | O2, O6, G2, G3, G7, G8 | 3 min |
| eg-bags | Easter: full bags keep the egg | `Alliance` | One | i1 | i3 | O7 (O6 with C1) | 2 min |
| eg-death | Easter: the hardcore death refund | `Alliance` | One | i1 | i3 | H1 | 5 min |

One card per subject for both modes: no `-cpp` twin; every clause expects the C++ value. Expected: green on both (no D is
visible to a card). eg-refund opens its own egg (it cannot rely on eg-open's item: the slot reset restores the bags).

**Not with, alone:** each card plays the slot's One, its bags, its ledger and its account's tokens; two cards on one slot cannot
run at once anyway. Across worlds: eg-refund and eg-death are **not with each other or with themselves on the same slot account
on another world** while the worlds share a logon DB (6.5: `shop_coins` and `shop_logs` are the account's, not the world's).
**No card is alone on its world** (no global state: Gizbert is a per-card summon, the shop needs no reload, no event, no restart).
The one exception is the bridge of 2.1 / DECISIONS 1: eg-death without C1 is alone on its world for the world restart.

### 5.1 Card spec

Build them with a generator `test-cases/Easter/eg_cards.py` (the 56 pool ids embedded as a Lua table, copied from `ees:104-112`;
quotes cite the row ids). Each card's `[card]`: `dungeon = "Easter"`, `family = "eg"`, `suites = ["Easter"]`, `covers =
["modules/mod-event-easter/", "sql:world.item_scripts:92010", "sql:world.gossip_menu:6015000",
"sql:world.reference_loot_template:9201000"]`; `depends` = `core:modules/mod-event-easter/`, `core:src/game/Objects/Player.cpp`,
`core:src/game/Maps/ScriptCommands.cpp`, `trt:crates/trt/`; a header naming the C++ run (i1), the rows run (i3; why not i2 / w1:
the rows world must have the module off, 6.2), the world proof (W1, 230), the lead faction line (`Lead faction: One (Gizbert is
faction 35, the egg a shop item: no faction)`) and the not-with line. English text, no task ids in code comments, no eyes clause.

Common Setup (every card): `.gm on`, `.go xyz -4708 -3727 54 1`, 6 s; target self; `.shop log` (mark `sl0`): the Lua keeps the
account name (first line) and every row of One's guid. eg-refund and eg-death add `.npc summon 60150` (Gizbert 3 yd away).

**eg-open** (One):
1. **Setup** as above; `.additem 92010 1` (GM: the egg; the shop way belongs to eg-death); the Lua counts eggs and remembers the
   bag contents. With C1: the ledger view (mark `l0`).
2. **Open** (mark `o`): `.gm off`, 2 s; the Lua uses the egg (`UseContainerItem`). Within 3 s exactly one "You receive item: "
   line (O2); the bag diff is one new item, its id in the 56 (O2), the egg count one less (O5); no "Try again!" (forbid, 5 s).
   With C1: one new record, X's entry, unrefunded (O6).
3. **Restore**: `.gm on`; nothing else (the slot reset restores the bags; the record stays, as on live).

**eg-refund** (One):
1. **Setup** as above with Gizbert; `.balance <acct>` (mark `b0`, "Current coins on account ... is : B0"); `.additem 92010 1`.
2. **Before** (mark `h0`): `.gm off`, 2 s; the Lua talks to Gizbert (`{ click = guid }`), records the gossip text (G2: starts
   "Finding eggs") and the option list L0; closes.
3. **Open** (mark `o`): uses the egg; one loot line in 3 s, X in the 56 (O2).
4. **Offer** (mark `h1`): talks to Gizbert again: the list is L0 plus "<X's name> -> 40 tokens" (G3, O6). An extra new option
   beyond that one is recorded as item 1 (a reused guid), not judged.
5. **Refund** (mark `r`): picks X's option: `GOSSIP_CLOSED` within 2 s (G7); X gone from the bags (G7); `.balance <acct>`:
   "... is : B0 + 40" (G7, read on the chat line).
6. **Gone** (mark `h2`): talks to Gizbert: the list equals L0 (G8); closes. With C1: the record refunded.
7. **Restore**: `.gm on`; Gizbert is a temporary summon (`.npc delete` on him); the tokens stay (the account's, harmless).

**eg-bags** (One):
1. **Setup** as above; `.additem 92010 1`; `.additem 6256 120` (the old card's filler: fills every free slot; the Lua checks
   `GetContainerNumFreeSlots` is 0 for every bag, else cannot_judge). With C1: `l0`.
2. **Full** (mark `f`): `.gm off`, 2 s; uses the egg. Within 3 s "You don't have any space in your bags." and "Try again!" once
   each (O7); no "You receive item: " (forbid, 5 s); the egg count unchanged (O7). With C1: no new record.
3. **Restore**: `.gm on`; `.additem 6256 -120` (or the slot reset).

**eg-death** (One; needs C1, DECISIONS 1, and the lab `shop_items` row, DECISIONS 2):
1. **Setup** as above; for every unrefunded row of One's guid in `sl0`: `.shop refund <id>` ("marked as refunded"); `.shop log`
   again: no unrefunded row of One's guid (else cannot_judge). `.balance <acct> 600` ("now has").
2. **Buy** (mark `buy`): `.gm off`; the Lua sends the TW_SHOP addon message "Buy:92010", waits for "BuyResult:ok"
   (`CHAT_MSG_ADDON`), and once more; the eggs +2. `.shop log`: two new unrefunded rows "spent P tokens on item 92010" of One's
   guid (P = the lab row's price).
3. **Open** (mark `o`): uses one egg; one loot line (O2). C1 (mark `l1`): N records, R refunded. The Lua predicts the total T from
   the two rows in `.shop log` order and N, R (`P:5984-6022`); with an empty history T = 40 + P.
4. **Death** (mark `hc`): `.toggleinferno` with self selected ("Inferno mode is now ON"); `.modify hp 50`; `.npc summon 16125`
   (Unrelenting Deathknight, hostile, level 61) beside One; `.gm off`, `.god off`; the mob kills One ("YOU HAVE DIED.", the state).
   Within 5 s of it: "<T> tokens have been refunded to your account." (H1); a forbid on any other "tokens have been refunded" line.
5. **After** (within 60 s, before the kick): `.shop log`: both rows "([REFUNDED])"; `.balance <acct>`: (600 - 2P) + T (H1).
6. **Restore**: the slot reset restores `mortality_status` and the character (as b297q relied on); the mob despawns with the slot;
   the gravestone stays in memory until a restart (harmless, 7.3).

**Timers and scaling.** None: no timer in the module.

## 6. Open checks (the lab, read-only)

1. The rows world (i3): `asr` applied (60150 `gossip_menu_id` 6015000, `item_scripts` 92010, `reference_loot_template` 9201000 with
   56 rows) and the `item_scripts` table (`20261024120000_world.sql`).
2. The loader's line on i1 (on) and i3 (off), and i3's `mod-event-easter.Enable` (a repoint reinstalls conf.dist with Enable 1).
3. `shop_items` on i1 and i3: no 92010 row today (or the lab row once added); the 40 pool prices equal 1181dev's (else D2 differs
   on that world).
4. `CONFIG_BOOL_SEA_NETWORK` off on every lab world (D1).
5. Whether the lab worlds share one logon DB (`shop_coins`, `shop_logs`), which decides 5's cross-world not-with line.
6. One's `character_egg_loot` rows and unrefunded `shop_logs` rows on i1 and i3 today (the history eg-death must neutralise).

## 7. Notes for the first runs, lab questions

1. Does the card's Lua `SendAddonMessage("TW_SHOP", "Buy:92010", ...)` reach the server for One outside a party or guild, and does
   `CHAT_MSG_ADDON` show "BuyResult:ok"? (eg-death step 2.)
2. The kick: the line says 120 s, the timer is 300 s (`P:5938`, `:5957`); step 5 ends within 60 s.
3. The gravestone "Grave of One (level 60)" stays at the spot for 7200 min or until a restart; a second eg-death at the spot adds
   another.
4. Extra Gizbert options from stale records (item 1) are recorded, never judged.
5. The rows' roll is one map pass later (D4): every loot window is 3 s.

## 8. Coverage check (Opus)

### 8.1 Every row to its card

| Card | Rows |
|---|---|
| eg-open | O2, O5, O6 |
| eg-refund | O2, O6, G2, G3, G7, G8 |
| eg-bags | O7 |
| eg-death | H1 |
| none (E) | W1, W2, W3, O1, O9, O10, O11, O12, G1, G4, G6, G9, H2, H4, H5, H6, H7 |
| none (U) | O3, O4, O8, G5, G10, H3 |

### 8.2 Module defects, core notes, rows

**Module defects** (`ees`):
1. **The ledger matches an item by guid alone** (medium; G10). `ees:28` and `:76` (and the core's copy `FindLedgerItem`
   `P:24190`) never compare the item's entry with the record's: a reused item guid offers "<old item> -> 40 tokens" against
   another item, and the pick destroys that item for 40 tokens. Seen on the lab (2.1); on live only where item guids are reused.
   Fix: also require `item->GetEntry() == record.ItemId` in both (module and core, the same change; the rows need nothing).
2. **"You don't have any space in your bags." for a unique item** (low; O8): `Player::AddItem` gives that line for any store
   failure, so a player holding a unique pool item hears "no space" and "Try again!" and may re-roll. Fix: test `CanStoreNewItem`
   first and say why.
3. **Map-thread races** (low; O12): the static weights are built unsynchronised at the first open, and `++currentEggId` /
   `playerEggLoot` are touched from map threads (the core's `RecordLootLedger` copies it). Fix: build the weights at load and guard
   the ledger.
4. **The SEA pool is not in the rows** (open; D1, DECISIONS 4).
5. **Doc** (doc): `ceil` over an integer division (`ees:125`); the first item's extra value (`ees:179`); a price over 10000 would
   give weight 0 and overwrite the previous item's key (`ees:126`, not hit today); the weights frozen per process (O10, D2).

**Core notes** (not counted, not the module's):
1. The ledger is loaded only at start (H4): an SQL change to `character_egg_loot` needs a restart.
2. `CheckEggExploit` writes `egglog.txt` once (H5).
3. The death refund pairs by count, not by record (`P:5984-6022`): refunded records cancel the first shop rows, and a record from an
   egg not bought (a GM `.additem`) counts as a bought, opened egg.
4. "You will be disconnected in 120 seconds" against a 300 s timer (`P:5938`, `:5957`).

**World-rows note:** `ilt`, 56 dead `item_loot_template` rows of 92010 (the item is not lootable): harmless, not the module's.

**Rows defects: none.** The gossip and the use are equal by reading; the 56 chances equal the C++ weights.

**The rows package:** **no delta needed.** The R1 block **5503901-5503999** is checked free and stays unused: `git grep -E
'\b55039[0-9]{2}\b' fork/1181dev -- sql modules src` has no hit, no `test-cases/**` file on tc/cards-new-way names it, and no
package under `Claude outputs/d6-wip/` does (the highest 5503xxx there is 5503599). Item 1's fix is code (module and core), not
rows.

**Core needs** (smallest first):
- **C1: a read-only GM view of a character's loot ledger**, say `.shop ledger` on the selected player: one line per record (id,
  item entry, item guid, refunded) and the counts N, R. Needed by eg-death (the prediction, 2.1); it also lets eg-open, eg-refund
  and eg-bags read O6 directly. Without it eg-death keeps b297q's DELETE and restart.
- **C2 (only if DECISIONS 2 refuses the lab row): a GM grant of a shop purchase** (a `shop_logs` row and the in-memory entry for
  the selected player, item and price).
- Item 1's fix in `FindLedgerItem` (with the module's): a core change through the usual core path.

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

| # | Question | Answer for these cards |
|---|---|---|
| 1 | can a check fall? | yes: a missing loot line, an item outside the 56, a kept egg, a missing option or +40, a wrong refund total |
| 2 | GM-only setup? | `.additem 92010` (the egg; the shop way only where shop rows matter), `.npc summon 60150` (no spawn), `.balance`, `.shop refund`, `.toggleinferno`, `.modify hp`, `.npc summon 16125`; no hand DB step except the bridge of DECISIONS 1 |
| 3 | reachable places? | one open spot in Dustwallow, green twice |
| 4 | which world? | W1 by the lab (6.2); i1 / i3 |
| 5 | shortcuts? | the egg by `.additem` (a bought egg is the same item; eg-death buys); the death by a real mob |
| 6 | anchored? | on the use, the loot line, the gossip events and the chat lines |
| 7 | scaled? | no |
| 8 | what is not seen? | the odds (O3) and the SEA pool (O4); no eyes clause |
| 9 | console? | `forbid_err` from the Setup |
| 10 | stale? | `depends` on the module, Player.cpp and ScriptCommands.cpp |
| 11 | setup work? | `.shop refund` of One's old rows (eg-death); the filler (eg-bags) |
| 12 | faction? | One (4.1) |

## DECISIONS (for the reviewer; the default first)

1. eg-death's ledger.
   - Default: file C1; eg-death waits for it.
   - Alternative: the old way until C1: 230 deletes the slot One's `character_egg_loot` with the world stopped and restarts it;
     eg-death is then alone on its world (the restart).
2. The shop rows.
   - Default: one lab overlay `shop_items` row for 92010 (price 300, region 0) on each lab world, applied once like the other lab
     knobs; the card buys as a player.
   - Alternative: C2, a GM grant; second alternative: b297q's logon INSERT per run.
3. D4 (the roll one map pass later).
   - Default: accept (no player can tell; the windows hold both).
   - Alternative: keep it open.
4. D1 (the SEA pool).
   - Default: record (not on the lab; the rows serve the non-SEA line).
   - Alternative: a conditioned second reference for SEA (needs a realm condition the rows lack).
5. Item 1 (the guid-only match).
   - Default: fix the module and `FindLedgerItem` together (the entry check); no card change.
   - Alternative: record only.
6. The old cards.
   - Default: retire b297 / b297q (fork folders and the flat tomls) when the four are green once per mode.
   - Alternative: keep b297q until C1 lands.

## Counts

32 mechanic rows: M 9, E 17, U 6. All 9 M are read by a card.

| Class | Rows |
|---|---|
| M (9) | O2, O5, O6, O7, G2, G3, G7, G8, H1 |
| E (17) | W1, W2, W3, O1, O9, O10, O11, O12, G1, G4, G6, G9, H2, H4, H5, H6, H7 |
| U (6) | O3, O4, O8, G5, G10, H3 |

D: 14:

| Class | Count | D |
|---|---|---|
| open | 3 | D1, D2, D4 |
| rows wrong | 0 | |
| module wrong | 0 | |
| accepted | 0 | |
| equal on both | 11 | D3, D5, D6, D7, D8, D9, D10, D11, D12, D13, D14 |

Module defects: 5 items: medium 1 (item 1), low 2 (items 2, 3), open 1 (item 4), doc 1 (item 5); plus four core notes and one
world-rows note (not counted). No dangling-pointer risk. Rows defects: 0. Rows wip: **not needed** (block 5503901-5503999 free,
unused). Core needs: C1 (ledger view, for eg-death); C2 only as the alternative of DECISIONS 2.

Old cards: b297, b297q (section 2), carried by the four.

Open checks: 6 (6.1-6.6).

New cards: 4:

| Folder | Cards | Lead |
|---|---|---|
| `Alliance` | eg-open, eg-refund, eg-bags, eg-death | One |
