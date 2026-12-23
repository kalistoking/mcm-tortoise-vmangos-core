# Silithus cards: Opus card review

Reviewed: the ten cards of builder commit e68db3a1b (`si_cards.py`, `si_floor.tsv`), read against the
SHEET, the module sources (`silithus.cpp`, `npc_janela_stouthammer`, `npc_krug_skullsplit`), the core's
war effort (`HE.cpp`) and the runner's rules. Every finding below is fixed in the generator, and the cards
were regenerated from it. No lab, DB or client was used. The open lab checks are at the end.

Checks after the fixes: `python -I si_cards.py` and `--check` are clean, `lint-cards` reports
10 clean with 0 errors (no window-owner-maybe, lua-syntax or teleport-floor), and `play --dry`
says ok for every card.

## Verdict

| Card | Verdict |
|---|---|
| si-demitrian | GO |
| si-windstones | GO |
| si-solenor | GO |
| si-colossus | GO |
| si-larksbane | GO |
| si-romankhan | GO |
| si-tear | GO |
| si-fieldduty-a | GO |
| si-fieldduty-h | GO |
| si-gong | GO |

Every verdict is GO once the fixes below are in, with the lab checks still open.

## Findings that affect every card

1. **Clicks out of reach.** The cards clicked an NPC from the hop spot, 10-14 yd away. The client's NPC service range is 5.56 yd, so the click is refused and the run stops.
   **Fix:** `near_click` follows the unit with `trtnear(5)` until it is inside 9.9 yd for five ticks, then clicks. `dlg()` now uses it.
2. **GM lines sent to the old selection.** A selection made in a Lua chunk reaches the server only after that chunk's chat lines. As a result, `.die`, `.npc delete` and the `.quest` lines could land on the previous target: Krug, Janela, Demitrian or the lead.
   **Fix:** `safe_cmd` and `safe_die` pick the unit in one chunk. The next chunk sends the line only if the target is that name and alive. `die_if_alive` now goes through `safe_die`. Every `.quest add/remove` runs with SELF selected first, and so does Setup's `pre`.
3. **GPS reads not tied to their unit.** `gps_read` did not check which unit it measured.
   **Fix:** it now sets `trtGOk` to whether the target's name matches. Every distance chunk requires `trtGOk`.
4. **Duplicate code.** The generator imported the floor module twice and defined `lua_chunks()` twice.
   **Fix:** both duplicates removed.

## Per card

