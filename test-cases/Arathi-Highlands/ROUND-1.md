# Arathi Highlands: round 1

The cards ran once per mode: rows on w1 and C++ on i2.

| card | rows run | C++ run |
|---|---|---|
| ah-sunken-treasure | w1-20261114-175717 | i2-20261114-180443 |
| ah-death-from-below | w1-20261114-180124 | i2-20261114-181135 |
| ah-death-from-below-lost | w1-20261114-180425 | i2-20261114-181707 |
| ah-new-plague | w1-20261114-180946 | i2-20261114-182700 |

ah-sunken-treasure-lost and ah-new-plague-lost were green. Their card.toml files changed in this round only in the shared helper Lua line: the death record and the new guard function. Neither card counts deaths or uses the guard.

Times in the run log are UTC, one hour behind the wire and lua logs.

Classes: **card**, **module**, **rows**, **world** and **tool**.

## A cause shared by three cards: every kill was counted twice (card)

The death record counted both "X dies." and "You have slain X!", and a kill by the lead prints both lines.

- w1-20261114-175717: the surge fight ended (`k`) at 17:59:44.1, after the first surge's death only.
- i2-20261114-181135 lua: `ah naga dead=10`.
- w1-20261114-180124 lua: `ah naga dead=14`.

**Fix:** the record counts "dies" only.

## ah-sunken-treasure (both modes)

The escort ran on both modes.

**Walk: 265, 266 and 267 out of their windows (card).** The windows came from the SHEET and were early.

| line | point | measured (w1 / i2) | the path's points | old window | new window |
|---|---|---|---|---|---|
| 265 | 4 | acc+20.9 | 20.8 s | 11..18 | 18..25 |
| 266 | 5 | +22.2 / +23.2 | 23.0 s | 13..20 | 20..27 |
| 267 | 8 | +42.8 / +43.7 | 43.6 s | 32..42 | 40..48 |

The points' times come from the `script_waypoint` 2768 waits.

**Fix:** the new windows. The SHEET's PH4 row and its card text are fixed too.

**Cave: `seen 2776` red on w1 (card).** The Walk step held to acc+44 and then read for about 9 s, so the Cave mark `cv` came after the summon.

- The surge was seen at 17:59:06.1, and `cv` was at 17:59:07.

**Fix:**
- Walk ends when 267 is heard, at most acc+50.
- The three line reads become one read.
- The `.gps` probe is dropped. The `.quest status` reply is now the chat line inside the forbid's window, which ends at `qwe`.
- `cv` now falls about 4 s before the summon.

**Cave and Back: 270 matched at the accept (card).** The pattern "harness" also matches -1000264, "... attempt to harness the power ...".

- lua: `say270=off dt=-118.6`.
- This ended the `p11` until at once and broke Back's 271 read and premise.

**Fix:** the pattern is now "I have harnessed".

**Cave on i2: Phizzlethorpe killed, cannot judge (card).** wire 18:09:02.412 `hp- 2768 0/1764 (-67)`. The lab character needs about 38 s per surge, and two surges kill the professor in 40 s.

**Fix:**
- In the fight tick, the combat log's hits on him (melee and Frost Nova 14907) are summed.
- Each 530 of hits (30 % of his health) fires a FALLBACK `.damage 8000` on the selected surge. It fires only after the surge has been the selection for two ticks, at most once in 3 s, and it is counted.
- After the windows, a `.damage` fallback replaces the `.aoedamage` fallback for a surge left standing. His faction 113 is neutral and may be a valid AoE target.
- The `attack start by 2776 on` check is now `per_unit`, so it counts two distinct surges and no longer weaker than intended.

**Cave on w1: the second surge only after the first died (rows, not fixed).**

- w1: the first surge died at 17:59:44.015, and the second was seen at 17:59:44.06.
- i2 summons both in one tick (18:08:22.373).
- The cause: generic_scripts 4500023's two `TEMP_SUMMON_CREATURE` rows (delay 10, priorities 1 and 2) carry data_flags 144. 144 is 0x80 `SF_GENERAL_HOLD_WHILE_VICTIM` plus 0x10. Once the first surge attacks him, the second summon is held.
- **Cheapest fix:** a package delta that sets data_flags 16 on both summon rows, which keeps only the 0x10.
- On rows, `seen 2776` mn=2 in cv..s+2 and `attack start` per_unit mn=2 stay red until that delta lands. No expect_fail: the divergence stays visible.

