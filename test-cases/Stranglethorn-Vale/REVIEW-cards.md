# Stranglethorn Vale card review (tc/cards-new-way at b879f32b4), 2026-11-14

Scope: the four cards built by `test-cases/Stranglethorn-Vale/sv_cards.py`:
- sv-yenniku (Orko): Setup, Accept, Gem, Soul, Back, Turn-in;
- sv-transpolyporter (Orko): Setup, NoItemBB, ItemBB, ItemDM, NoItemDM;
- sv-heart-of-hakkar (One): Setup, Accept, Reward, Run, Kneel, Ritual, Blast, Yell, Ritual end, Home;
- sv-stranglethorn-fever (One): Setup, Accept, Reward, Yell, Wave 1, Wave 2, Wave 3, Loot, Reset, Fin.

They were checked against:
- SHEET.md, all sections (the rows W, Y, T, H, F, Q; plan 5 / 5.1; DECISIONS; open checks 6; lab notes 7; defects 8.2);
- the module's C++ (`fork/1181dev:modules/mod-zone-stranglethorn-vale/src/stranglethorn_vale.cpp`);
- the core: `ScriptedEscortAI.cpp` (`Start`, `MovementInform`, the end of the line), `Creature.cpp` (`ForcedDespawn`, `DisappearAndDie`, `Respawn`), `GameObject.cpp` (the trap proximity), `Commands.cpp` (`.quest status` at 4276, `.npc info` string 539, `.npc aiinfo` at 10715, `.aoedamage` at 2954), `ScriptMgr.h` (`FACTION_ESCORT_N_NEUTRAL_PASSIVE` = 113);
- the fork's base SQL by `git show`:
  - `script_waypoint` 14875 (13 points);
  - `creature_template` 14875 (`speed_run` 1.14286, so 8 yd/s);
  - `spell_template` 24221, 24425, 3607;
  - every `creature` row within 50 yd of Unbagwa, Yenniku, Molthor, point 6, Fin and both pad landings;
- the runner's `judge.rs` (`MARK_LEAD_MS`, `owner_span`, the anchors), `timeline.rs` (the until marks), `wire.rs` (the line shapes and the 60 yd `NEAR` for ground moves), `card.rs` (`click`, `use`, `melee`, the `lab` precondition);
- the Westfall review and `test-cases/README.md`.

There was no DB access, no lab run, no game client and no sub-agent. The fixes are in the generator only, and the cards were regenerated from it.

Tool checks, after the fixes:
- `sv_cards.py`, then `sv_cards.py --check`: up to date, 4 cards. The generator was mixed CRLF/LF at b879f32b4 and is LF now: 0 CR.
- `lint-cards test-cases/Stranglethorn-Vale`: 4 cards, 4 clean, 0 errors, 0 warnings (teleport-floor: 4 points checked).
- `play --dry` (dist `trt-0.2.1-787508e4-b15a05c378`): all four resolve ("self-contained", precondition `lab=false`).

