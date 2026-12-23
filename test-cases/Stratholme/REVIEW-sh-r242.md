# REVIEW sh-r242: st-citizens, the worn Egan's Blaster (Opus)

Reviewed: b9d0cb457 on tc/sh-r242 (base fork/tc/cards-new-way d4fd2db34).
Spec: `Claude outputs/st-citizens-r242-20261108.md`. Evidence: i2-20261108-035810 (r242, C++).

## Verdict: GO with conditions

The root cause holds. Item 13289 is InventoryType 26. A bag right-click equips it, and the equip
starts the 30 s cooldown on 17368. The r242 evidence shows each link:
- lua.log 68: the use;
- runner-trt.log 541993: `autoequip wire 255/25`;
- runner-trt.log 542038: `item cooldown ... spell 17368`;
- wire.log 2942: `cast failed 17368 reason 0x3c`, 2.4 s later;
- lua.log 71: `no blaster item`, because the item is worn now.

The fix is right: wear the Blaster in the setup, then use slot 18. I found one regression and
fixed it (F1), plus one stale quote (F2).

## Checks

1. **The setup equip is played.** It calls `UseContainerItem(b, s)` on the bag slot. benilla
   sends the equip fork for an equippable template that starts no quest (`ui_items/drain.rs`
   `use_fork`; r242 shows the wire line). The premise `blaster worn=yes` is real:
   - it is a min-1 premise in the bw0..bw1 window;
   - the read prints `no` or `yes` from the link;
   - `blaster equip: no item` or a failed equip gives NELZE, not red.

   `GetInventoryItemLink('player', 18)` works in benilla (`benilla-ui/src/script/char_stats.rs:790-800`).
   It reads `inventory_slots[18]`, which `benilla-app/src/ui_char.rs:676-690` fills from inv slot
   `18 - 1 = 17` (EQUIPMENT_SLOT_RANGED). Its link is `|Hitem:13289:..|h[Egan's Blaster]|h|r`
   (`ui_items/mod.rs` `item_link_full`), so `string.find(l, 'Egan')` matches the name. The link is
   nil only until the template is known. The `.additem` already fetched the template (r242
   runner-trt.log 419821).
2. **`UseInventoryItem(18)` sends the right use.** `cursor/doll.rs:219-236` pushes
   `ScriptCall::UseInventoryItem(18)` unless the item is locked. Then `ui_items/drain.rs:191-235`
   takes `slot = id - 1 = 17` and calls `send_item_use` with `bag_index = BAG_PLAYER_INVENTORY`
   (255), the worn guid, the entry and the use spell. The debug line is
   `use equipped item, lua slot 18 (wire 255/17)`. `send_item_use` goes into the same
   `CastLadder::send` with `CastCommit::Item` that a bag use takes (`ui_items/mod.rs:732-744`).
   So the cursor/target handling is the r219/r237 one, and chunk 2 completes a cursor if one opens.
   The server takes a worn use (SpellHandler.cpp:78-84 refuses only an unequipped equippable).
   There is no benilla finding on this path.
3. **The 30 s cooldown has run out on every path.** In card.toml, the fixed waits alone, from bw0
   (the equip) to the Blaster use, add up to 47.5 s:
   - 3.0 s Setup;
   - 5.5 s Emotes;
   - 6.0 s Pull, plus its waits for the phantoms;
   - 6.5 s Dance;
   - 15.5 s Rude;
   - 11.0 s in Blaster before the use.

   Every `until`, `wait_for` and walk only adds time. `--from` pauses and skips no step
   (`testrun/play/debug.rs`), so no route plays Setup and then Blaster on its own. benilla's own
   timer is the same fixed 30 s from SMSG_ITEM_COOLDOWN (`spell/cooldowns.rs:451-472`), so the
   client does not refuse either.

   The Soul use comes 9.4 s after the first one, on the same slot. 17368 has recoveryTime 0 and
   categoryRecoveryTime 0, and the item's cooldowns are -1 (spec section 1), so nothing blocks it.
   The GCD and the channel on a dead citizen are long over by then.
4. **Nothing passes by construction.**
   - The Lua chunks are well formed (Lua 5.0: each `return` ends its block). The TOML parses, and
     no `"` appears inside a chunk.
   - `blaster=use` still needs a client cast event or a completed cursor, and it is red whenever
     the fallback fires.
   - `trtBX` gates the fallback, so with no worn Blaster it never fires: the line reads
     `blaster none: no item`, and the premise `blaster=` fails.
   - The semantics are REVIEW-sh-r237 C3 unchanged.
5. **The checks I ran:**
   - `st_cards.py --check`, with line endings ignored: 18 cards up to date. The plain `--check`
     lists 17 other cards because this worktree has `core.autocrlf=false` (LF files, a CRLF
     generator). Their content is unchanged.
   - `lint-cards test-cases/Stratholme`: 136 lines, the same before and after my fixes, none on
     st-citizens.
   - `play st-citizens --dry`: ok, 7 steps.

## Fixes in this commit

- **F1 (regression, fixed).** `pick_settle` puts a 0.5 s settle wait after a TargetByName pick
  when an item use follows (the r226 lesson). It looked only for `UseContainerItem(`. So b9d0cb457
  silently dropped the Soul step's `{ wait = 0.5 }` between the Restless Soul pick and the use
  (the card.toml diff shows the line removed). `UseInventoryItem(` is now a key, and the wait is
  back. The Blaster step has its own `w(0.5)` and was not affected.
- **F2 (wording).** The `blaster=cast` quote named benilla's `UseContainerItem` and its debug lines.
  It now names `UseInventoryItem` and its debug line, `ui_items: use equipped item, lua slot 18 (wire 255/17)`.

## Conditions

- C1: the rerun goes on both modes (C++ and rows) in parallel, as the spec asks. Expect these lua
  lines:
  - `blaster equip`, then `blaster worn=yes` in the setup;
  - in the Blaster step and in the Soul step: `blaster item used (worn, slot 18; ...)`, then
    `blaster=use`.

  If `blaster=cast` shows with `cast failed 17368 reason 0x3c`, the 30 s timing argument above is
  wrong. Read clock.txt for the step times.
- C2: `blaster=use` also counts a lone SPELLCAST_FAILED as a "use" (r237's design). If CZ6 or CZ7
  is red while `blaster=use` is green, read `events=` before calling it the script's fault.
