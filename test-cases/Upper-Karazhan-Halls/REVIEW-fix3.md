# Upper Karazhan Halls card fix round 3: review (cards/ukh-fix1, bd68452b1 on 280b235c6), 2026-11-29

**Verdict: GO** after the two changes below. They are made in `uk_cards.py` and the cards are regenerated: `--check` is up to date,
`trt lint-cards` passes the 27 uk cards clean, and `trt play <dir> --dry` returns rc 0 on all 27 (dist `trt-0.2.1-cd676f680-b36bf6d4f5`).
Release: `dist\trt-0.2.1-cd676f680-b36bf6d4f5`.

Read against:
- the diagnosis `<wow>\scratch\uk-w2-r3-reds.md` (1b, 2, 3);
- the core and module at `<wow>\scratch\wt-core-uk` e86532cc0 (`Commands.cpp`, `Player.cpp`, `Unit.cpp`, `ScriptCommands.cpp`, `bk`, `bg`, `sp`)
  and the rows package `sql/d6/upper_karazhan_halls_as_rows.sql`;
- the spell and EventAI rows in `sql/base`;
- the runner's judge at trt main cd676f680 (`crates/trt/src/testrun/judge.rs`, `anchored`);
- the uk-kruul wire logs of w2-20261128-212210, w2-20261129-034822 (round 3) and w1-20261128-223203, w1-20261129-045706.

The card.toml diff 280b235c6..bd68452b1: 24 cards change only their `TC release` line. uk-council-pawns, uk-gnarlmoon-intermission and
uk-kruul change only in the three items below.

## The three items of bd68452b1

1. **uk-council-pawns, Heal: `rehold("Pawn")` is right. No change.**
   - The step's checks mean a Pawn: `hp- 59972` and the Bishop's Heal 51214. The C++ gate (`bk:67-85`) reads only each Pawn's health
     within 40 yd. The push's `pick("Pawn")` now finds the Pawn already selected, so no running swing moves to a new target.
   - No judged mechanic changes. In rounds 2 and 3 the swing had already moved to the Pawn, and the hold had followed it (`holds 0x...166b`).
     So One meleed the Pawn then as well; only the stray first press at the Rook is gone.
   - The `face = "target"` turn before the press is the card's turn, so cd676f680's face settle covers it.
2. **uk-gnarlmoon-intermission, the owl steps: the `.go xyz` is right and legal. One flaw is fixed.**
   - **The core accepts it:**
     - `.go xyz` is `SEC_OBSERVER` (`Chat.cpp:258`). `ChatHandler::isAvailable` (`Chat.cpp:1242`) checks the account's security only.
       It never checks the GM flag, so `.gm off` does not block the command.
     - `HandleGoXYZCommand` (`Commands.cpp:8450`) and `HandleGoHelper` (`:8320`) check only the coordinates.
     - `Player::TeleportTo` (`Player.cpp:2613`) has no stun, root or combat check.
     - benilla snaps and acks every near teleport unconditionally (`wire_in.rs:263-273`).
     - So neither Blood Siphon 51084's stun nor combat stops the hop.
   - **What the hop changes:**
     - A near teleport without `TELE_TO_NOT_LEAVE_COMBAT` calls `CombatStop()` on One: his AttackStop, his attackers' AttackStop, and
       ClearInCombat.
     - It deletes no threat references, so the boss and the owls keep One on their lists and take him again on their next update. No
       module hook reacts to it (no `OnBeforeTeleport` / `OnUnitExitCombat` in the module).
     - The owl steps hold no melee, and no clause of theirs reads One's combat state.
     - Blood Siphon is not a channel and the hop is 38 yd (inside visibility), so the stun stays on. That is harmless: the Gaze is the owls'.
   - **Is the hop legal: yes, as Setup-like placement.**
     - The judged part is the owls' Gaze and One's moon swap, not One's walk.
     - The walk cannot be timed: Siphon is back about 0.75 s after each one ends.
     - A god bot near the owls would cover only G10, because G11 reads One's own `aura- player 51087` and moon aura. Siphon's random pick
       would also make the run non-deterministic.
     - A trinket breaks the stun only once per 5 min, and Siphon comes back at once.
     - So the floor-checked `.go xyz` is the shortest legal way. lint's `teleport-floor` reads the z as 165.77 + 0.25.
   - **The window after 12 → 9 s stays right.**
     - The owls have no C++: their AI is EventAI 5999703 / 5999803 on both worlds:
       - a timer in combat at 3 s, repeating every 3 s, from the zone aggro at the summon;
       - a cast by `TryToCast` with no `CF_INTERRUPT_PREVIOUS`, so a 4 s Gaze is never cut by the next timer;
       - 51087: castingTimeIndex 15, durationIndex 66, rangeIndex 3 (20 yd).
     - Worst case, after One lands (about o+0.2):
       - the cast starts at most 3 s later, which G10 reads in [o, ow];
       - the Gaze expires at about o+9.7;
       - the moon swap (`spell_owl_gaze`) comes at that expiry. It runs only on `AURA_REMOVE_BY_EXPIRE` with a living caster.
     - `ow` comes at about o+10.3 or later: 1 + 0.7 + the `.gps` reply + 0.5 + 8 s. The first owl dies one 0.6 s tick after that, so at
       about o+10.9. The kills therefore never cut the first Gaze.
     - The owl deaths are earlier than before, so they stay well inside the 55 s premise and the 60 s enrage.
   - **Flaw, fixed:** the `.gps` read did not clear `trtGX` / `trtGY` before it. In the Second step a lost reply would then have read the
     First step's place and passed the premise on stale data. `mago_place` already clears them. Now the select action clears them too
     (`trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player')`).
