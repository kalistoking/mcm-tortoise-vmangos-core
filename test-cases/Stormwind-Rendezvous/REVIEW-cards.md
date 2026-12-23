# Stormwind Rendezvous card review (tc/rv-cards at 2aba25eeb, on tc/cards-new-way), 2026-11-21

Scope: the two cards built by `test-cases/Stormwind-Rendezvous/rv_cards.py`: rv-signal (One: Setup, Pages, Signal, Escort,
Restore) and rv-masquerade (One and the bot Two: Setup, Signal, March, Keep, Turn-in, Rowe, Reset, Restore), with `rv_floor.tsv`.

It was checked against:
- SHEET.md (section 1 rows, 1.13-1.15, the party, plan 5 / 5.1, the open checks, the run notes, the defects 8.2, the R1 plan,
  DECISIONS), with the decisions in force over its defaults (rows equal the C++; items 1, 2, 3, 5, 6, 7, 9, 10, 11 judged FIXED;
  the i3 / w1 bridge names R1 `rv-rows` 5503001-5503099 and RV-C1 where the elite guards' AI meets a clause);
- the module at fork/1181dev (`mod-event-stormwind-rendezvous`: npc_squire_rowe, npc_reginald_windsor, the tick table 0-78, the
  timers, `PokeRowe`, `CompleteQuest`, `GreetPlayer`, `EndScene`) and the core it calls (gossip, summons, `MovePoint`,
  `UpdateEntry`, the quest handler's party accept), the bots' quest code, and the world rows of Rowe, Windsor, Mercutio, Bolvar,
  Katrana, Onyxia, the guards and the broadcast texts (chat types read from `broadcast_text`);
- the runner (`crates/trt/src/testrun`: click errors, `anchor_on`, the trailing wait, `when`, `premise`, the slot renamer);
- the core's format strings: `.quest status` "Quest ID: %u - [%s] - Rewarded: %s (%s)", `.npc info` string 539
  ("npcFlags: %u."), `.npc aiinfo` "AIName: ".

Every window of both cards was checked by hand (below, per step). After the fixes: `python -I rv_cards.py` and `--check` up to
date, `lint-cards` 2 clean / 0 errors, `play --dry` ok for both cards.

## Verdicts

| Card | Verdict |
|---|---|
| rv-signal | **GO** after fixes 1-12; a rows run stops at Escort's first click on Windsor (named in the header; nothing is left behind) |
| rv-masquerade | **GO** after fixes 1-17; the lab proves the bot's party accept, the walk with Windsor and the kill loop first; a rows run stops at March's first click on Windsor, before the bot is touched |

## The second seat (proved from the code)

Two can hold 6403 legally, so Z2 is judged, not recorded. 6403 is a party-accept quest: when the lead accepts it, the core's quest
handler sends `SMSG_QUEST_CONFIRM_ACCEPT` to every group member that passes `CanTakeQuest` (6402 rewarded is not a requirement of
6403's template; the bot is Alliance and level 50 or more). The tortoisebots `ConfirmQuestAction` answers the confirm with an
accept (a hired bot refuses; Two is not hired). So the card no longer does `.quest add 6403 Two`: Setup removes Two's 6403 and
6501 by name (`.quest remove <id> <name>`), proves NONE as a premise, the lead's accept gives Two the quest, `t2` records it, and
Z2 judges `t3` INCOMPLETE (item 9 FIXED) with `when` on Two's 6403 line, so the clause is n/a when Two never held the quest.

## Findings and fixes

1. **The duplicate `pick` / `pick_unit` and `Step`.** A second copy dropped `esc`, so a name holding One / Two was renamed inside
   the Lua literal. Fix: the second copies removed.
2. **Pages and Rowe were `expect_fail` on every world.** Under "rows equal the C++" and DECISIONS 3, a clause that is red
   because the world lacks the fixed text is a plain red on C++ worlds; an all-worlds `expect_fail` also hid the P1 / P2 / P4
   option clauses of the same steps. Fix: `expect_fail` only on i3 / w1; the page-text clauses say "red on every world until the
   rows ship it".
3. **A click on Windsor before 8090 aborts the run.** Windsor is a quest giver only from `GreetPlayer` (8090); a click before it
   finds no service and the runner stops. Fix: every first click on Windsor waits on the heard greeting (`gr`).
4. **A5 (item 7) was matched without the name.** The slot renamer rewrites whole-word One in `expect`, so 8090 is matched whole:
   "I knew you would come, One. It is good to see you again, friend.", anchored on the yawn 8091 (yawn+5.5..+9.5, item 7 FIXED:
   the greeting 7 s after the yawn; today about 4.5 s, red on C++ until the fix).
5. **The windows were counted from a GetTime() after a wire wait.** Fix: `heard` polls the client's own record of monster lines,
   `clock` takes the stamp the client wrote at the line; the keep, the fight and the end hang on the log's own line
   (`anchor_on` 8091, 8210, 8246, 8249) after a mark set in the step.
6. **The keep lines' windows.** Recomputed from the module's timers (0.1 s per tick) from 8210 (table in `KEEP_LINES`): each
   offset -1.5..+2.5 s; the 20358 cast on the wire (`spell` or `start`); K10's 20465 added (8239+0..6); K12 8248 and Onyxia's
   `gone 12756` from 8246; K13 8266 at 8246+19..25.
7. **The `.quest status` and `.npc info` texts were guessed.** `[REWARDED]` does not exist: a rewarded quest reads `[COMPLETE] -
   Rewarded: Yes` (Q4 now so). `.npc info` prints "npcFlags: %u." on its own line: the clauses match `npcFlags: 0.` / `3.` with
   the dot (so 3 never matches 30-39).
8. **Item 1 (Z1) and K3 were not judged.** Fix: `.npc info` of Bolvar after 8210 (K3, 0) and of Katrana (K3, 0); after 8249
   Bolvar's flags 3 (item 1 FIXED; today 2, red on C++); Setup proves Bolvar's and Katrana's flags 3 as premises, so a rerun after
   a failed one is "cannot judge", not a false red.
9. **Item 11 (T3) was not judged.** Fix: after the abort Marcus is read at his spawn at x+5 (FIXED; today he stays at EM0).
   The Restore kills and respawns him either way.
10. **The windows from far stands.** Says carry 25 yd, the sight about 90-100 yd; the gate is about 121 yd from the summon point
    and 110 yd from the guards. Fix: new stand MID (-9120, 392) between the flare and the summon for F3 / F4 / A2 / A3 (row in
    `rv_floor.tsv`), MARCUS_HOP for J3 / J5 / J12 and the guards' despawn, back at the gate at g+17 for 14389 and the yawn; One
    holds at wp0 until 8107 before the hop (J1 is a say).
11. **F1, A1-A3, the kneels.** F1's `.gps` of Rowe at g+10.5 (he reaches point 2 at about g+8.9 and kneels 5 s: g+7 is too early;
    the builder was right). A2 (Mercutio created) and A3 (his `gone` at yawn+38..64) added. F2 / A4 / J8's kneels stay dropped:
    animations, no chat or wire line.
12. **The J3 guards.** `seen 68` with `per_unit`, min 6, at a+8..16 and their `gone` at a+246..258 (240 s), from the stand by EM0.
13. **The kill loop picked a corpse.** Fix: `trtkill` in two phases (a living guard picked on one poll, `.die` on the next), the
    ninth death line counted by "Onyxia's Elite Guard dies." with its client stamp (`trtDieT`), the count recorded (`dc`).
14. **L1 was recorded only.** Fix: One follows Windsor from a+250 (`FollowUnit`) and L1 judges one salute line (any of the eight
    texts, "Make way!" added) from a+148 to 8207.
15. **The bot setup came before the first click on Windsor.** A rows run aborted there with Two left `+stay +passive`. Fix: a
    probe click first (a rows run stops before the bot is touched), the bot's strategies after it, and Setup takes both strategies
    off (a run stopped before its Restore leaves them saved).
16. **Anduin and the end positions.** K4's Anduin at EM14 recorded; Z3 judges Bolvar and Anduin at their spawns at z+30 (67 yd at
    a walk) and Windsor's health 0 after 8251.
17. **The not-with list.** sc-the-attack cards never touch Bolvar's or Katrana's flags: dropped. rv-masquerade is not with
    rv-signal and sc-katrana; rv-signal is not with rv-masquerade.

## Deviations of the builder

| Deviation | Verdict and reason |
|---|---|
| Steps merged (Pages, Escort, March, Keep) | **Accepted**: no M row lost its window; every window ends inside its step (the trailing wait holds the step open). |
| The bot Two as the second seat, Z2 recorded | **Fixed**: Two takes 6403 by the party accept (above); Z2 judged (item 9 FIXED). |
| A1 and the keep anchored on heard lines; the keep 8 s later than the SHEET | **Accepted**: tick 43 leaves the timer at that leg's 8 s, so 8210 comes at about w+78, not w+70; the anchors are the log's own lines now (fix 5). |
| F1 at g+11 | **Accepted** (fix 11). |
| Dropped: the EM7 guard's kneel, Anduin's place, the kneel emote | Kneels **kept dropped** (no line); Anduin's place **restored** as a record at EM14 and judged at home (fix 16). |
| $n in 8090 not matched | **Fixed** (fix 4). |
| Z4: Rowe's option back after 6403 removed | **Accepted**: Rowe shows the option when 6402 is COMPLETE (rewarded reads COMPLETE), 6403 not COMPLETE and `m_bWindsorUp` false; `PokeRowe` at Windsor's death resets it, so the corpse does not hold him. |
| Guessed formats | **Fixed** (fix 7). |
| Windsor's corpse and the reputation left | **Accepted, named**: the corpse unsummons 7 min after death and does not block Rowe (`PokeRowe`); the reputation is a reward a rerun does not need. Both in WHAT THE CARD LEAVES. |
| Pages / Rowe `expect_fail` on every world | **Fixed** (fix 2). |

## Coverage of the M rows

- rv-signal: W2 (Setup), P1, P2 (Pages), P3, F1, F3, F4, F5, A1, A2, A3, A5 (Signal), Q1, Q2, J1-J6, T3, P2 again, F4, A5, T1
  (Escort).
- rv-masquerade: W2 (Setup), P2, F1, F4, A1, A5 (Signal), Q1, Q2, J1-J13, L1 (March), Q5, K1-K13, B1 (the nine deaths), B3, B4,
  Z1-Z3 (Keep), Q4 (Turn-in), P4 (Rowe), Z4 (Reset).
- Not judged, with the reason: F2, A4 and J8's kneels (animations); K9's enrage and B2 (abilities, out of scope 1.14); B1's
  health recorded (the fight ends by `.die`, DECISIONS 1).

Windows checked by hand, per step: every `after` / `before` mark is set inside its own step; every `lua` read closes with a mark
after a 1 s margin; the chat forbid T3 (x..x+34) holds the `.gps` probe's reply; no `wait_for` waits on a line one mode never
sends (the heard holds are `until` loops that run out, and a clock never stamped holds nothing); every timer window is the C++
time plus 1-2 s for the rows tick.

## Global state and reruns

No world-wide command; no event clock, shared boss, restart or overlay: both cards run on all five worlds. Rowe and Windsor are
unique: each card is not with the other; rv-masquerade also turns Bolvar's and Katrana's flags off for minutes: not with
sc-katrana. A rerun finds: no Windsor (the second one despawns by T1; the corpse unsummons itself, Rowe freed at the death),
Rowe free, Bolvar and Katrana with flags 3 (Setup premises; Reset kills and respawns Bolvar against today's item 1), the march
guards gone (240 s), the quests off both logs (Restore; Setup again), Two following and active (Setup). The Restore ends the
march, removes the quests and the bot, and names the corpse and the reputation.

## Rows `expect_fail` (i3 / w1, R1 rv-rows 5503001-5503099 not written)

- rv-signal: Pages, Signal, Escort.
- rv-masquerade: Signal, March, Keep (also RV-C1), Turn-in, Rowe, Reset.
- Setup and Restore carry none. A rows run stops at the first click on Windsor (no Windsor before R1; no conditional click):
  rv-signal in Escort, rv-masquerade in March before the bot is touched. Its Restore is skipped; only the quest states remain,
  which the harness's `[setup]` takes back. This is the one early stop, named in both headers.

## What a lab run must prove first

1. The bot confirms the party accept of 6403 (`t2` reads INCOMPLETE) and its level is 50 or more.
2. `FollowUnit('target')` on Windsor keeps One within 25 yd of the salutes (L1).
3. Whether leaving a unit's sight writes a `gone` on the wire (the J3 / A3 / T1 windows assume only despawns land inside them).
4. `TargetNearestEnemy` reaches the nine elite guards from the keep stand under `.gm on` (the kill loop, `dc`).
5. `TargetByName` on Windsor's corpse (Z3's health 0).
6. A failed keep scene leaves Bolvar with flags 0: the Turn-in click then finds no service and the run stops there.