| card | as built | after the fixes |
|---|---|---|
| sv-yenniku | **NO-GO**. F1: the gem is never used, so Y1-Y4 and Q1-Q2 fail on both worlds. | **GO** for the first runs. C++ and rows: every judged step green expected (rows r150 equal). |
| sv-transpolyporter | **GO**, with F7: its `lab` read was `.npc aiinfo` with nothing selected, a no-op. | **GO**. C++: all green. Rows: NoItemBB and NoItemDM declared (D3), ItemBB and ItemDM green. |
| sv-heart-of-hakkar | **NO-GO**. F1 (no accept), F2 (H10 never judged), F3 (H12's window misses the spawn-out), F4 (H16 reads a line the wire never writes), F5 (H6-H8 can start before their window). | **GO** for the first runs, with the lab points of section 4. C++: every judged step green expected. Rows: Reward red (declared); every later step cannot judge by its premise. |
| sv-stranglethorn-fever | **GO**, with F6 (a quote). | **GO**. C++: all green expected. Rows: Yell declared (D12); the waves, Loot, Reset and Fin cannot judge by their premise. |

---

## 1. Findings and fixes

### F1 (blocker, sv-yenniku Gem and sv-heart-of-hakkar Accept). `UseItemByName` does not exist in benilla
benilla at 15a05c378 has no `UseItemByName`. The Gem loop calls it in a pcall-free until, so the Soul Gem is never used. Mark g only comes by the loop's fallback, and Y1, Y2, Y4, Q1 and Q2 fail on both worlds. In the Heart's Accept the call is a Lua error and 8183 is never offered.
**Fix:** a helper `trtuse(id)` in the card's Lua: the bag scan, then `UseContainerItem(b, s)`, which is a player's right click and the pattern of the Ashenvale and Dun Morogh cards. The Gem uses `trtuse(3912)` with Yenniku selected; the spell (3607, an enemy target) takes the selection. The Heart's Accept uses `trtuse(19802)`. The header prose now says so.

### F2 (blocker, sv-heart-of-hakkar Blast). H10's window was empty
The step ended at b0 (p7 + 14 s), but `gone 15069` counted from `b0+0.5` (no lead with an offset). The window was clipped at the step's end, so it was never judged.
**Fix:** Blast holds to p7 + 19.5 s. The Heart's `ForcedDespawn(2000)` after 24215 at p7 + 13.1 s puts the `gone` at about p7 + 15 s, inside p7 + 14.5 .. 19.

### F3 (blocker, sv-heart-of-hakkar Ritual end). H12's window came after the vanish and was clipped
The servants cast 24221 Teleport Spawn-out at 25.5 or 26.5 s (`sv:428`). It is an invisibility aura (aura 18) with about 1 s of cast, so One loses them at about p7 + 26.5 .. 28. The 30 s timed despawn comes after that. The window was p7 + 28 .. 33, but the step ended at p7 + 30.
**Fix:** e0 = `at(trtP7, 26)` (read 2 s early), `within = 7`, and the step holds to p7 + 34 s: p7 + 24 .. 33. The `max = 4` and per-unit count stay.

### F4 (blocker, sv-heart-of-hakkar Home). H16 judged a move the wire never writes
The wire writes a ground move only for a mover within 60 yd of One. The leg to his spawn (point 13) starts at point 12, 69.9 yd from One's spot (-11827.0, 1319.5). The legs to points 11 and 12 start 68 yd off. The legs One can see are the ones to point 8 (from point 6, 4 yd off, at p7 + 25 s), point 9 (from 28 yd) and point 10 (from 33.5 yd), all by about p7 + 30 s. That is before Home's window opened.
**Fix:** H16 moves to the Ritual end step: at least three `move 14875 run to ` lines (or `?run`) in p7 + 24 .. 34 s. He stands still from p7 to p7 + 25 s, so every move in the window is a leg home. No end point is matched because pathfinding may shift a point under the 0.1 yd rounding. Home now reads only H17: h0 = `at(trtP7, 34)` (read 2 s early). `gone 14875` is expected within 22 s; at 8 yd/s over about 95 yd the end of the line comes at about p7 + 37 s. The `seen` is anchored on the `gone` with no offset.

### F5 (blocker, sv-heart-of-hakkar Run / Kneel / Ritual). H6-H8 could start before their window
The Ritual's mark r0 was set at the Ritual step's start. Run ended about 2.5 s after p6 (a 1 s read and the 4 yd walk), and Kneel added a read. So r0 could be 3 s after the saying, and its 2 s lead still missed spawns made in the same `WaypointReached` as the saying.
**Fix:**
- Run ends at its read of point 6, with a 0.5 s read.
- Kneel's until mark p7 (the saying, or the step's start) owns H6-H8 (`after = "p7"`, `within = 6`). Kneel then does the walk away and holds to p7 + 7 s.
- The Ritual step keeps H4's shot at p7 + 7.5 s.

The lint's window-owner check is clean.

### F6 (minor, sv-stranglethorn-fever Wave 1). F4's quote named the wrong time
The quote said "by w1 + 15 s", but the read is at rew + 19 s.
**Fix:** the quote says rew + 19 s, nine seconds after the wave's summon. Unbagwa is in combat as soon as `AddThreat` runs.

### F7 (minor, sv-transpolyporter Setup). The `lab = false` proof
The Setup said `.npc aiinfo` with nothing selected. The reply is "select a creature" (`Commands.cpp:10715`), so the read proved nothing, and it contradicted the header ("the world is not read by `.npc aiinfo`"). The `lab` precondition is judged on the chat after mark `ai`, and a release build fails it only if a knob line comes. No knob boss stands in Stranglethorn Vale.
**Fix:** the cleaner form the Crescent Grove, Deadmines and Frostmane cards use: `mark("ai")` with its reason and no command. The proof is as strong as the other three cards' (none of their subjects is a knob boss either).

### F8 (cosmetic). Pali in the shared helpers' prose
`GM_OFF`, `SELF`, `gps_probe` and `status_read` named Pali, but these cards play Orko and One.
**Fix:** they now say "the lead".

## 2. The builder's deviations: accepted or fixed

