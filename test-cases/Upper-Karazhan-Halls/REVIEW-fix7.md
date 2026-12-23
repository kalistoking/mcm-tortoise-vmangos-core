# Upper Karazhan Halls card fix round 7: uk-kruul's swing animation on both worlds (cards/ukh-fix1 on 1c379366c), 2026-11-29

**Verdict: GO, for 8e47f9e0f plus the two text fixes committed with this review.** H2's swing clause loses its `when` and
reads 9-13 `melee by 59991 on player` in 52 s on both worlds, because the rows now send the same packet as the C++ (script
5999110 step 2, script command 160). The count range holds on every w2 run, and the H3 forbid still holds. `--check` is up to
date, `trt lint-cards` passes the 27 uk cards clean, and `trt play <id> --dry` returns rc 0 on all 27. Release:
`dist\trt-0.2.1-5c46fece7-b36bf6d4f5`. **The clause is red on w1 until w1 runs a core with command 160 and has the rows step**
(see 4).

Read against:
- the C++, `modules/mod-upper-karazhan-halls/src/boss_kruul.cpp` l.141-150 on fork/1181dev 7d3eaf06d: on CAST_OK,
  `SendAttackStateUpdate(HITINFO_AFFECTS_VICTIM, GetVictim(), 0, SPELL_SCHOOL_MASK_NORMAL, 0, 0, 0, VICTIMSTATE_NORMAL, 0)`;
- the core command, fix/script-attack-state (`ScriptCommands_attackstate.cpp`). The handler makes the same 9-argument call
  from the step's source to its target with hitInfo 2, state 1 and damage 0. The review is `<wow>\scratch\uk-k2-core-review.md`;
- the rows step, trt rows/uk-rows `Claude outputs/d6-wip/uk-rows/` (as_rows and `delta/20261129150000_world.sql`): 5999110
  step 2, command 160, target type 1 (his victim, as the cast step's), delay 0, after the cast with data_flags 8;
- the w2 runs w2-20261128-212210, w2-20261129-034822, -073059 and -100029, and the w1 runs w1-20261128-223203, w1-20261129-045706,
  -083857 and -110914 (each `uk-kruul__pc__...\wire.log`). The earlier runs, w2-20261128-173856 and w1-20261128-184932, have no
  attack start line.

## 1. The count range

The window is from his first `attack start by 59991 on` line to +52 s:

| run | swing lines | strike starts | first start | last swing |
|---|---|---|---|---|
| w2-20261128-212210 | 13 | 13 | a+1.97 | a+50.31 |
| w2-20261129-034822 | 13 | 13 | a+1.98 | a+50.60 |
| w2-20261129-073059 | 13 (one on `player-66`, Mago) | 13 | a+1.99 | a+50.49 |
| w2-20261129-100029 | 13 | 13 | a+2.01 | a+50.55 |
| w1 (all four) | 0 (the old core has no command 160) | 13 | a+2.0 | - |

- 13 is the structural maximum. The strikes come at 2 + 4k s, so the 13th is at a+50 and a 14th would be at a+54, outside the
  window. A late clock only lowers the count, and 9 leaves room for four casts the checks refuse. On the rows the event's
  2000/4000 ms timers give the same 13 starts (w1 above), and step 2 runs in the same pass as the cast (both delay 0, same key,
  loaded by `ORDER BY id, delay, priority`), so the swing lines fall on the starts' stamps.
- Each swing is one line, `melee by 59991 on player 0 state 1`. Damage 0 prints as `player 0`, and VICTIMSTATE_NORMAL as
  `state 1`. The rows' handler sends a byte-identical SMSG_ATTACKERSTATEUPDATE (same caster, victim, hitInfo, school, damage,
  absorb, resist, state and blocked), so its line is the same text. The `expect` substring `melee by 59991 on player` also takes
  a swing on a bot (`player-66 0 state 1`, w2-073059). That is right for "at his victim", and it is the same on both worlds.

## 2. The forbid still holds

H3 forbids `on player 1`..`9` (a swing with damage) and `on player 0 state 0, 2-7` on One. The strike's packet, `player 0
state 1`, is outside that list on both worlds, so the rows' new step cannot redden H3. Two old gaps are unchanged and are not
from this change. State 8 (deflect) is not in the list. A real swing whose damage is absorbed in full would print
`player 0 state 1` like the strike. Neither appears in any run, and Kruul's `DoMeleeAttackIfReady` is commented out.

## 3. Fixes made in this review

- SHEET H2 "Card reads" still said "count 13-16 over 60 s". It now says 9-13 in 52 s for the starts and for the swing lines,
  which is what the card reads.
- The card's notes (uk_cards.py, then card.toml) still said "the rows send none, so that clause is not applicable there". They
  now say the swing is read on both worlds and that the rows send it with command 160. `python uk_cards.py`: 1 card changed.

## 4. Checks and risks

- `python uk_cards.py --check`: up to date, 27 cards. `trt lint-cards` on the 27 uk-* folders: 27 clean, 0 errors. (The
  dungeon folder also holds 18 legacy a17*/b206/ar22 cards, which carry their old errors.) `trt play <folder> --dry`: rc 0 on
  all 27. `b'\r'` count is 0 in uk_cards.py, SHEET.md and uk-kruul/card.toml.
- **Risk, w1.** Without `when`, the clause is FAILED on a world whose exe lacks command 160: the old loader refuses the row as
  reserved. It is also FAILED on a world that lacks the delta or the regenerated as_rows. Rerun uk-kruul on w1 only after the
  core is installed and the delta is applied, followed by a restart. w2 is unaffected (it runs the C++).
- Note, parity: the swing follows a cast the rows' TryToCast accepted, where the C++ follows DoCastSpellIfCan's CAST_OK. A
  refused cast retries on the next update in the C++, but waits 4 s on the rows. This difference comes from the cast step and
  is older than this change. It shows only when Kruul cannot cast, which the card never sets up.
