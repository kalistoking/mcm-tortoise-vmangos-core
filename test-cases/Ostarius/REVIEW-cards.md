# Ostarius cards: Opus review before the first live runs (2026-11-22)

Scope: os-gate, os-gate-horde, os-intro, os-phases against SHEET.md, `mod-wboss-ostarius` on fork/1181dev (bo.cpp, bh.h) and the gaps checklist. One line per finding; the fix is in os_cards.py unless the line says otherwise.

- Ruling 1, the second player: the reader refuses a second own character (`party = ["One", "Pali"]`), so the SHEET's Pali is the party's bot Two (`companion`, `party = ["One", "Two"]`, `group = true`); os-phases is the only card that needs him.
- os-phases Setup: `.bot stay Two` before One's first hop (a grouped bot runs after its master's `.go xyz`), with a premise on the bot's "will stay." reply.
- os-phases Portal (P6) reinstated: One hops 1 yd from the nearest portal (`at`, GM off), `.summon Two`, `.bot stay Two`, `.bot command Two u go`; Two's `.gps` against the `at` landing gates both clauses.
- os-phases Portal: the reduced wave is read on the b+61.5 wave (b+59.5..b+63), gated on a use before b+58; the old `seen 80938` in u..u+10 could catch the full b+49.5 wave.
- os-phases Frost (F3, F4) reinstated: Two summoned beside a device, `.list auras` on Two ("id: 57003 ", gated on the pick and an 8 yd read), his use (`go~` in k..k+4, `go-` in k+2.5..k+8, gated on a 3 yd read); One's own read at f+26 forbids 57003 (the SHEET's "One without it").
- os-phases Melee (Q5) reinstated: Two stands at os-intro's stand (25 yd from the boss) from the end of Frost; `spell 28293 by 80935 hit on player-` in q+14..q+17 and q+29..q+32, each gated on a fresh `.gps` of Two in the 15-30 yd band.
- os-phases Enrage (Q6): an exact six devices added, gated on q - f < 39.5 (2 at start, then 4 at f, 6 at f+20, the enrage spawns that count; `bo:111`, `bo:464-471`). The old "at least four" clause stays.
- os-phases: a premise forbid in every push step: Two never starts an attack on anything but constructs and sentries, so the pushes alone set the boss's health.
- Card defect, os-phases and os-intro: `.gm on` during phases 1-3 takes One's threat offline. The rooted boss then takes the core's evade (SelectHostileTarget, OnLeaveCombat, no module yell) before the module's 120 yd test. All hops from the pull to the death are now GM off: `at` and `.go xyz` need the account level only.
- os-intro Evade (P8): the hop 130 yd off was in GM mode, so the core evaded with no yell and P8 was red by the card; it now hops with GM off. The P8 windows are widened to e..e+4 for the landing.
- Ruling 2, os-intro yells I3, I5, I6, I8 and I7: these hang on i5, and trtB is stamped up to 1.5 s after b. The windows now start 1.5 s earlier and are 3.5 s long (the SHEET's b+T row holds at both ends).
- os-intro K3: added `aura- player 57005` in b+46.5..b+50.5 (the construct's RemoveAurasDueToSpell 11 s after the scan, `bo:719-722`). The header's claim that the wire cannot carry it is replaced.
- Ruling 3, kept as the code supports them: the device folded into Frost (no step-local state needs its own step); the frost push at y+36 (a second Rain of Fire can land at y+33, `bo:791-815`); the boss reads at b+5..b+9 (the state holds unchanged b+0..b+18).
- Ruling 4, positions: G3 (5 yd) and G5 (3 yd) are now a `.gps` of the picked living watcher, gated on the pick. P3 and F1 are honest quotes: a gameobject takes no `.gps`. Y1 is an honest quote: a sentry is not selectable.
- Ruling 5: the Restore keeps god on. `.god off` fails the lint (god-off) and every Setup puts god on, so the god state stays as the card found it.
- Mode pattern: Mode C++ matches the plain class substring (`.npc aiinfo` prints it mangled); Mode rows wants CreatureEventAI and not the class; the W2 premise takes either; expect_fail covers only the Mode steps.
- Spell ids, timers and HP edges checked against bo.cpp: 26229 / 3000 ms, 57005 -> 16805 after 11 s, the 12 s / 10 s waves, 24669 / 21367 / 22479, 27993 / 19798 on 10 % steps, 23918 at q+10, 28293 static 15 s from q (the timer runs only in phase 4), and the edges 70 / 50 / 30 / 20 / 19 / 15 %. No change needed.
- SHEET defects stay red where measured: D1, D2 (gossip), D5, D6 (adds), D11, D14 and D15 are read by the same clauses on a rows world; no expect_fail beyond the Mode steps.
- NOT WITH now lists the other three ids per card. The lead lines: One for gate, intro and phases (with Two named as the bot playing Pali), Orko for gate-horde.
- Unverified until a first run: the bot's `u go` choice (the nearest gameobject; a portal nearer than the device would take F4's use), the cross-map `.summon Two` landing time (6 s wait), and Summon Player pulling One before the summon lands (the gates make that n/a, not red).
- New module defects: none beyond the SHEET's.

## Round 3 (runs i1-20261123-010640, -011030, -011414)

- os-gate and os-gate-horde, Lone and Turn-in: a Lua error, because benilla has no `GetNumGossipActiveQuests`, `GetNumGossipAvailableQuests` or `GetNumGossipOptions`. `trtgl` now counts the pairs that `GetGossipActiveQuests`, `GetGossipAvailableQuests` and `GetGossipOptions` return, halved and floored, as the Uldaman cards do. The active quest itself was there: `os gt2 title=Seeing What Happens`.
- os-intro, Phase 1 P4: the four constructs came at b+37.53, but the window `p34+3` began 49 ms later, because the hold puts p34 at b+34.58. The two P4 reads now run p34+2..p34+5 and p34+14..p34+17. `b` cannot be the anchor there: it is a mark of the Pedestal step.
- os-intro, Pedestal N2: not a card fault. No Ostarius run on i1 shows `spell 25425 by 80970`, while the wire does see the module's other triggered casts (57000, 57002, 57004, 16805, 26638). The module's `DoCast(nullptr, 25425, true)` (`bo:979`) casts nothing on the C++ world. The clause stays and stays red until the cause is read; the rows must equal what the C++ does.

## Round 4 (run w2-20261123-030249, os-phases on w2, C++; the trace not fetched)

Card fixes (os-phases only; os-gate, os-gate-horde and os-intro are unchanged):
- Frost F5: the module stops every wave while 50 constructs are alive (`bh:109`, `bo:544-545`); the run had 50 alive at f-5 s, so no frost wave could come. Fire now kills the constructs one by one in its idle time (y+8 to at most y+36): each is picked by name (`TargetByName`, then `TargetNearestEnemy`), and `.die` goes to the selection only while it is a living Gate Construct. They are the boss's temporary summons, so there is no `.npc delete` and no area damage. A Lua line records the count.
- Death X1 and Melee Q1, the devices' `go-`: they come 4-7 s after the portals' (d+6.7, q+6.5 and q+8.1 in the run). The windows are now d..d+8 and q..q+10.
- The Melee premise (Two hit the boss): in Frost the boss's Summon Player pulled One back before `.summon Two` both times, so Two landed beside the boss. A new `two_at()` hops, waits on the client for the pull (more than 11 yd from the boss, then within 11 yd again, at most 6 s), hops again and summons at once, inside the next 3 s gap. It is used for all three of Two's places: the portal, the device and os-intro's stand.
- Fire's attack forbid: each sentry's first Rain of Fire on a random player puts it in combat with him. The `attack start by 80939` lines came at the same ms as each first 24669, and three of them were on Two. A sentry is stunned and rooted (`bo:763`, `bo:772`) and never swings. The Fire and Frost forbids now allow 80939; the intro's phase-1 forbid is unchanged.
- Fire, the facing refusal: a construct's Conflagration 16805 held One from 03:05:21.987 to 31.953. The y0 push at 24.94 started his swing, and the stop sent at 25.336 never reached the server while he was incapacitated. When the Conflagration ended, the swing was refused for facing (31.986). The server's stop came only with the next self-pick (33.486). The f0 push did the same (16805 on, the stop at 24.835), but no swing fell inside its window. Every push now does `.unaura 16805` on One first.
- Melee Q2: the q+3 read takes about 2.5 s, so the separate q+4 read landed at q+5.48, after the unroot (`aura- 80935 31366` at q+5.15). The q+3 read now carries both the storm forbid (Q1) and the root expect (Q2), and the q+4 read is gone.

Module and bot defects (the clauses stay and are meant to be red; SHEET D24-D27):
- Y2 (D24): the sentry's 26638 is cast in its AI constructor (`bo:773`, `bo:752-755`), before the summon is in the map (`TemporarySummon.cpp:240` vs `:242`). It is also not triggered, under the sentry's own stun flag (`bo:763`, `Spell.cpp:6953-6954`). The fix: on the first `UpdateAI` tick, triggered.
- Y3 (D25): 4 Rain of Fire, not 8. First casts came 7 of 8 (Fire and Enrage) but later turns only about 3 of 13. Two causes are open: D11's random draw over every unfriendly unit in 200 yd, with the timer restarted on a miss (`bo:19-35`, `bo:812`), or the core's unreachable gate on the rooted sentry its own cast put in combat (`Creature.cpp:1078-1083`, `:1111`). The split fits the gate. A rerun with the trace fetched decides.
- Q3 (D26): the first Stomp comes in the update that starts phase 4, while the boss still has `UNIT_FLAG_STUNNED` (until `MakeNormal` 5 s later, `bo:154`, `bo:239`, `bo:421`). The non-triggered cast fails in `Spell::CheckCasterAuras` (`Spell.cpp:6953-6954`), but `DoCastSpellIfCan` returns `CAST_OK` anyway (`CreatureAI.cpp:166-169`). So the Earthquake goes and the 10 % mark moves on. In the run: Earthquake at q, no 27993 line until m2.
- P6 (D27, bot): TortoiseBots' `UseAction` casts a lock spell only for doors. The portal is a button with skill lock 93, so Two's `u go` toggled it (`go~` at 03:04:55.696) without the open its `GOOpen` hook needs (`SpellEffects.cpp:2044`). The fix goes in TortoiseBots, proven on Farley / Bly first.
- N2 (D23) as before.

## Round 5 (runs i1-20261123-031350, -031807, os-gate and os-gate-horde on i1, C++; w2-20261123-030249 and -040804 for the trace)

Card defect, fixed:
- Watcher G4 (both gate cards, exit 3 "mark g4 / g4a not reached"): the Watcher step's first click on the pedestal came back
  `NoAction` (trt.log 03:16:56.223, the cursor a Point), after two `Interact` clicks in Lone and Turn-in. The pedestal 142343 is a
  quest giver with template flags 4, `GO_FLAG_INTERACT_COND` (`20260508192404_world.sql:4188`): the client takes the click only
  while the server's per-player activate bit is set, and `GameObject::ActivateToQuest` (`GameObject.cpp:1347-1370`) sets it
  only for a quest the pedestal can start (2967, 2977, 40107, 40115, all behind 2954 or 40106) or an open one it ends. Once
  2946 / 2966 is rewarded and 40106 removed, nothing qualifies, and the reward refreshes the bit (`Player.cpp:15373`, `SetQuestStatus` `:15992`).
  Fix: the Watcher step starts with `.quest add 2954` (The Stone Watcher, from the watcher and ended at the pedestal too, so the
  pedestal is active as for a player who took it); Restore removes 2954. G4a with the watcher standing now also accepts `act=1`
  (a rows world's plain quest menu lists the open 2954; the C++ hello prepares no quest menu in that branch), still `opt=0`.
- New SHEET row D28 (module wrong, data): a player whose watcher is gone before he took 2954 cannot click the pedestal, so the
  option meant for him is out of reach. No clause reads that case.

Card defect, fixed (nx-adds, Naxxramas-Opening, see its REVIEW): the `.npc aiinfo` class match was GCC-only.

The trace (os-phases, D25): the card sends `.trace at` and `.trace state` but no `.trace mark`, and Uldum is map 1, which
ServerTrace v1 never traces (`ServerTrace.cpp:157-160`, dungeon maps only). A `.trace mark` would answer "map 1 is not
traced". So no rerun gets D25 from a trace; SHEET D25 now says what can decide it. The card is unchanged.

Reruns: os-gate and os-gate-horde on i1, one after another.

## Round 6 (os-phases, run w2-20261123-040804 on w2, C++: exit 1, 5 pass, 4 red, 3 cannot judge)

Card defects, fixed:
- X1 (red): the bunny 80969 is killed by `SetDeathState(JUST_DIED)` (`bo:231-232`): its health stays 1/1 and nothing reaches the
  client at d (no 80969 line after 04:09:59). Its corpse goes at the 25 s respawn time (`Creature.cpp:973-977`), seen by a player
  only (`:2471-2472`; a GM sees the dead, `:2455`), and One went `.gm on` at d+4. Now One stays a player to d+33 and X1 expects
  `gone 80969` in d+15..d+32.
- Portal, P6 cannot judge: the hop at 04:10:10.148 was pulled back at 10.283, before the pull until's first poll, so it ran its
  60 polls (16.7 s). In that time Two's Battle Shout 11551 hit One (04:10:27.775) and the boss took Two as its victim at the same
  ms: One was under a construct's Conflagration 16805 (a secondary target, `SpellAuras.cpp:6816`), both players were out of the
  rooted boss's reach, and One had no threat lead (`ThreatManager.cpp:327-345`). The next Summon Player tick (free-running 3 s,
  `bo:358-366`) pulled Two to the boss: `tp near=no d=43.8`, `u go=no`. Now One takes a threat lead at b+37 (`.damage 20000`,
  added as threat, `Commands.cpp:3042`, `Unit.cpp:944-957`), and a first poll already within 11 yd counts as the pull ('early').
- Frost F1 and Fire Y1, cannot judge: the no-yell forbids at f0 and y0 had no chat line in their windows. The y0 and f0 pushes now
  say a `.gps` right after the push.
- The Melee premise, cannot judge: Sonic Burst 23918 hit Two at q+10.05, and the stayed bot answered with `attack start` on the
  boss (04:12:24.208), which never landed. The premise read who swings; it now reads the boss's health: no `hp- 80935` from an
  edge push +1 s to the next push (y0..y, f0..f, m1..m2). The old one also passed falsely in Fire: Two hit the boss at
  04:11:25.071-.201 after `.die` took his construct, hidden by the judge's `without` bar on the same-ms `attack stop` line.
- Q2: a construct cast 16805 on One at q-0.95, after the push's `.unaura`; the swing stop could not reach the server, its polls
  ran about 4 s, and the "q+3" read landed at q+6.5, after the unroot (`aura- 80935 31366` at q+5.13). The q push now takes
  16805 off again after the push (the constructs are gone at q), caps the stop at 2 polls and has no tail.

Module and bot defects as before (N2 D23, Y2 D24, Y3 D25, Q3 D26, P6 D27); no new D row. Mode rows is red on a C++ world by design.

Tool notes (no card change): the judge's `without` bars every line with the same time and caster as a without line, so a hit and an
`attack stop` in one packet hide the hit; an until polls at `every` plus the Lua round trip (about 0.28 s at every=0.1).

Rerun: os-phases on w2.

## Round 7 (the lab’s Round 52: os-gate i1-20261123-043638, os-gate-horde i1-20261123-044021, os-phases w2-20261123-045517)

Card defects, fixed:
- Watcher G4 / G4a (both gate cards, exit 3, the mark not reached): Round 5's `.quest add 2954` answered "Player not found!"
  (04:39:25.504 and 04:43:09.862). `.quest add` names the server's selection (`Commands.cpp:4118-4120`, `Chat.cpp:2363-2374`: a
  selected creature is no player), and G3's pick had left the watcher selected. 2954 never opened, so the click still came back
  `NoAction`. The Watcher step now picks One first and reads "Quest 2954 added for" as its premise.