**Back, End and Turn-in (card).** All follow from the causes above: the "harness" match, the double count, and the escort's death.

## ah-death-from-below

**Credit red on both modes (card).** The double count ended the wave fights early:

- Wave 2 was never fought: `w2aoe=none` at a count of 6.
- The wave-3 `.aoedamage` left a naga standing.
- So 667 never completed.

**Fix:**
- The count is "dies" only.
- The wave fallbacks reach 40 yd instead of 30, for the casters.
- They stay under GM. Shakes took no blow from them: the 8000 hits fell only on the naga and a toad in both runs.

**Accept and Credit on w1: `State=0x5` and `State=0x0` red (card).** That state is the C++ escort AI's own. A rows world has no escort AI to print one.

**Fix:** `.npc aiinfo` is now recorded and not judged, as in the Westfall model.

- SH2 stays judged by npc flags 0 and by no move.
- SH6 stays judged by npc flags 2 and the credit.
- The SHEET's card text is fixed.

**Accept on w1: the forbid "no move 2610" red (rows, not fixed).**

- wire at the accept: `move 2610 walk to -2086.4 -2028.8 3.2 2 pts 1 ms`.
- The cause: quest_start_scripts 667 step 5 is `TURN_TO` (35) to o 2.67, "faces the sea", and it sends a facing move. The C++ `SetOrientation(2.67f)` (`ah:308`) sends no packet.
- **Cheapest fix:** a package delta that drops that step. The other option is a core `TURN_TO` mode that sets the orientation without a packet.
- The forbid stays.

## ah-death-from-below-lost

**Away: "fell through after a teleport" on both modes (card).**

- The walk south off the dock stalled: the run log `walk 105.4 yd -> walked 17.9 yd, blocked at X -2085.5 Y -2049.7`.
- The `.go` fallback then went to (-2071.3, -2142.8, 25.85). The floor there is a steep rock at 25.6, and the lead slid to 21.92.
- The walk back north along the same line was not blocked (w1 track.log).

**Fix:**
- The legs follow that northbound track in reverse: (-2086.1, -2048.9), (-2085.5, -2056.0), (-2079.6, -2121.0), (-2077.3, -2136.8).
- The legs end at (-2071.0, -2141.4), where the lead stood for 7 s at z 22.0. vmapfloor gives 21.909 there.
- That spot is 114 yd from Shakes and is also the `.go` fallback.

**Accept on w1:** the same State clause (card, fixed) and the same `TURN_TO` move (rows, not fixed) as in ah-death-from-below.

## ah-new-plague (both modes)

**Jorell: Kinelory killed by the lead's own fallback (card).**

- i2 wire 18:33:18.385: `melee by player on 2713 8000`.
- w1: `hp- 2713 0/1436 (-1265)`.
- Jorell was never fought (`jorell=no`), yet `jaoe=fallback` fired: its condition did not ask whether his fight began.
- Under `.gm on` the lead is neutral to every unit, so she was a valid AoE target.

**Fix:**
- The fallback needs Jorell to have been taken as a target.
- It sends `.aoedamage` as the player, without GM. Her faction 231 is friendly to One, so she is no valid target.

**Hammerfall: the lead never hit her attacker, and the step ran out before Jorell (card).**

- Hammerfall's until had no `face`. The run log shows no `face target` line from 17:31:15 to 17:33.
- `FollowUnit` on a hostile is refused: `follow: refused — ERR_INVALID_FOLLOW_TARGET` every second from 17:32:04.
- The one swing was refused: wire 18:32:06.717 `swing refused: facing`.
- The grunt 2619 held her 74 s (18:32:04 to 18:33:18), and the 120 s cap ended the step.

**Fix:**
- A melee hold in the Hammerfall step, so the lead turns to the foe and walks into reach.
- `face = true` on the until.
- The cap is now 180 s after -1000949, and the step's timeout is 340 s.

**Escape, Finish, Gone and Turn-in, and the FAILED forbid (card).** All follow from her death.

## Checks

- `python -I ah_cards.py` and the same with `--check`: up to date.
- `lint-cards`: 6 cards, 0 errors.
- `play --dry` on all six cards: ok.

## Order for round 2

These orders stand:

- ah-sunken-treasure-lost before ah-sunken-treasure.
- ah-death-from-below before ah-death-from-below-lost, then 420 s before either Shakes card again on that world: Shakes is gone for 400 s.
- ah-new-plague-lost before ah-new-plague.
- Never Phizzlethorpe's and Shakes's events at once.
