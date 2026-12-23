# Winterspring card review (tc/ws-cards from 2b836fabf), 2026-11-14

Scope: the five cards built by `test-cases/Winterspring/ws_cards.py`:
- ws-lorax: Setup, Before, Tale, Done, Turn-in, Clean;
- ws-rivern: Setup, Below, Friendly, Clean;
- ws-mauari (Orko): Setup, Hello, Luck, Cache, Again, Clean;
- ws-artorius: Setup, Without, Hello, Unmask, Cleaner, Leave, Clean;
- ws-yeti: Setup, Release, Chase, Clean.

They were checked against:
- SHEET.md (all sections: the mechanic rows, the plan 5.1 with its expect_fail table, the DECISIONS, the open checks and the lab points);
- the module's C++ (`fork/1181dev:modules/mod-zone-winterspring/src/winterspring.cpp`, `npc_artoriusAI`: `Reset`, `Transform`, `BeginEvent`, `Aggro`, `DemonDespawn`, `UpdateAI`) and its README;
- the core: `Commands.cpp` (`HandleNpcInfoCommand` with string 539, `HandleRespawnCommand`, `.quest add` / `.quest status` / `.quest remove`, `.gps` by `GetSelectedUnit`), `Player::CanAddQuest`, and `spell_template` (17166 has cast time index 5, 2 s; 16351 and 17163 are instant);
- the fork's SQL: every hostile `creature` row near each hop and along Artorius's 156-point loop, measured in 3D with the template's faction and level;
- the judge and the runner in `crates/trt/src/testrun/`: judge.rs (`MARK_LEAD_MS`, `owner_span`), card.rs (`until`, `wait_for`, `melee`), the wire's `spell` (SPELL_GO) and `start` (SPELL_START) lines;
- the Westfall, Searing Gorge, Durotar and Ashenvale reviews and `test-cases/README.md`.

There was no DB access, no lab run and no sub-agent. The fixes are in the generator only, and the cards were regenerated from it.

Tool checks, after the fixes:
- `ws_cards.py`, then `ws_cards.py --check`: up to date, 5 cards. The generator and the cards are LF (0 CR).
- `lint-cards test-cases/Winterspring`: 5 cards, 5 clean, 0 errors (teleport-floor: 4 points checked; 8 hops to moving creatures not checked, as expected).
- `play --dry` (dist `trt-0.2.1-1d893d3ab-ba2e0c9c32`): all five "ok: the card resolves and is self-contained".

| card | as built | after the fixes |
|---|---|---|
| ws-lorax | **GO** (F6 minor) | **GO** |
| ws-rivern | **GO** (F6 minor: a stale standing can be put back) | **GO** |
| ws-mauari | **GO** (F6: a stale accept clock breaks Luck's FALLBACK and Cache's poll on a rerun) | **GO** |
| ws-artorius | **NO-GO**. F1: every Cleaner clause hangs on an unverified client name flip, and Clean's `.respawn` runs with the player selected. F5: AR16 may read nothing. | **GO** for the first runs, with the lab points of section 3 |
| ws-yeti | **NO-GO**. F7: the release has a 2 s cast, so UY1's r..r+2 and r..r+3 windows miss on both worlds | **GO** |

---

## 1. Findings and fixes

### F1 (blocker, ws-artorius Unmask, Cleaner and Clean). The Cleaner's windows hung on a client name flip; the selection was the player

