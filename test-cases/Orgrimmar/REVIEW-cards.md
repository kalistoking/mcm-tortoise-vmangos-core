# Orgrimmar card review (tc/og-sheet from c4b495f9c), 2026-11-10

Scope: the one card built by `test-cases/Orgrimmar/og_cards.py`, `Shenthul/og-shenthul-salute`. It plays the Horde lead Rogo (Orc Rogue,
level 60, alone) through seven steps: Setup, Accept, Early, Salute, Again, Lapse and Clean.

It was checked against these sources:
- SHEET.md, sections 1, 4, 5, 5.1, 7 and 8.
- `agent-wiki/gaps-checklist.md`.
- The models `Elwynn-Forest/REVIEW-cards.md` and `Tirisfal-Glades/REVIEW-*.md`.
- trt's judge: `card.rs`, `judge.rs` (`owner_span`, `window`, `seen_mark`), `timeline.rs` (`wait_for`) and `lint.rs`.
- The wire logger: `wire.rs:160-170` (`who`) and `:408-412` (the emote line).
- The card client, benilla-twow eb71828b2 (the dist's `beb71828b2`): `benilla-ui/src/script/gossip.rs`, `quest_log.rs` and
  `chat_misc.rs`, and `benilla-app/src/ui_quest_log.rs`.
- The module on fork/1181dev: `orgrimmar.cpp` (`og`).
- The rows package `Claude outputs/d6-wip/og-rows/` in trt, with its GO review. I read it and did not edit it.

No DB access, no lab run, no sub-agent. The fixes are in the generator only, and the card was regenerated from it.

Tool checks (dist `trt-0.2.0-11b20228-beb71828b2`), after the fixes:
- `og_cards.py --check`: up to date, 1 card. The generator, the card, the SHEET and this file are LF (0 CR).
- `lint-cards test-cases/Orgrimmar`: 1 card, 1 clean, 0 errors.
- `play --dry`: the card resolves ("self-contained"), 7 steps.

## Verdict

| card | as built | after the fixes |
|---|---|---|
| og-shenthul-salute | **NO-GO**. F1: the offer read uses the wrong stride, so with two or more quests on offer the Accept premise can never hold. F2 and F3: SH3 and SH7 are timed only by the card's pacing and Lua clock, never by the judge. | **GO** on the C++ world (i2 / w2). On the rows world (i3 / w1), GO once og-rows is applied and the world restarted. Before that, the W2 premise fails by design (cannot judge). |

## 1. Findings and fixes

### F1 (blocker): `trtoffer` read the gossip list three values per quest

In 1.12, `GetGossipAvailableQuests()` returns pairs: title, level, title, level, and so on. benilla does the same:
`gossip.rs:154-155`, and its test reads `(String, i64, String, i64)` at `:289`. The helper stepped by 3 and returned `(i + 2) / 3`.
It found the quest only when it was first in the list. In any other position it read a level number or the wrong title, so it
returned 0. The Accept premise `og offer=yes` would then fail on a correct world.

This can happen. Shenthul gives 2379, 2458, 2460 and 2479 (`w0507b:7327-7330`), and Rogo is a fresh rogue. Whether 2379 or 2479 is
offered before 2460 depends on their prerequisites, which this review cannot read.

**Fixed:** the helper now steps by 2 and returns `(i + 1) / 2`. `SelectGossipAvailableQuest(n)` counts within the available list
(`gossip.rs:162-181`), so `n` is right.

### F2 (medium): SH3 was read from a mark placed by the card's pacing (builder question 1)

The Early step read `emote 66 by 3401` from `hw`. That plain mark came after the salute and two Lua reads, at about a+4.5. The line
comes at about a+6, or 5.5-6.5 s on rows (GO review, fix 4).

- A slow tick could push `hw` past the line, and the expect would then be red on a correct world.
- The 6 s count was not judged at all. A salute at once, or at 12 s, would also have passed.
- The SHEET wants a+4..a+9.

The judge never lets a window leave the step that sets its mark (`owner_span`, `judge.rs:1938-1958`). So the builder was right that a
window counted from `a` (set in Accept) cannot be judged in Early. But a `wait_for` mark takes the matched line's own stamp, even when
the line came before the wait (`timeline.rs:4635-4668`: it searches from the `after` mark, and the stamp is clamped to `since`). That
mark belongs to the step that holds the wait.

**Fixed:**
- Early opens with `wait_for` lua `og accept` after `ac`, mark `a1`. This is the accept's moment, taken again as Early's mark.
- On that mark: forbid `emote 66 by 3401` a1..a1+4, and expect it a1+4..a1+9 with `min 1` and `max 1`.
- The early salute's chat premise must now land before a1+5, which proves the salute was heard before the window could open. A late
  early salute is cannot judge, not a false red on the forbid of `complete=yes`.
- His salute's `wait_for` (mark `h`) stays as the sync point before the salute back.
- Again owns its `a2`, so it gets the same pair directly: forbid a2..a2+4, expect a2+4..a2+9, `max 1`.

The step structure stays as the SHEET plans it. SH3's first read sits in Early because his salute comes during it.

### F3 (medium): the Lapse's timing was the card's own clock only

The SH7 reads were windowed on their own read marks (`q4`, `f`). Those marks are set by `until`s on `trtH2`, the Lua time just after
the wait for his second salute. The judge could not tell whether "not failed" was read at 54 s or at 30 s. That is checklist question 6.

**Fixed:**
- Lapse opens with `wait_for` wire `emote 66 by 3401` after `a2`, mark `h2`. It finds the line Again waited for and takes its stamp.
- The reads are judged against it: `complete=no` in h2+52..h2+59 and `complete=failed` in h2+61..h2+67. The `trtH2` clock still
  paces them at 54 s and 63 s.
- New: forbid `emote 66 by 3401` from h2+1 to the late salute's read. The SHEET 1.4 verdict is one salute per accept. On rows, this
  catches a timer event made repeatable.

Timing against the C++: `og:100` sets 60000 ms at the salute, and `og:82` fails the quest when it runs out. The fail comes at h2+60
plus one update, or 59.5-60.5 s on rows (GO review, fix 4). Both windows hold with at least 2 s of margin.

### F4 (low): no same-level premise, and the hop was `.go xyz` (builder question 2)

Checklist question 11 asks for a same-level premise after the one hop, and SHEET 5.1 names `.go creature 6594`. The `.go xyz` to the
base spot would land beside an empty place if a world had moved the spawn (open check 2), and nothing would say so.

**Fixed:**
- The hop is `.go creature 6594`, which lands on the live spot.
- `same_level()` comes from `el_cards.py`: Rogo selects himself, `.gps`, then |dz| < 3 and a 2D distance of 5 yd or less to the base
  spot 1771.21 -4284.42 7.84054 (`cre:59`). It is a Setup premise.
- 5 yd is the quest giver's interaction distance, so the click is made from his side. A moved spawn makes the run cannot judge, not red.

### F5 (low): `.gm off` without `.gm visible on`

**Fixed:** `gm_off()` from the model: `.gm visible on` first, then `.gm off`. A GM login can be invisible, and the card's player is
meant to be an ordinary player.

### F6 (doc)

The header and the quotes now say where each timing is judged (`a1`, `a2`, `h2`), and they give the rows' timing ranges from the GO
review. The rows quotes no longer name the SHEET's draft event labels where the package's shape differs.

## 2. The builder's open questions

| question | answer |
|---|---|
| 1. windows clipped to the mark's step | Right about the judge, but the fix is not to move the subject: re-anchor with a `wait_for` mark in the step that judges (F2, F3). The seven steps stay. |
| 2. `.go xyz` instead of `.go creature` | Use `.go creature 6594` (SHEET 5.1, the live spot) plus the same-level premise against the base spot (F4). |
| 3. can a failed quest be abandoned | Yes on the card's client. benilla's `SetAbandonQuest` / `AbandonQuest` (`quest_log.rs:582-640`) mark and send any non-header quest in the log, with no state filter. The server's `CMSG_QUESTLOG_REMOVE_QUEST` clears the slot and sets the status to none whatever the state. The failed flag reads -1: `ui_quest_log.rs:635-640` maps the slot's FAIL bit, and the test `failed_state_reads` is at `quest_log.rs:1343`. `ToggleQuestLog` is the stock FrameXML function (`QuestLogFrame.lua`); benilla runs the stock interface, and only the eyes shot depends on it. The FALLBACK `.quest remove` stays in Clean. |

## 3. Checked and sound

- **The wire line shape.** `wire.rs:408-412` writes `emote {id} by {who} [{guid}]`. `who` is the entry for a creature (`wire.rs:160-170`),
  so his salute is `emote 66 by 3401 [0x...]`, and Rogo's own is `emote 66 by player`. The precedent is Razuvious `a30p6zg`.
  - C++: `HandleEmoteCommand(EMOTE_ONESHOT_SALUTE)` (`og:98`).
  - Rows: script command EMOTE 1 with `datalong` 66. That is the same `SMSG_EMOTE` and the same line.
- **Both modes.** Every clause reads only what both worlds produce: the quest log by title, the chat echo of the text emote, the wire
  emote and the `.npc aiinfo` class. The GO review's step-by-step table matches the card's cases SH2, SH3, SH4, SH5, SH7 and SH8 as `=`.
  - On a C++ world the quest start script is gated by TERMINATE_CONDITION on SCRIPT_LOADED reversed, which logs nothing. So the
    `forbid_err` of Accept and Again stays clean (D7).
- **Can each check fall?**
  - SH3: the forbid before 4 s, the expect 4-9 s with `max 1`, and the forbid after h2+1.
  - SH4: the forbid of `complete=yes`.
  - SH5: no completion.
  - SH7: failed before 59 s, or still incomplete at 61-67 s.
  - SH8: a completion after the fail would read `complete=yes`, not `failed`.
  - W2: the class.
  - The premises (offer, accept, the chat echoes, absent, same level) make the run cannot judge, never red.
- **Plays like a player.** Rogo uses the dialog (click, gossip list, detail panel, `AcceptQuest`), `/salute` with Shenthul targeted
  after a fresh pick, and the client's abandon. These are GM:
  - FALLBACK: the hop, `.gps`, `.npc aiinfo` and the conditional `.quest remove`.
  - Not FALLBACK: `.gm on`, `.gm visible on` and `.gm off`.
  - No `.quest add`, which would skip the hook under test (SHEET 4).
- **The world is left as found.**
  - Shenthul is reset by the fail (`og:80-92`; rows: phase 0 and the remembered unit cleared).
  - Rogo ends without 2460: by Clean's abandon, and again by trt's slot reset at teardown, which restores `character_queststatus`
    (`reset.rs`).
  - An aborted run can leave his count or window pending. The header says to wait 70 s.
- **Windows.**
  - Every window starts on a mark set in its own step: `a`, `e`, `a1`, `h`, `p`, `a2`, `h2`, `f`, `q4`, `q5`, `cr` and the read marks.
  - Every forbid on the lua and chat logs has lines inside it.
  - The wire forbids need none.
  - Lint finds no window-owner, window-step or lua-end-mark fault.
- **Estimate.** About 150 s (timeout 350): Lapse is about 70 s from h2, and the rest about 80 s.
- No task ids in the generator's code comments.

## 4. Left open for the first runs

1. **SHEET 7 point 2:** does the click open a gossip with 2460 listed? A menu condition (open check 7) or a direct quest frame makes
   Accept cannot judge. Record what opened.
2. **SHEET 7 point 3:** does `/salute` carry Shenthul's GUID, so that the chat line is `You salute Shenthul.`? This needs a benilla
   chat log of a targeted text emote; no kept run has one.
3. **SH1 `seen 3401` in the Setup:** an expect, which needs Rogo to come into view of him after the hop. trt's slot reset puts Rogo
   back at his seed spot before every run. If that spot is in the Cleft of Shadow, he is in view before `s0` and SH1 is red. Read Rogo's
   seed position once.
4. **Timing on a slow world (SHEET 7 point 5):** the windows are a+4..a+9 for the salute, and h2+52..59 / h2+61..67 for the fail. A
   world that misses them should be recorded with its stamps before any window is widened.
5. **The rows run:** only after og-rows is applied and the world restarted. The class must read `CreatureEventAI`.

## 5. SHEET changes in this commit (from the og-rows GO review, C1)

- D3 is now **accepted** (DECISIONS 2 default). Rows cannot drop the guard call by sight: `CreatureEventAI` caches the template flag
  before any SPAWNED row runs, and clearing the flag would change the C++ worlds too. DECISIONS 2 is marked as taken.
- Module defect 6 (low) is added to 8.2: `npc_shenthulAI` inherits `ScriptedAI::MoveInLineOfSight`, which has no guard call. The fix
  is an override that calls `sGuardMgr.SummonGuard` under the condition of `CreatureEventAI.cpp:1405-1409`.
- The counts are updated: D open 0 and accepted 4; module defects 6 (doc 2, low 2, trivial 2). The card's texts do not mention D3.

## 6. Edits

| file | change |
|---|---|
| `og_cards.py` | `trtoffer` stride 2; the `.gps` watcher in `LUA_OG`; `SHEN_GO` = `.go creature 6594`, `SHEN_XYZ`, `NEAR`; `same_level()`, `gm_off()`; Early re-anchored on `a1` with the 4 s forbid and the 4-9 s expect; Again's own a2 pair; Lapse re-anchored on `h2` with the 52-59 / 61-67 reads and the one-salute forbid; header and quotes |
| `Shenthul/og-shenthul-salute/card.toml` | regenerated |
| `SHEET.md` | D3 accepted, module defect 6, counts, DECISIONS 2 taken |

## 7. After the first runs

Runs i3-20261110-094529 (rows) and i2-20261110-094533 (C++): Setup, Accept, Again and Clean green; Early, Salute and Lapse
cannot judge on both, each on the premise chat line "You salute Shenthul." (0 lines). The salute itself worked; only the read was
wrong.

- **What the client printed.** `benilla-home/Logs/WoWChatLog.txt` (the judge's `chat` log) of the rows run, lines 47, 48 and 51:
  `09:47:25.727  You salute Shenthul with respect.`, `09:47:33.727  ...`, `09:48:52.737  ...`; the C++ run, lines 52, 53 and 56
  (`09:47:50.431`, `09:47:58.435`, `09:49:17.647`). This is the text emote with a target ("You salute %s with respect."), so
  Shenthul was targeted and the server answered with the targeted text emote. "You salute Shenthul." is not a substring of it,
  because the full stop follows "with respect".
- **The server received each salute.** `wire.log`, rows: `emote 66 by player [0x92]` at 09:47:25.726, 09:47:33.726, 09:48:52.734
  (lines 1570, 1578, 1616); C++: `emote 66 by player [0xbf]` at 09:47:50.429, 09:47:58.434, 09:49:17.644 (lines 1633, 1641, 1679),
  each within 0.1 s of the `og salute` Lua line (`lua.log` 12, 14, 25 in both runs).
- **The quest logic reacted as the SHEET says.** `lua.log`, both runs: `og q complete=no` after the early salute (line 13),
  `og q complete=yes` after the salute in the window (line 15), `og q complete=failed` before and after the late salute (lines 24,
  26); the chat log has `The Shattered Salute failed.` (rows line 50, C++ line 55). Shenthul's salutes `emote 66 by 3401` came 6 s
  after each accept.
- **trt sees text emotes.** The `chat` log is the client's `WoWChatLog.txt` (`crates/trt/src/testrun/logs.rs:469`), which records
  the line; no trt change is needed.

Fix: `SALUTE_CHAT` in `og_cards.py` is now `"You salute Shenthul with respect."` (the three premises of Early, Salute and Lapse and
the Early quote), and SHEET rows SH4, 5 Early and 7 point 3 say the same. The windows are unchanged and stay inside their steps:
the recorded lines fall 0.07 s after `e`, `p` and `p2`, the early one 3.2 s (rows) and 3.4 s (C++) after the accept, inside a1+5.
