# War Effort card review (tc/we-cards at d885e8719, rebased on tc/cards-new-way 270248370), 2026-11-21

Scope: the five cards built by `test-cases/War-Effort/we_cards.py` and `we_floor.tsv`: we-collector-if, we-collector-org,
we-crystal, we-ch-attack and we-final-battle.

It was checked against:
- SHEET.md: the inventory (W, C, K, N, P, T, S, G), the D table, 1.13, the party, the card plan and spec (5, 5.1), the R1 plan,
  the open checks, the module and rows defects (8.2) and DECISIONS. The decisions in force: rows equal the C++; DECISIONS 3
  (defects 1, 2, 3, 7, 8 and 13 are judged as FIXED, red on C++ until built, with no `expect_fail`); DECISIONS 4 (i1 and i3,
  each card alone on its world);
- the module at fork/1181dev (`mod-event-war-effort`, every file). This covers the collector AI and its 60 s tick, the
  questgiver flag on the tick and on a gossip hello at the goal, bow 2 and cheer 4, the crystal (`playerDetected` from the last
  moving live non-GM player within 55 yd, the 2 s check, AggroAll or EnterEvadeMode, Whisperings 26198 1 s after the pull and
  20 s after a CAST_OK), Saurfang's timers and the wave trigger (the summons at -7067.77 966.62 with irand ±15, MovePoint to
  -6959.35 940.41);
- the core: `.wareffortget` / `.wareffortset` (the team is a number, a word reads as 0), `.wareffort info`, `.quest status`,
  `.npc info` (no mount field), `Player::TeleportTo` (CombatStop without TELE_TO_NOT_LEAVE_COMBAT), and the respawn (npc_flags
  back from the template);
- the world rows on 1181dev: quests 8542 / 8543 / 8492 / 8493 / 8795 / 8792, the names of creatures 15861, 15743, 15744 and
  21010, and the waypoints of Snowfall (110000) and Gorchuk (111000);
- the runner (read only): click reach and streaming (a miss stops the run), the FollowUnit refusal on a creature, `until`, and
  `anchor_on` (searched from `after` to the step end);
- the models: sx, ei, mr, kz and mg, with their reviews.

Every window of the five cards was checked by hand: both marks in one step, the read before its closing mark, a chat line
inside each chat forbid, and the C++ timer plus one rows tick.

## Tool checks after the fixes

- `python -I test-cases/War-Effort/we_cards.py`: wrote 5 cards. `--check`: up to date, 5 cards. LF only: 0 CR and 0 control
  bytes.
- `trt.exe lint-cards test-cases/War-Effort`: 5 cards, 5 clean, 0 errors. `we_floor.tsv` gained the Kills hop point
  -6966 944.
- `trt-0.2.1-667b0e00d-b383b27b03\trt.exe play --dry`, on each card: "ok: the card resolves and is self-contained".

## Verdict

| card | verdict |
|---|---|
| we-collector-if | **GO** after F2 and F11 |
| we-collector-org | **GO** after F1, F2, F3, F11 and the Leather reorder |
| we-crystal | **GO** after F4 (the Leave redesigned); its logout timing is a lab-first point |
| we-ch-attack | **GO** after F5, F6, F7 and F9 |
| we-final-battle | **GO** after F10 |

## Findings and fixes

1. **F1 (org, critical).** `.wareffortget` / `.wareffortset` took the team "horde". The core reads a word as 0, so the Leather
   goal was set on the Alliance 4304 counter. Item 4304 is shared by both teams. Fixed: every team argument is `HORDE = "1"`.
2. **F2 (both collector cards, critical).** The clicks came from the 8 yd spots, but the runner stops the run on a click out of
   reach (5.56 yd), and FollowUnit is refused on a creature. Fixed: `hop_near` before every click, accept and turn-in. It reads
   `.gps` and then does `.go xyz` 2.5 yd toward the lead's spot. For the walking heralds (`still`), the hop waits until three
   `.gps` reads agree within 0.5 yd (a waypoint pause) and hops onto him every 2 s while he walks.
3. **F3 (org).** A click inside the Restore could stop the run and skip the rest of it. Fixed: the second Maug click and its page
   read moved to an After step, past the Restore (recorded).
4. **F4 (crystal Leave).** The lead's `.go` out of 55 yd ends his combat by itself (CombatStop), and a walk-out never evades (K3,
   defect 11), so the clause could never judge the evade. Fixed: the lead stays 40 yd from the crystal and `.bot remove Two` logs
   the bot out. The premise is that the lead is in combat right before; the check is that his combat ends within 4.4 s. The
   Restore adds, invites, un-stays and summons the bot, then checks the party.
