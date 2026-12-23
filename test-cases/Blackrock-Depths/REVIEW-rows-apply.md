# Review: the cards that go live with dim-rows and brd-rows (Opus, 2026-11-09)

Diff `dddbd068d..088a5ec0d` (77664b1c7 Dire Maul, 088a5ec0d Blackrock Depths), branch `tc/rows-apply-cards`.
Sources: the C++ at fork/1181dev 8df04cdb1 (`git show fork/1181dev:<path>`, not the worktree's older module copy), the
merged rows on the same commit (`dim` = `dire_maul` rows, `brd` = `blackrock_depths` rows), the packages' README and
GO-review in trt main `Claude outputs/d6-wip/dim-rows/` and `brd-rows/`. Read only: no run, no world, no DB.

## Verdict

**GO**, with the small fixes below applied in this commit. No clause is false on either mode. The defects were wording,
stale cites and a SHEET that still showed D42 as open.

## 1. Every changed clause, both modes

| Clause | C++ (8df04cdb1) | Rows (8df04cdb1) | Card | Holds |
|---|---|---|---|---|
| D11 Sunder: 15-25 s at five stacks | `boss_gordok_king.cpp:61-76` (stack 5 -> 15000-25000, else 5000-15000) | `dim:583-584` (event 1150111, step 1 under condition 429123 = 15572 at 5 stacks) | dim-king KG2 | yes |
| D12 no loot after the tribute | `instance_dire_maul.cpp:1328-1332`, `:1611-1615` (SetLootRecipient(nullptr)) | `dim:664-665`, `669-670`, `674-675`, `679-680` | dim-tribute GD7 | yes |
| D31 slot 6 = 4 | `instance_dire_maul.cpp:380-421` (SPECIAL: count down, recurse IN_PROGRESS, then store 4) | `dim:662` (6 = 4), slot `dim:1729` | dim-tribute GD6 (no mode gate now) | yes |
| D26 Hand at a non-top player, none solo | `boss_emperor_dagran_thaurissan.cpp:97-101` (RANDOM, skip 1, SELECT_FLAG_PLAYER) | `brd:453`, `brd:671` (target 5, flag 24) | brd-emperor EM3 | yes |
| 947612 on self (target 6) | `blackrock_depths_objects.cpp:424` | `brd:476`, `brd:695` (target 6) | brd-vault DG2 | yes |
| D1 the kegs saved over a reload | `instance_blackrock_depths.cpp:826-832` (count), `:966-977` (every Thunderbrew write saves the tail), `:1240-1246` (read back) | `brd:1009-1011` (2300010 counts 42), `brd:2466` (42 flags 0), kegs `brd:1374-1376` | brd-rows-reads IN2 | yes |
| D42 the Ring ends when its boss is despawned | `blackrock_depths.cpp:296-310` (`!boss ||` at 300) | `brd:607-613` (SUMMONED_JUST_DESPAWN 1009641-1009647, 2300130, 51 = 2) | brd-rows-reads RL12 | yes |

## 2. The lab card brd-rows-reads

- **IN2** sound on both modes. The count is read only through its effect (C++ slot 42 is DATA_ARENA_CHALLENGER,
  `blackrock_depths.h:59`). Hurley is gated once on both modes: `obj:209` (DONE) and the keg rows' condition
  10230041 -> 230042 (slot 6 == 0). Hurley's own step 230040 needs slot 6 == 3. The reload is proven three ways: the
  "unloads when empty" reply (premise), One out on map 0 and back, and slot 8 = 3 set before and read after
  (premise). The C++ save string carries the count. The rows keep it because slot 42's flags are 0, so Load does not
  zero it.
- **RL12** ends once on both modes. On C++ the poll ends it once and then stops. On rows the despawn rule runs
  2300130 once and sets 51 = 2. The gate reads are 15332 shut and 15295 / 15309 open (`brd:1352-1355`). Grimstone's
  walk is one move with `without stop at` and mx 1 (`brd:1355`, path `brd:2113-2143`). Slot 51 = 2 is read on rows
  only (when `rows=yes`).
- **Windows.** The end comes about 5 s after the despawn on rows; on C++ it is the 2.5 s poll plus 5 s. The reads come
  at +31 s or later. The last `.aoedamage` comes before the boss is summoned. Every forbid has its line in its own
  window inside its step. The forbids are no Hurley before the third keg (kg1..kg3), boss=none (bs..del) and no
  kill (del..dend).
- **Play and Setup.** A player clicks the kegs and starts the Ring. The GM hops are the shortest legal way (`.go
  object` to each keg, b289r's own trigger). `lab = true` works as on every lab card: the
  `.instance unload` reply is the LAB_LINES proof. `fresh = true` is right, because the card reads a new instance's
  save.

## 3. D29

Skipping D29 on the release cards was right: brd-hurley closes D29 for the kegs, and dim's D29 needs a reload. A lab
twin card could carry it: kill Zevrim, pick Ironbark, `.instance unload`, out and back, then read door guid 363231
and slot 5 (`dim:1696`, `dim:1728`). Not added.

## 4. SHEET versus the packages

The Dire Maul SHEET agrees with dim-rows (C5). In the Blackrock Depths SHEET, IN2, RL12, D1, D26, DG2 and the counts
agreed (152 = M 136, E 10, U 6). Five things did not, and are fixed here (see "Fixes").

## 5. INDEX.md and MAP.tsv

The brd-rows-reads line landed in the Dire Maul commit. That is harmless and correct.

## Fixes (this commit)

- `brd_cards.py` card_rows_reads, regenerated:
  - `boss=none` and the boss-killed forbid are now premises ("otherwise cannot judge"). A wrong roll or a kill is
    not a rows defect.
  - "TW_LAB_TESTS aid" is replaced by "the ungated B221 GM aid (Commands.cpp:5410-5424) whose reply trt takes as
    the lab proof".
  - Every cite was re-pointed to 8df04cdb1 (`inst:826-832/966-977`, `obj:202-238/209`, `rows:1001/1004-1011/
    1352-1355/1374-1376/2113-2143/2452/2466`).
- `SHEET.md`:
  - IN2 and RL12 now give the d675b7cd9 defect and the 8df04cdb1 behaviour.
  - Section 1.14 no longer lists IN2 or RL12.
  - The D1 C++ column is updated.
  - D42 is closed by brd-rows.
  - The last column of BRD2 items 1 and 10 now reads "fixed on 1181dev" plus the lab card.
  - The header's D tally now matches the Counts section (42: open 11, module wrong 2, accepted 17, equal 2,
    closed 10).

Gates:
- `brd_cards.py --check` and `dim_cards.py --check` report up to date.
- `lint-cards` on Blackrock-Depths reports 29 clean. On Dire-Maul the only errors are the 6 already in the old cards
  b53 and b296j, which this diff does not touch; dim-tribute and dim-king are clean.
- `play --dry` reports ok on all 5 cards.
- 0 CR bytes.

## Unverified

- No live run.
- `.instance unload` was read in the code only and not run on a world.
- Dim's GetData path was taken from the dim-rows GO-review A7.
- The windows are estimated from the scripts, not timed.