3. **uk-kruul, H7: the clause shape is right, but the anchor search started too late. Fixed.**
   - **The semantics are right:**
     - `anchored` (`judge.rs:2000`) takes the first anchor line from the clause's `after` mark. `k24` is a plain mark, so it gets no
       2 s lead.
     - The forbid reads [anchor, anchor + 1.5 s] at the event's own moment. The premise reads [anchor + 1.5, anchor + 6 s], on the same log
       with no tick lead.
     - A missing anchor is nelze, never a pass.
   - **Defect: `after = "k24"` misses the first Infernal.**
     - `k24` is `trtA` + 24, and the stamp lands 1-1.4 s after the attack line. In round 3, `k24` is 03:50:07.339, but the first Infernal's
       create line is at 03:50:06.990, before it.
     - The anchor was therefore the **second** Infernal (03:50:31.989). Its forbid window also covers the first Infernal, which is still
       alive and fighting. The text `move 59990 ` matches either Infernal, so a chase step of the first one in that window is a false red.
       If the step ends before a second Infernal, the clause is nelze.
     - **Fixed**: both clauses now use `after = "pw"`, as the diagnosis proposed. No Infernal exists before the pull, so the first
       `seen 59990 hp` is the Call's first Infernal. With several Infernals only the first one is judged, inside its own first 1.5 s,
       when no other exists.
   - **A `move` line inside the 1.5 s would be a real defect.**
     - The C++ roots the Infernal in `OnSummon` (`sp:227-230`), before its first update.
     - The rows do the same: Kruul's event 17 on the summoned 59990 sends script 5999111 (cast 22707, triggered, on itself).
     - While rooted, the chase sends no packet (no `move … stop` in any log). A move before 1.5 s means the Root was missing or came late,
       which is a rows ≠ C++ finding.
   - **Read by hand against the logs:** `trt play` has no re-judge mode. The fixed clauses pass in all four logs:

     | run | create line | first move |
     |---|---|---|
     | w2 r3 | 03:50:06.990 | 08.789 (+1.799) |
     | w2-212210 | 21:23:52.366 | 54.181 (+1.815) |
     | w1-223203 | 22:33:47.438 | 49.254 (+1.816) |
     | w1-045706 | 04:58:51.490 | 53.306 (+1.816) |

     In each run there is no move in [0, 1.5 s] and one move in [1.5, 6 s]. So the C++ and the rows behave the same.

## Checks

- `python uk_cards.py --check`: up to date, 27 cards.
- `trt lint-cards` on the 27 uk card folders: 27 clean, 0 errors. `teleport-floor` checked 96 points.
- `trt play <dir> --dry`: rc 0 on all 27 with dist `trt-0.2.1-cd676f680-b36bf6d4f5\trt.exe`.
- The changed files are LF only, and the only TABs are in `uk_floor.tsv`.

## Open for the run

- The owl spot still has no line-of-sight proof. The `.gps` premise proves the range only, so a Gaze missed for LOS would show as a
  G10 red with the premise green.
- The G11 margin is about 1 s in the worst case: the Gaze timer fires just as One lands, and the cast runs its full 4 s. If the first owl
  kill comes before `aura- player 51087`, the swap is not written. The kill tick order decides it.
- H7's premise accepts a move up to 6 s. Suppose the Root were missing, the victim were in reach at the create, and a target switch moved
  the Infernal within 6 s. Then the premise would pass on the switch. In all four logs the victim is 3 yd off and the first move comes at
  +1.8 s, so this is not seen. A tighter premise (1.5-3 s) would close it.
- uk-council-pieces (1a) and uk-sanv-feedback (1c) rest on the runner's face settle and 51195 in cd676f680. Their cards did not change.