### si-demitrian (GO)
- **R2 (the prince's faction) was not judged.**
  **Fix:** Call reads `.npc info` and expects `Faction: 91.`. This is an open fix in the rows package, so Call is red on every world until it lands. The aiinfo class read in Call is now judged, not a premise.
- **The Guard step's `.npc delete` could hit Demitrian.**
  **Fix:** it now goes through `safe_cmd` and is sent only while the prince is the living target.

### si-windstones (GO)
- **The `.die` on the Duke and the Royal could land on the old selection.**
  **Fix:** both go through `safe_die`.
- **Open:** the stones' GO type and click range are a lab check.

### si-solenor (GO)
- **After the unmasking nothing hits Solenor.** The melee hold only faces and moves, so a mob that is never hit may not engage.
  **Fix:** a melee hold plus an `until` with `trtfg({SOL})`, which swings until he is gone.
- **The Cleaner's kill was unguarded.**
  **Fix:** it goes through `safe_die`.
- **Open:** whether Soul Flame lands before an early sight aggro is a lab check.

### si-colossus (GO)
- **The stage was never checked.** War effort UpdateStageEvents stops event 65 at stages 7 and 8, and stage 12 is COMPLETE.
  **Fix:** Setup reads `.wareffort info`, with the premise that the stage is not 7, 8 or 12.
- **The hive bit outlives the card.** The colossus' death ORs its bit into 30055, and the deferred save keeps it, despite the module comment. The core then restarts event 62 on every update.
  **Fix:**
  - Setup has a premise that 30055 is unset, 0 or 8.
  - Restore writes `.variable 30055 8`, which is a bit nothing reads (the command writes only nonzero values).
  - Restore then stops 62 and 65, disables 65, and checks that the event is no longer `[active]`.
- **The CO2 quote was wrong.** It now says the emote is a zone-wide monster emote.
- **The kill was unguarded.**
  **Fix:** it goes through `safe_die`.
- **The header was corrected to match.**

### si-larksbane (GO)
- **The window clock started 2 s early.**
  **Fix:** `trtRw = GetTime()`.
- **End carried an expect_fail, but End is green on rows.**
  **Fix:** End removed from `expect_fail`, and the header says why.

### si-romankhan (GO)
- **The Overlords count read a single name.**
  **Fix:** it counts all three with `trtds(OVERLORDS)` against a baseline `trtOv0`.

### si-tear (GO)
- **Setup did not record whether event 83 runs.**
  **Fix:** Setup records the `.event 83` read.
- **The hop and the stand were in the wrong places.** The hop landed out of click reach, and the Stand step measured from inside the battle.
  **Fix:** the hop is `FB_TEAR_C` (floor 2.61), and after the accept the lead walks back to a 10 yd stand (`TEAR_STAND`).
- **A premise could hide a red.** The Stand chunk's "si an o" premise is removed, the chunk now requires `trtGOk`, and the aiinfo class is judged.

### si-fieldduty-a (GO)
- **Thanks could never run.** `.quest add` refuses 8780 and 8781 because each is started by an item.
  **Fix:** the lead gets briefings 21263 and 21260, uses them and accepts each as a player. Both quests are removed with One selected, and the items are taken out. `quests_absent` gains 8780 and 8781.
- **End's expect_fail would pass for nothing on rows.** With no event, Janela never leaves, so End passes there.
  **Fix:** End has a premise that the abomination died once, and End is removed from `expect_fail`.
- **Report's option read was a premise.**
  **Fix:** it is now judged, so the rows fail outright.
- **Smaller fixes:** the dead `if False` code is removed, and the abomination's kill goes through `die_if_alive`.

### si-fieldduty-h (GO)
- **Krug's "Continue." never showed.** It needs 8731 to be incomplete, and `quests_absent` had just removed it.
  **Fix:** Setup takes out item 20810 and runs `.quest add 8731`.
- **Early's `.quest remove 8732` ran with Krug selected.**
  **Fix:** SELF is selected first.
- **The Hunter-Killer's kill was unguarded.**
  **Fix:** it goes through `die_if_alive`.

### si-gong (GO)
- **The ringer's world text was never seen.** It is SendWorldText, a system line, which trtwatch never matches against its patterns.
  **Fix:** the step reads it from the chat log, within 5 s of the reward.
- **The windows did not follow the module's timings.** By `si:2312-2346` the roots open at +1 s, the runes at +6 s, the barrier at +14 s and the war stage at +24 s.
  **Fix:**
  - `trtGr` is no longer set 2 s early.
  - The gate `go~` checks now run after the reward, within 3, 8 and 16 s.
  - The holds are ring+18 and ring+30.
- **The hop was out of reach.** It now lands on the gong platform (`FB_GONG_C`, floor 27.03), 3 yd from the gong.
- **Restore could crash on a missing read.** It sent nil when Setup read no stage or gong time; both lines are now guarded.
- **The prerequisite quest was missing.** `quests_rewarded` now marks 8742.
- **The header is corrected:**
  - The gates stay open after the ring (module defect 7, an open fix, named in the prose).
  - 30053 needs both its row deleted and the server's memory cleared before every rerun.

## Module fixes the cards judge (red on C++ until each lands, no expect_fail on a C++ world)

| Defect | Card | Step |
|---|---|---|
| item 3: a full bag loses the vessel in silence | si-demitrian | Full bag |
| R2: the prince's faction 91, restored by the rows package | si-demitrian | Call |
| item 2: Anachronos chases the infantry himself | si-tear | Stand |
| item 14: two Captain Blackanvils | si-fieldduty-a | Dialog |
| item 12: Janela's hello hides 8780 and 8781 | si-fieldduty-a | Thanks |
| item 13: the reset clears Janela's quest-giver flag | si-fieldduty-a | Reset |
| item 18: 8732 can be turned in only after a win | si-fieldduty-h | Early |

Item 7, the gates never closing again, is named in si-gong's prose only. A card cannot judge it without a second ring.

## Open lab checks

- None of the quoted texts has been checked against a live run.
- Anachronos' later scene windows depend on his movement.
- Whether the client streams the gates at about 113 and 133 yd (the tear and gong `go~` checks).
- At stages 0-6, a game event update could stop event 65 in the middle of the fight.
- Whether Soul Flame lands before an early sight aggro.
- The wind stones' GO type and click range.
- Whether the walk-free hops onto the gong platform land.
- One must be level 60 for the briefings, which have MinLevel 60.
- Before every gong rerun, 30053 must be cleared in the database and in the server's memory (a restart or `.reload variables`).