5. **F5 (ch-attack).** Saurfang's first attack can come at about 60 s, inside the old Wave step, so the Fight anchor could miss
   it. Fixed: Warn, Line, Wave and the fight are one step. There is a premise forbid on his attack before the wave.
6. **F6 (ch-attack).** Charge and Execute are judged as forbids from the fight's first attack: no `spell 22886` within 7.4 s
   (the FIXED defect 1: 8 s, the tick and 0.5 s; red on i1 until built), no `spell 7160` within 1.4 s. On final-battle they stay
   recorded, because his foe there is unknown.
7. **F7 (ch-attack).** T2 restored: 8 summons per unit, each `seen` in the x band -705x to -708x of the trigger. T3 stays recorded:
   the first move rides in the create block, not in a `move` line.
8. **F8.** The IFN name "Ironforge Infantryman" (15861) matches the DB. No change.
9. **F9 (ch-attack).** T6, the wave kills, sat in the Restore and would go red on i3. Fixed: it is a Kills step (in
   `expect_fail` on i3). The step hops to the summons' home (-6966 944) and runs a tab loop: select, `.die` a tick later, stop
   after 4 misses.
10. **F10 (final-battle).** The Gate step held to st+470, a guess at the arrival. The gate fight could also start while the lead
    still followed, outside its window. Fixed: Gate is merged into March. Saurfang's `.gps` is polled every 3 s until he is
    within 5 yd of the end of the march (or st+640), then the e1 read, 30 s, the e2 read. S8 and the recorded fight windows are
    anchored from the first march mark.
11. **F11 (both collectors).** The `.quest status` text was wrong. Fixed to the core's
    `Quest ID: %u - [COMPLETE] - Rewarded: Yes` (`qstatus_rewarded`).
12. **Org Leather.** The click came before the C3 read, so it judged the gossip-hello path, not the tick. Reordered: set the
    counter to the goal, premise npcFlags 3, hold 66 s, read npcFlags 1 (C3), and only then the click and the page.

## The builder's deviations

- **`.gobject near` → wire `go+` and the re-sight hop:** accepted. `.gobject near` lists unspawned DB rows.
- **The Horde rewards follow the DB** (8542: 10x21438 + 21510; 8543: 3x21438 + 21510): accepted. The SHEET's 21509 is wrong.
- **The spots moved to 12 / 10 yd:** accepted. The say range is 25 yd, and Saurfang has no proximity aggro at those spots.
- **One troop per kind:** accepted. TargetByName takes the nearest unit. T2 is restored (F7); T3 stays recorded (F7).
- **The crystal window of 4.4 s:** accepted (the 2 s check, a rows tick of 1.35 s and 0.5 s). The Whisper clauses stay in Pair,
  which is correct.
- **The priestess in her own step, P1 recorded:** accepted (the SHEET says so).
- **Charge and Execute recorded:** fixed (F6).
- **S6 as the fixed behaviour of defect 7:** accepted. It is now in the merged March step (F10).
- **No `.god off`:** accepted. The god-off lint forbids it, and every Setup runs `.god on`, so a rerun is unaffected.
- **The Horde texts and the `.npc info` mount recorded only:** accepted. The texts are unverified, and `.npc info` prints no
  mount field.
- **The collectors killed and respawned:** accepted. On respawn the npc_flags come back from the template (3), the stock is
  world-wide, and `.wareffortset` restores the counters to the values the Setup read.

## Rows (i3) expect_fail

| card | steps on i3 |
|---|---|
| we-collector-if | Gossip, Turn-in, Repeat, Goal, Day, Day 5 |
| we-collector-org | Turn-in, Repeat, Leather |
| we-crystal | Pair, Leave |
| we-ch-attack | Warn, Line, Wave, Kills |
| we-final-battle | Mount, Speech, March |

Every entry names the rows package we-rows. P1 and S6 are recorded on both worlds. The Setup, Restore and After steps stay green
on i3.

## Not-with

Each card runs alone on its world (`--trt-owns-world`, i1 and i3). Do not run it alongside any other we- card, si-colossus,
si-gong, si-tear or b298w: the stage 30050, the counters and the gong time are world-wide.

## A lab run must prove first

- The `.bot remove` logout lands inside the 4.4 s Leave window.
- The wave summons are `seen` at creation (77-93 yd from the spot).
- Saurfang reaches melee before 7.5 s, so the Charge forbid holds.
- NPC `spell` lines appear on the wire.
- Saurfang reaches the gate by st+640 (i1 red until defect 7 is fixed).
- What the Whisperings charm does to the lead.
- The walkers' pause detection in `hop_near`.
- The `.event <id>` output format.