As built, Unmask ended with a `.gps` probe of the player (SELF) at about s+9.5, and Cleaner polled `UnitName('target')` for "Doombringer" in an `until` whose mark t opened every window of AR6, AR8 and AR17.
- The name after `UpdateEntry` is unverified in benilla (the client matches a unit by its guid's entry). If the name never flips, t is never set, and every Cleaner clause is cannot-judge on the C++ world.
- If a pull came with the transform, `Aggro` despawns the Doombringer at once (`DemonDespawn`), before the poll could read anything.
- The probe left the server selection on the player. `.respawn` with a selected player answers "select a creature" (`HandleRespawnCommand`), so Artorius was not respawned, AR16 failed, and the next run would start with him gone.

Fix:
- Unmask keeps Artorius selected. The forbid's chat premise is now the two `.gps` replies of Artorius inside ms..pe (min 2). The second reading is at s+5, so the step ends by about s+7.
- Cleaner sets t as a plain clock mark at s+8.5 (`at("trtS", 8.5, "t")`), before the transform at s+10, so any pull is inside t..xe.
- AR6 is judged by the server: `.npc info` "Entry: 14535." (string 539 prints `GetEntry()`, the current entry), read without a `wait_for` because the unit may be gone. The client name and `UnitIsEnemy` are recorded only, and a short `until` on either paces the pull.

### F2 (major, ws-artorius Cleaner). The pull read and the swing

As built, the pull was read from `UnitAffectingCombat('player')`. A wildlife pull on the loop (F3) would read "sight" and skip the fallback swing, and nothing would pull the Doombringer. The swing had no face or melee hold before it.

In the core, `UpdateEntry` and `SetFactionTemplateId` schedule no AI notify, and a relocation notify needs movement. With both standing still, a sight pull at the transform is unlikely, so the fallback swing is the likely C++ path.

Fix:
- The pull is read from the target: a hostile target not in combat takes the fallback; otherwise "sight" or "none" is recorded.
- `{ melee = true }` (turns and walks in) comes 1 s before the swing. The swing is still started only within 9.9 yd and only on the fallback.
- A 7 s wait runs under the hold, then `{ melee = false }` and xe.

### F3 (major, ws-artorius aggro). The loop is not open country without hostiles

Artorius's loop passes within 4.5-15 yd of many Elder Shardtooth 7445 and Chillwind Ravager 7449 spawns (level 57, faction 16, wander 15 yd, aggro about 15 yd against level 60). The Horde quest NPCs Sar Browneye 11718 and Rilan Howard 11751 stand about 10 yd from point 24. The shared TRASH_WHY ("nothing hostile ... open country") was wrong for this card.

Fix:
- ws-artorius has its own `trash_why`: nothing can be swept because he walks; god mode stays on; the pull is read from the target (F2); the judged lines name the Doombringer and The Cleaner by entry.
- A wildlife pull is a lab point.

### F4 (major, ws-artorius Hello). The click relied on the follow surviving about 12 s of GM lines

Hello ran `.gm on`, the quest add and the status read after Without's follow, then clicked. If the follow had broken, Artorius would have walked about 30 yd at 2.75 yd/s, and the click's out-of-range verdict stops the run.

Fix: Hello hops to him again (GM on), then turns GM off, picks him, follows for 2.5 s and clicks, as Without does.

### F5 (major, ws-artorius Clean, also Unmask). AR16 and the reads that could stop the run

- `Reset` puts the respawned Amiable at his spawn (7909.71, -4598.67), which may be out of sight of the loop spot where One stands. The pick by name then fails, and AR16 reads nothing.
- Clean's and Unmask's `.npc info` waited (`wait_for "npcFlags: "`). A non-creature selection would stop the run before the quest is removed.

Fix:
- Clean hops to him after `.respawn`, then picks him.
- Both `.npc info` reads are a plain 1.5 s wait.
- AR16 is also read on the server: "Entry: 14531.", the Amiable.

### F6 (minor, all cards). The Lua globals lived across runs

Lua state lasts until a relog, and nothing cleared the card globals:
- a stale `trtA` makes Mau'ari's Luck FALLBACK return "fb none" and Cache's poll start at once;
- a stale `trtREP` puts a wrong standing back in Rivern's Clean;
- a stale `trtOpt` could pass Artorius's later premises on a run whose Hello read failed.

Fix: `start_up` clears `trtOpt`, `trtS`, `trtA`, `trtPull`, `trtREP`, `trtK`, `trtGX/GY/GZ` and `trtQS` on every run.

### F7 (major, ws-yeti Release). The release has a 2 s cast

`spell_template` 17166 has cast time index 5 (2 s; index 7 is the 10 s Hearthstone, 16 the 1.5 s bolts). The wire's `spell 17166 by player` is the SPELL_GO and lands at r+2.1 or later. The yeti's creation, its say and the two emotes come with it, so r..r+2 (wire) and r..r+3 (chat), as in SHEET 5.1, miss on both worlds.

Fix: r..r+4 for `spell 17166 by player` and `seen 10980`, r..r+5 for the say and the emotes, and the step waits 5.2 s before re. This deviation from SHEET 5.1 is recorded in the quotes.

---

## 2. The builder's deviations

1. **Hello's option count in a Lua global.** Accepted. It survives the steps (no relog in the card) and is now reset per run (F6). The later steps (Unmask, Cleaner, Leave) take it as a premise, so on rows they are cannot-judge, not red.
2. **AR6 judged in Cleaner, windows on the `until` mark t.** Fixed (F1): a clock mark t at s+8.5 and the server's entry.
3. **The Leave step.** Accepted. `.gm on` ends The Cleaner's fight (its evade despawn). The hp3 premise stops Leave on rows, while Clean's AR16 is read on both worlds.
4. **AR4 by `.npc info` "npcFlags: 0." and the twice-read `.gps`.** Accepted:
   - "npcFlags: %u." is one line of string 539 (`Commands.cpp:3426`);
   - `.gps` reads `GetSelectedUnit`, so a selected creature parses ("X: ");
   - the readings are now at s+1.5 and s+5, where a walk would show as about 9 yd;
   - the `wait_for` is gone (F5).
5. **The `gone 14535` / `seen 14503` order not read.** Accepted. Both are judged inside t..xe; an `anchor_plus` cannot be negative.
6. **FollowUnit after `.gm off`.** Accepted. The follow starts after the 2 s visibility pass and a pick. Hello now does the same (F4).
7. **Click reach and the name flip.** The follow keeps One within the click's reach (lab point). The name flip is no longer judged (F1), and every pick uses the base name "Artorius".
8. **The expect_fail table.** It matches SHEET 5.1: lorax [Tale, Done], rivern [Below], mauari [Hello, Again], artorius [Hello], yeti none, on i3/w1 only. Every later step that hangs on a failing rows step has its own premise:
   - Lorax Turn-in: Done's COMPLETE;
   - Artorius Unmask, Cleaner and Leave: Hello's option;
   - Mau'ari Luck and Cache play on the default gossip.
9. **The fights.**
   - No death is judged, so no UnitHealth read is needed, and no AssistUnit is used.
   - Artorius's swing now follows the melee hold's turn, within 9.9 yd, with the long wait under the hold (F2).
   - `.god on` stays on.

Other window checks: every start and end mark is in its step, and no window hangs on a read printed after its end mark.
- Every chat forbid has a chat line inside its window: Unmask the two `.gps` replies, Release the gps_probe.
- The remaining `wait_for`s wait on lines both modes produce:
  - `.gps`, `AIName:`;
  - Legacki's base-row `spell 17163 by 10978`, if the release worked.
- No rows spell-list tick is judged.

Aggro at the other spots (3D, the fork's SQL):
- Lorax: the nearest hostile is a Rabid Shardtooth at 39 yd, wander 10.
- Rivern: only faction 874 units, friendly to One.
- Mau'ari: Storm Shadowhoof stands 3.8 yd away and is hostile to the Alliance, but Orko leads.
- Legacki: Storm Shadowhoof stands 29.9 yd away (level 60, 18 yd detection). That is clear for One.

Quest setup: `.quest add 969` needs no 6606 (`CanAddQuest` has no prerequisite check), and it completes at once with the ten shards held. `.quest add 7636` and `5163` give their source items.

Lead faction and Setup: the lead lines match the content:
- One for Lorax, Artorius and the yeti (neutral content);
- One for Rivern (874, Alliance-only quests);
- Orko for Mau'ari (the chain starts with the Horde quest 6606).

Setup is god mode, the world-proof hop to Artorius (with a `setup_reason`), the hop to the subject, the same-level premise and the quest premises. The judged parts are clicks, selects, accepts, turn-ins, an item use and a swing, with GM off.

## 3. Open for the lab

1. ws-artorius:
   - n9 records the client name and hostility after `UpdateEntry`;
   - the `pull=` line records sight or the fallback;
   - whether `attack start by 14535 on player` is sent before `Aggro`'s instant despawn;
   - whether The Cleaner attacks from the Doombringer's threat list.
2. ws-artorius: record any wildlife pull on the loop (`attack start by 7445/7449`).
3. ws-artorius: the follow and the click reach on the walking Artorius (Without, Hello).
4. ws-artorius: `.respawn` of the despawned Doombringer by selection, and "Entry: 14531." after it.
5. ws-yeti:
   - the item use with Legacki selected;
   - the 2 s cast;
   - the texts;
   - whether the chase's 17163 comes within 60 s.
6. ws-mauari: whether the reward chains 975 (n0) or the FALLBACK ran.
7. All cards: the unverified client texts and titles (SHEET lab point 2), and Rivern's standing read from the reputation list.