- The until marks are read 2 s early: verified in `judge.rs` (`MARK_LEAD_MS` = 2000, only for a mark with no offset; `within` counts from the mark; windows are clipped at the end of the step owning the `after` mark). Accepted.
- H6's place as a unit line " at -11818.5 1344.4 auras", with the -11818.6 alternative: accepted. -11818.55 is not exact in f32, and the wire's ×10 rounding can land either way. No other unit stands there, and the Heart is not selectable, so `.gps` cannot read it.
- The apes' spot by the count of `seen 1511` (the 6 yd is not expressible): accepted. The summons are made at the spot ±3 yd.
- H3's second `.gps` read is the until itself (trtpn: two replies in a row within 2 yd): accepted.
- The pads: the hop goes to the landing and Orko walks onto the pad. Accepted: the pads are type 6 traps with radius 2, and the landings are 5.6 and 6.4 yd off, so only the walk-on fires them.
- Fever: Reset is read after the loot, not at k3 + 2 s. Accepted: `ResetCreature` runs at the last death, and the flags stay until the next reward.
- F4 at rew + 19 s: accepted (F6 fixed its quote).
- H14 passes on "notip": accepted. The combat-log line "Spirit of Zandalar" is the judged clause, and the tooltip read is a second clause that never says a false yes.
- trash "n/a" with `trash_why`: accepted. Nothing hostile within 50 yd of Unbagwa, point 6 or either landing (by the spawn rows). By Yenniku stand grey Bloodscalps at 14-44 yd.
- H15 and H18 stay U: accepted.
- The plain-word patterns for 10473, 10474, 10537, the apes' yell and the buff are benilla's texts and unverified: accepted, named in the quotes.
- `expect_fail`: only i3 and w1, the rows worlds. sv-yenniku: none (r150 equals the C++). sv-transpolyporter: NoItemBB and NoItemDM (D3). sv-heart-of-hakkar: Reward, Run, Kneel and Yell. Today only Reward is red; the other three fall to cannot judge by `npcFlags: 0.`, and they are declared for a rows world that starts the escort. The header now says so. sv-stranglethorn-fever: Yell. Every later rows step has a failing premise (`npcFlags: 0.` from f2, the wave counts, `2797=1`). D6 (H14) and D9 are called open, never accepted. No `rows:` depends yet, which is correct.
- The lead faction lines: accepted. Orko for 592/593 and the Transponder's quest 2843, One for 8183 and 348/349 (neutral content).
- Setup is the shortest legal way: one hop, god mode, the premises and the AI read. The judged parts are a player's: the dialogs, the follow, the walk-on, the melee with `melee = true` before the long fight waits, and the loot.

## 3. Checked and sound

- The wave counts against `sv:592-626`: 3 gorillas, then 4 + Konda (5 attackers), then 5 + Mokk (6). Cumulative gor 3 / 7 / 12, tot 14. Each wave comes 10 s after the last death (the timer runs only while no attacker lives), so the w2 / w3 windows on trtKT + 9 .. 13 are right.
- Deaths are counted only from "X dies." lines. `.aoedamage` hits only valid targets (`AnyAoETargetUnitInObjectRangeCheck`), so Unbagwa at faction 113 is not hit, and nothing else hostile stands within its 40 yd.
- Faction 113 = `FACTION_ESCORT_N_NEUTRAL_PASSIVE`.
- The `.npc info` string 539 gives "Faction: %u." / "npcFlags: %u.", `.npc aiinfo` gives "AIName: %s (%s)", and `.quest status` gives "Quest ID: %u - [%s] - Rewarded: %s".
- Yenniku: `SpellHit` 3607 from a player with 592 INCOMPLETE gives faction 83, `CombatStop` and the stun emote. At 60 s `EnterEvadeMode` and faction 28. Y4's window ends 2 s after mark y4 (lead 2 s), and the read lands before the mark.
- H17: `DisappearAndDie` destroys Molthor for the client and `Respawn` recreates him, so the gone/seen pair is real. The Heart's `ForcedDespawn` is a real `gone`.
- H9: 24215 at p7 + 13.1 s, inside b0's p7 + 12 .. 16.
- The `.gm on` hops get 2 s of visibility, and `.god on` is in every Setup. There is no relog, so the Lua state lasts the card.

## 4. Left open for the first runs (lab points)

1. Heart: the visibility of Molthor at his spawn from One's spot (60.4 yd) for H17's gone/seen, and whether the escort's lost check keeps the escort alive with One 65 yd off.
2. Heart: whether `move` lines carry `run` or `?run` for the escort legs. Both are accepted.
3. Heart: H6's rounding of -11818.55, and whether the Heart's create line carries the summon's exact place.
4. Yenniku: whether Yenniku attacks Orko after `.gm off` on his spot. The level 60 aggro radius is about 5 yd, and Orko stands on him. Also whether the gem's `CombatStop` leaves him out of combat at g + 3.5 s (Y2), and that Orko's 15 yd walk does not pull a Bloodscalp (the nearest is 20 yd off BACK_AT).
5. Fever: that a gorilla does not stay out of reach, so no FALLBACK is needed. The count of `.aoedamage` blows is recorded in d1-d3.
6. Pads: the 8 s after the walk-on are enough for the teleport and the `.gps` read on the far landing.
7. The benilla texts of 10473, 10474, 10537 and the apes' yell (plain-word patterns).