- Restore (os-gate): the three `.quest remove` lines answered "Player not found!" (04:39:36-37) for the same reason, the watcher's
  corpse selected. Onek on i1 keeps 2946 rewarded, so a rerun's G1 and G2 would be red. The Restore now picks One and expects
  "Quest removed." once per quest. The gate Setup removes the card's three quests first, which clears that leftover too.
- Fire, Frost and Melee "swing refused: facing" (04:57:55.869, 04:58:45.986, 04:59:27.987): each one came at the same ms as the
  step's first push. A `.damage` starts the attacker's melee when he has no victim (`Unit.cpp:926-930`), and One's swing was
  stopped after each push. The same tick's swing check (`Unit.cpp:450-528`) found One facing away. Facing the boss is no fix:
  the b+37 push, faced by trt, landed a 22 swing at the same ms (04:57:25.257), and at an edge push that hit crosses the edge.
  Every push now puts Pacify Self 19951 on One first. The swing check then ends in `ATTACK_RESULT_CANT_ATTACK`
  (`Unit.cpp:424-425`) with no hit and no packet. 19951 is in AURAS (Setup forbid, Restore `.unaura`).

Module and bot defects, confirmed in this run:
- N2 is D23, and Y2 is D24.
- Y3 is D25: 3 of 4 first casts and 4 of 8 casts. fix/os-module does not cover it.
- Q3 is D26: Earthquake 19798 came at q (04:59:27.857), and the first 27993 only at m2 (05:00:13.574). fix/os-module fff0289d0 casts
  the Stomp triggered.
- P6 is D27 (bot): `.bot command Two u go` at 04:57:30.010 toggled the portal (`go~ 3000270 state 1 -> 0` at 04:57:30.193). There
  was no `go-`, and the next wave counted 4.

Y2's rooted read is n/a by design: a sentry cannot be selected ("os sa sel=no"). Mode rows is red on a C++ world by design.
No new D row.

Reruns: os-gate then os-gate-horde on i1, and os-phases on w2. Once fix/os-module is on w2, N2, Y2 and Q3 should turn green.

## Round 8 (the lab’s Round 54: os-intro i3-20261123-065611 rows and i2-20261123-070406 C++, os-phases w2-20261123-065743 C++ and w1-20261123-065743 rows)

Card defect, fixed:
- K1 (os-intro, i2): the line counted 1x. All four constructs were seen with their attack or target line at 07:07:39.859, which is
  p34+2.993; the window opened at p34+3 (07:07:39.866), 7 ms later, and only one later `target 80938 -> player` (.933) fell in.
  The attack comes in the same packet batch as the sighting, so K1 now reads p34+2..p34+9, P4's start.

Rows defect (D29, rows wrong), not a card one:
- os-intro i3 (I2, I3, P1, Evade P8 and the rest of Intro/Phase 1/Evade) and os-phases w1 (Portal: `at gameobject_entry 3000270:
  not_found`, 6 steps not started) have one cause. Mode rows is green on both (`AIName: EventAI (15CreatureEventAI)`), so the rows ran.
  The boss arrived (26638, rooted 31366, faction 7) but never entered combat: no `attack start by 80935` (the C++ i2 run has it at
  the arrival ms), no AGGRO, so no intro; it went 32 s later (`gone 80935`, the summon's 30 s). Generic 5503810's only step is
  `ADD_THREAT`, which returns while its source is not in combat (`ScriptCommands.cpp:3217-3218`); the C++ calls
  `SetInCombatWith` first (`bo:1057-1064`). Fix in the package: an `ATTACK_START` step with SWAP before the threat.

Module and bot defects, confirmed again:
- Y3 is D25: 5 of 8. Two sentries made no first cast in y..y+8 (first at y+21.4 and y+23.5); no victim before a first cast, so these
  misses are the draw's (`bo:19-35`), not the unreachable gate. SHEET D25 has the reading.
- P6 is D27 (bot): `.bot command Twoe u go` toggled the portal (`go~ 3000270 state 1 -> 0` at 06:59:55.222), no `go-`.

Mode C++ / Mode rows: red by design on the other world. No other card change.

Reruns: os-intro on i2 (C++), and on i3 with os-phases on w1 once the rows fix is applied.
