# Western Plaguelands card review (tc/wp-cards from c9afd212d), 2026-11-14

Scope: the six cards built by `test-cases/Western-Plaguelands/wp_cards.py`:
- wp-cauldrons-alliance: Setup, Without, Felstone, Again, Key, Haunt, Clean;
- wp-cauldrons-horde: Setup, Without, Dalson, Again, Key, Gahrron, Clean;
- wp-watchtowers: Setup, Untorched, Tower 1-4, Clean;
- wp-focuser-arbington: Setup, Without, Reward, Options, Focuser, Clean;
- wp-focuser-dithers: Setup, Without, Reward, Options, Focuser, Again, Vendor, Clean;
- wp-lorik-fight: Setup, Aura, Alone, Slam, Shield, Clean.

The cards were checked against:
- SHEET.md, all of it: the rows W, CA, AT, GO, LO and D, the card plan and spec 5 / 5.1, the expect_fail table, the decisions, the open checks and the lab points;
- the module (`fork/1181dev:modules/mod-zone-western-plaguelands/src/western_plaguelands.cpp`): the cauldron's `MoveInLineOfSight` and summon (`TEMPSUMMON_TIMED_OR_DEAD_DESPAWN`, 600 s), the tower credit, the gossip and Lorik's AI;
- the core: `.quest status` (`Commands.cpp:4276`, the chain lines carry no "Rewarded:"), `QuestStatusToString`, `.npc summon` (`Commands.cpp:10574`, a temporary summon at the GM), `SummonCreature`'s default `TEMPSUMMON_DEAD_DESPAWN`;
- the fork's SQL via `git grep` and the base dumps: every spawn within 30-50 yd of the hops, the walk legs, the torch spots, the focuser NPCs, the Paladins' platform and Lorik's 39-point `creature_movement` loop, with their templates and `faction_template` rows; the Cauldron Lords' loot (the keys, quest drops at 100 %); Lorik's template in `w0510:3588` (8300 hp; the base dump's 7545 is overridden);
- the runner's `testrun/`: `timeline.rs` (a click's verdicts, every one an error that stops the run), `card.rs` (the click shapes; `quests_absent`), `judge.rs` (`declare_expected`: an aborted run is exit 3, never the "expected fails only" exit 5);
- the Loch Modan, Undercity, Thunder Bluff and Teldrassil reviews and `test-cases/README.md`.

There was no DB access, no lab run and no sub-agent. The fixes are in the generator only, and the cards were regenerated from it.

Tool checks, after the fixes:
- `wp_cards.py` then `wp_cards.py --check`: up to date, 6 cards. The generator, the cards and this file are LF (0 CR).
- `lint-cards test-cases/Western-Plaguelands`: 6 cards, 6 clean, 0 errors (teleport-floor: 17 points checked, 9 of them creature hops).
- `play --dry` (dist `trt-0.2.1-1d893d3ab-ba2e0c9c32`): all six resolve ("self-contained", precondition `lab=false`).

| card | as built | after the fixes |
|---|---|---|
| wp-cauldrons-alliance | **NO-GO** (F1: on a rows world the Key step's click finds no corpse and stops the run, so Haunt and Clean never run and the run ends aborted, not "expected fails only") | **GO** for the first runs. C++: every judged step green. Rows: Felstone, Key and Haunt declared; Without and Again green. |
| wp-cauldrons-horde | **NO-GO** (F1, the same) | **GO** for the first runs, as the Alliance card. |
| wp-watchtowers | **GO** | **GO**. C++: green. Rows: Tower 1-4 declared; Untorched green. |
| wp-focuser-arbington | **GO** | **GO**. C++: green. Rows: Options and Focuser declared. |
| wp-focuser-dithers | **GO** | **GO**. C++: green. Rows: Options, Focuser and Again declared. |
| wp-lorik-fight | **NO-GO** (F2: the hop to Lorik lands in the middle of Hearthglen and he has walked off before GM goes; F3-F5) | **GO** for the first runs, with the timing checks of section 4. Rows: Aura, Alone, Slam and Shield declared. |

---

## 1. Findings and fixes

### F1 (blocker, both cauldron cards, rows mode). The Key step's click stops a rows run
The header said the following steps still run after the click on a corpse that never existed. They do not. `timeline.rs:4693-4745` turns every click verdict except "acted" into an error: "not found: ... not streamed within 5 s", "nothing to do", "out of range". An action error stops the run. On i3 / w1 today no Lord ever comes (D1), so:
- Haunt / Gahrron (CA2 / CA4, declared) and Clean never run;
- the run ends aborted (exit 3), so it can never close as "expected fails only" (exit 5), and the second Target quest stays in the log.

Fix (both cards, in `cauldron_card`):
- The judged read `ls` (trtlstate) stays where it was, so on rows it still says `wp lord=none` and CA14's "wp lord=dead" keeps the step red. That is D1, and Key stays in `expect_fail`.
- After that read, when the client found no Lord, a named FALLBACK `.npc summon <lord>` (a temporary summon at the player, never `.npc add`) puts one there, and the same fight tick kills it. A C++ Lord that was killed ends the second loop at once, so nothing changes there.
- The click, the loot and the quest read then run on both worlds. The keys are quest drops at 100 %, so the loot is the core's on both.
- The Key step timeout goes from 240 to 330 s, and the card estimate from 300 to 360 s (timeout 620).
- The header now says why the summon is there.

### F2 (blocker, wp-lorik-fight, both modes). The fight spot is wrong, and LO1 cannot hold
Lorik walks a 39-point loop with no waits: 354 yd, 142 s at 2.5 yd/s. The card hopped to the Paladin 48595, waited until Lorik was more than 18 yd off, cleared 13 yd, then hopped onto Lorik's live spot. Measured against the spawns, 3D:
- Only the stretch from point 33 through 39 and on to point 2 is quiet: no other hostile within 26 yd. Points 3-32 run 9-16 yd past other Scarlets, such as the Sentinels 45396 and 48624 at 9 yd near points 17-18, the Paladins 52000 and 48598 at 14 yd near point 29, and the Workers 48531, 47170 and 48189 at 14-19 yd. With level-55 Scarlets (det 20) a level 60 is pulled from 15 yd, and from 20 yd by a level 60.
- "More than 18 yd" holds for about 85 % of his loop, so the hop usually landed Pali on that loud stretch.
- About 20 s of reads then passed before `.gm off`, about 50 yd of his walk. Lorik has a 21 yd pull, so he was gone, and LO1's g..g+6 would read red on both worlds. Pali, walking after him with the melee hold, drags in the Scarlets on the way.
- A third Paladin, 51479, stands 21.1 yd from 48595 with a 5 yd wander, out of the 13 yd clear.

Fix (`card_lorik`, rebuilt). The card never hops to Lorik:
- **The spot.** Pali hops to 48595 on the Paladins' platform, and a `here` premise checks she is on its level. His loop crosses the platform 5.7 yd off, at its z.
- **The clear.** She waits until his live `.gps` says he is more than 42 yd off (the new Lua `trtdist` / `trtfar`). The clear is `.aoedamage 8000 27`, which takes 48595, 48448 and 51479. The margin covers a read up to 2 s old plus the say: 42 - 7.5 > 27.
- **The premises.** The AI read (W2) and the full-health read come while he is far.
- **The approach.** The new `trtnear` waits until he comes back under 36 yd, up to 170 s. After the far read, the first time under 36 yd is always his walk up to the platform.
- **The pull.** Aura runs under GM as he comes up. Alone's g falls about 13 s after the near read, when he is 6-7 yd off. He stays within his 21 yd pull for another 14 s.
- **LO1.** The window is now g..g+8, and the `wait_for` waits 20 s.
- **Setup.** The timeout is 360 s, and the setup_reason and trash_why are rewritten.

### F3 (major, wp-lorik-fight Alone, rows mode). The hold ended before the latest second Blast
The window of the second Blast is c1+10..c1+13.5. On rows the first Blast can come at a+8.35 (7 s plus a 1.35 s tick), so the window can end at a+21.85, but the hold ended at a+20. The hold now runs to a+22.5.

### F4 (major, wp-lorik-fight Shield). The full-health premise and the fixed `.damage 7300` are fragile
- Lorik meleed Pali through Alone and Slam (about 30 s), and her paladin aura can cost him a few points. "lhp=full" would then read cannot-judge.
- A fixed 7300 from a lower start could also leave him nearer 0.

Fix:
- The premise is now his health ≥ 65 %, read in percent. That is above Holy Light's 60 %, so both casts still come from the damage.
- The damage is sized in Lua from his health: in percent for a mob (scaled by the template's 8300), or real values when the client gives them. `.damage <health - 900>` leaves him at about 11 %.
- The amount is recorded as `wp damage N`.

### F5 (minor, wp-lorik-fight Slam). Nothing proved Pali's cast started
LO4 needs a casting victim. The step now resets the client's SPELLCAST_START counter before the cast and reads `wp cast=started` after it, as a premise. If the cast never started, LO4 reads cannot-judge instead of red.

### F6 (minor, wp-lorik-fight Clean). The hop was not needed
`.gm on` makes Lorik leave combat by himself (the Thunder Bluff precedent), and a hop would only move Pali. Clean now turns GM on, waits 10 s and reads combat=no.

---

## 2. The builder's points

| point | verdict |
|---|---|
| The Lorik clear `.aoedamage 8000 13`, the Paladins 11.2 yd apart, Lorik > 18 yd, same level by two `.gps` reads | **Fixed** (F2). The 11.2 yd is right (`cre`) and the SHEET's 0.2 yd is wrong. But a third Paladin stands 21.1 yd off, and the fight cannot be at his live spot. Now: 27 yd at > 42 yd, then the fight on the platform. Same level is a `here` against 48595's spawn z 151.38. His loop is at the platform's z where it crosses (dz -0.2). |
| Step names "Tower 1"-"Tower 4" | **Accepted**: lint's slot renamer rejects One/Two/Three in header fields. `expect_fail` names them the same way. |
| CA10 only recorded (`wp reach d=`); its window ends at the 30 yd arrival mark | **Accepted**. The arrival mark falls 1.5 s after the walk to 30 yd ends, inside the step. The summon at 40-50 yd falls in fw..f30. The `.gps` reply after f30 is outside the window, as it should be. |
| AT7 not judged | **Accepted**. The tower unit is not selectable, so there is no facing to play. The step 3 yd on is played, and the 5 s poll comes after it. |
| The bag scan `trtcount` and the wire word `seen` | **Accepted**: benilla has no GetItemCount, and `seen <entry>` is the zone cards' creation word (lab point 9). |
| No-torch-within-25-yd premise only recorded | **Accepted**: `.gobject near` output is not a stable read, and the spot is the card's own (lab point 3). |
| Shield window d..d+7.5 instead of d+1..d+6 | **Accepted**: d+1 is not a mark, and a window that starts at d loses nothing (nothing casts Holy Light before the damage; F4's premise keeps him above 60 % before d). The rows tick adds the 1.5 s. |
| Key click on a corpse that does not exist on rows | **Fixed** (F1): the later steps did not run. |
| CA8: a second `seen` when the Lord re-enters sight | **Accepted as recorded**. The walk out goes to 70 yd, inside the client's view range, so a second create block is unlikely. A red Again on C++ with a `seen` and no second trigger death is that risk, not CA8. |
| Floor hints 61.4 and 67.8 | **Accepted**: the vmap floors are 61.40 (Gahrron's start spot) and 67.76 (Tower 2's torch spot), and `wp_floor.tsv` carries them. |

---

## 3. Checked and sound

- **SHEET coverage.**
  - Every M row is judged by a step in its window: W2; CA1-CA4, CA6, CA8, CA10 (recorded), CA14; AT1-AT5, AT9; GO1-GO9; LO1-LO6.
  - The E rows are left out per DECISIONS.
  - `expect_fail` names only i3 / w1, matching the SHEET's table. No C++ world carries one, and module defects are prose only.
  - No card carries a `rows:` depend yet (correct until R1 lands).
- **Every window by hand.**
  - Each window's start and end marks are in its step.
  - `status_read`, `lread`, `poll`, `click_read` and `aiinfo_read` all close their mark after the reply or read. A `.gps` reply printed after a closing mark falls outside it (the CA10 read after f30; the here() reads).
  - The three chat-less forbids (CA6 Without, CA8 Again, and the "on player [" premise) carry a `gps_probe` reply inside wa..wz / ga..gz.
  - Every `wait_for` waits on a line both modes produce: the `.gps` "X: ", the `.npc aiinfo` "AIName: ", and Lorik's `attack start`, which AggressorAI gives on rows too.
- **Fight steps.**
  - Key, Alone and Slam set `{ melee = true }` before their long waits, and `.god on` stays on for the whole card.
  - Every wire window after `.gm off` starts at least 2 s later (GM_OFF plus w(2)).
- **Lua state.**
  - The counters are reset where a step reuses them: trtNL, trtCast and the trtGX parse.
  - The stamps (trtA, trtH, trtS) are set inside their own steps.
- **Reads.**
  - Quest states are read by `.quest status` (the main line; the chain lines carry no "Rewarded:", so `Rewarded: No/Yes` cannot match a chain line).
  - GetGossipActiveQuests is read as two values per quest (trtnact, trtturnin).
  - The client texts are only tolerant words, and unverified.
- **Aggro (3D, the fork's spawns).**
  - Cauldrons: the four triggers' r45 and the start spots' r30 clears take every hostile near the legs. The nearest units left stand 22-29 yd off a leg (Haunt 45331 at 22 with a 5 yd wander, Dalson 47122 at 22.6 with 10, 48443 at 24.2, Felstone 48134 at 28, Gahrron 47456 at 29.4). The level 50-56 undead pull a level 60 from only 8-14 yd.
  - No later update spawns a creature in the zone's box: 19022 update tuples were scanned.
  - Towers: every hostile within 30 yd of each torch spot falls to the r30 clear. Tower 1's walk 12 yd past runs on open ground (the floor goes smoothly from 64.3 to 61.3).
  - Focusers: no hostile within 35 yd of Arbington (Alliance, for One) or Dithers (Horde, for Orko). The W2 hops to Tower One / the Felstone trigger are under GM.
  - The Lords are level 53-58 and non-elite (2550-3875 hp), and they pull from 11-16 yd. One / Orko stop at 25 yd.
- **Lead faction.**
  - One (Alliance): cauldrons-alliance (MacDonnell's quests), watchtowers (Valorfist's 5097), focuser-arbington (Chillwind Camp).
  - Orko (Horde): cauldrons-horde (Vandis's quests) and focuser-dithers (the Bulwark).
  - Pali (Alliance): lorik, who is faction 67 and hostile to both, and she has the Holy Light LO4 needs.
  - Each card has a lead faction line.
- **Setup is the shortest legal way to the subject.**
  - Hops are by `.go creature` or a literal floor point, each with its reason.
  - `quests_absent` clears leftovers before the run.
  - The walk-ins, clicks, selects, turn-ins, item use and fights are a player's.

---

## 4. Left open for the first runs

1. **Lorik's timing.** Read `wp lfar=ok d=`, `wp lnear=ok d=` and the gap from the near read to `attack start`. The plan is a pull about 13 s after the near read, at 6-7 yd. If the pull comes late, lower `LOR_NEAR` (it reads 33-36 yd today); if he is already past, raise it. The ramp's line of sight from the platform is unproved.
2. **The client's mob health** (`UnitHealthMax` is 100 or real). The `wp damage N` record shows which one; either way the formula leaves him at about 900.
3. **`.npc summon` on a rows world**: the lab account's level (SEC_DEVELOPER; the Blackrock Depths cards use it) and the corpse click / auto-loot (lab point 7).
4. **CA8's second `seen`** (section 2), and whether a C++ Lord walks to One during Again (he pulls from 11-16 yd; One stops at 25).
5. **benilla's texts**: the gossip texts, the objective strings, the combat-log speaker "High Protector Lorik", and the MerchantFrame API (GO9).
6. **LO2's wire form**: whether the module's re-apply shows as `spell 8990 by 1846`.
7. **Lab point 3** (the no-torch premise, recorded) and **CA10's distance** (recorded).

---

## 5. Running split

- **Cauldron cards.** wp-cauldrons-alliance and wp-cauldrons-horde use different triggers, so they run in parallel on one world. A rerun of either on the same world waits 10 min (the trigger's respawn delay, CA9).
- **wp-focuser-dithers** reads W2 at the Felstone trigger. On a world where wp-cauldrons-alliance has just spent that trigger, run it first or 10 min later.
- **The rest.** wp-watchtowers, wp-focuser-arbington and wp-lorik-fight share nothing and run in parallel.
- **Durations.** About 6 min for each cauldron card, 4 min for watchtowers, 2 min for each focuser, and 2.5-4.5 min for Lorik (his loop decides).

---

## Round 2: the causes of round 1's reds, and the fixes (2026-11-14)

Round 1 ran each card once on a rows world and once on a C++ world:

| card | rows run | C++ run |
|---|---|---|
| wp-cauldrons-alliance | i3-20261114-111622 | i1-20261114-111623 |
| wp-cauldrons-horde | w1-20261114-111607 | i2-20261114-111623 |
| wp-watchtowers | i3-20261114-112549 | i1-20261114-112617 |
| wp-lorik-fight | i3-20261114-113133 | i1-20261114-113230 |
| wp-focuser-arbington | w1-20261114-112235 | i2-20261114-112558 |
| wp-focuser-dithers | w1-20261114-112501 | i2-20261114-113038 |

The reds have the same pattern on both modes. Four of them are card defects. The focusers' red is a world-state defect, suspected but not yet proven. No rows defect and no module defect was found. The runner log is in UTC; the wire and Lua logs are in local time (UTC+1).

### R2.1 Key, CA14 (both cauldron cards, all four runs): card defect

- **What happened.** The fight started at range and kept stopping itself.
  - The first swing was refused: wire 11:21:47.061 `swing refused: range` (i1). The melee hold only began walking in from 26 yd at 10:21:47.5 UTC.
  - The fight tick called `AttackTarget()` every 2 s. In 1.12 that call toggles auto-attack, so every second call stopped the swing: there are 35 `attack stop by player` lines (start 11:21:51.07, stop :53.07, start :55.06, and so on).
  - The Lord (3940 health, about 57 a hit) died only at 11:24:04.842 `hp- 11075 0/3940`. The 90 s loop had already ended at 11:23:17 with `wp lord=alive`.
  - The other runs show the same refusal: i3 11:21:22, w1 11:18:57, i2 11:21:51.
- **Fix.** This is the pattern the Blasted Lands cards use:
  - the watch tracks the client's swing through PLAYER_ENTER_COMBAT / PLAYER_LEAVE_COMBAT;
  - the fight tick starts a swing only when none is running;
  - the step picks the Lord, faces him, and holds melee with `until CheckInteractDistance(2), face` (up to 20 s) before the first swing;
  - the fight loop now runs up to 200 s, the step timeout is 560 s and the card's estimate is 480 s.

### R2.2 Haunt, CA2 (wp-cauldrons-alliance): card defect

- **What happened.** The walk-in was blocked by an object on its line.
  - Runner log 10:25:03.94 UTC: "walk 19.9 yd -> walked 19.5 yd, blocked at X 1494.1 Y -1821.1".
  - Lua 11:25:08 `wp reach d=50.4`: the player never got inside the trigger's 40-50 yd notify.
  - The vmap shows an object 46-50 yd from the trigger on the 67.5° line.
  - Gahrron's line on the horde card is blocked the same way (blocked at X 1660.4 Y -2235.7, `wp reach d=51.3`). CA4 was still green there, but the same fault was waiting.
- **Fix.** Both start spots move onto lines found clear by a vmap scan (height "none" and ±1.5 yd to each side, sampled 22-72 yd out):
  - the Haunt's start is now `1484.6 -1798.3` (floor 61.51);
  - Gahrron's start is now `1690.9 -2213.5` (floor 60.03);
  - the legs are recomputed and SHEET 5 is updated.
  - Felstone and Dalson walked through and stay as they were.

### R2.3 Towers 2-4 (wp-watchtowers): card defect

- **What happened.** The torch was still on cooldown at every tower after the first.
  - Item 12815's spell 17016 has `spellcooldown_1` 120000 (120 s), but the towers were played 35-40 s apart.
  - Tower One's cast landed at 11:29:30.404 (i1).
  - The later towers each logged `wp cast fallback`, then a failure: wire 11:30:07.947 `cast failed 17016 reason 0x3c` (SPELL_FAILED_NOT_READY), and again at 11:30:45 and 11:31:25. The same three failures appear on i3.
  - With no cast there was no credit, and the poll never logged a `wp objs=N` with the expected N.
- **Fix.** The use is stamped (by hand or by the FALLBACK). Before each later tower's hop, the card waits under `.gm on` until 125 s after the last use. The tower step timeouts are now 320 s and the estimate is 500 s.
- A rerun on the same seat must start at least 2 min after the last run's Tower Four.

### R2.4 Alone, LO1 (wp-lorik-fight): card defect (the window's timing)

- **What happened.** Lorik pulled 1.1-1.3 s after `.gm off`, which was before mark g (4 s after it). The `wait_for` after g never saw the line, so the run aborted.
  - C++: `.gm off` at 10:36:23.896 UTC, wire 11:36:25.191 `attack start by 1846 on player [`.
  - Rows: `.gm off` at 10:35:13.428 UTC, wire 11:35:14.523.
  - The Arcane Blasts also came on C++ (11:36:32.146 and 11:36:43.401), so LO3 was there to judge.
- **Fix.** Mark g now sits just before `.gm off`. The 2 s rule after `.gm off` exists because a GM is sent what a player is not; an attack on a GM cannot be faked that way, so the exception is safe. The header and LO1's quote say so.
- Slam, Shield and Clean were never reached, so they stay unverified.

### R2.5 Reward, Options, Focuser, Again (both focuser cards): data or world-state defect, suspected

- **What happened.** The quest giver offered the turn-in, the card took the reward, and the server did not grant it.
  - Valorfist's gossip listed the quest (`act=1`, 11:29:22.937).
  - The turn-in loop reached the reward panel and called `GetQuestReward(1)` within 1-2 ticks.
  - `.quest status 5237` then still said `[COMPLETE] - Rewarded: No`, and at 11:29:31.218 `wp dlg=quest` shows the reward window still open.
  - This fits the server refusing the reward and sending the offer again (`QuestHandler.cpp:403-452`; `Player::CanRewardQuest` → `CanStoreNewItem` / `CountFreeInventorySlots`, `Player.cpp:14786-14890`). The likeliest reason is fewer than two free bag slots for the sword and the medal 15799.
  - Round 1 cannot prove it, because the client's UI_ERROR_MESSAGE was not recorded.
  - The later reds all follow from it. Options read `opts=1` (the not-rewarded menu), and Focuser and Again logged `wp select none` (the cauldron window never opened).
- **Fix.** The cards now make the cause visible, and a world-state failure now gives "cannot judge" instead of red:
  - a premise `wp free=ok N`: at least two free bag slots before the turn-in;
  - the turn-in is logged tick by tick (`wp turnin=...`) and takes the reward once;
  - a recorded read `wp after=<window> ue=<last error text>`;
  - Options starts with a `Rewarded: Yes` premise;
  - Focuser and Again have a `wp select 1` premise, so a window that never opened gives "cannot judge" instead of red;
  - Clean also removes the reward swords 15800 / 15801, which piled up in the bags run after run.
- If round 2 shows `wp free=low`, the seat's bags need emptying in the lab (a world-state fix, not a card fix). If it shows `free=ok` with `wp after=quest` and `ue=nil`, the next suspect is the client's reward send.

### R2.6 Round 2's runs

- **What to run.** All six cards, on both modes: rows on i3 / w1, C++ on i1 / i2.
- **Spacing.**
  - A cauldron card on the same world waits 10 min after its last run (CA9).
  - wp-focuser-dithers reads W2 at the Felstone trigger, so it runs before wp-cauldrons-alliance on that world, or 10 min after it.
  - wp-watchtowers must not start within 2 min of a torch use on the same seat.
- **Durations.** About 8 min for each cauldron card, 8.5 min for watchtowers and 2.5-3.5 min for each focuser.
- **Unverified until the lab.**
  - The new walk lines on the live ground: the scan is the vmap only and does not see creatures.
  - The guarded swing against the Lord, and whether 200 s is enough at the seat's damage.
  - The 125 s torch wait (the cooldown could be longer on the live item).
  - Lorik's Slam, Shield and Clean.
  - The focusers' real refusal reason, and all their later steps.
  - Round 1's open points in section 4.

## Round 3: the causes of round 2's open verdicts, and the fixes (2026-11-14)

Round 2 was green for both cauldron cards and the watchtowers on both modes, and for wp-lorik-fight on C++ (`i1-20261114-125156`). Those card.toml files are unchanged, except wp-lorik-fight (see R3.1). Two verdicts were open, and both are card defects. One runner gap is filed below.

### R3.1 Shield, wp-lorik-fight on rows (`i3-20261114-122142`): card defect plus a runner gap

- **What happened.** Lorik's Arcane Blast (10833) knocked Pali back out of reach. Her running swing was then refused for range about 2.0 s after the hit. The Shield step had no melee hold, so nothing walked her in again, and the refusal fell outside every exemption window of the swing rule.
- **Fix.** After the pick, the Shield step now holds melee (`{ melee = true }`), so Pali walks back in after each knockback, as a player does. The C++ run was green only because the knockback that time left her inside reach.
- **The runner's range rule is right.** A swing started out of reach is a real fault. The gap is that the knockback is not known to the judge: the runner's `testrun/judge.rs:182`, the MECHANICS table, has no entry for 10833 Arcane Blast (effect 98, knockback). Proposed line: `(10833, "Arcane Blast", Moves::Victim, Grace::FromHit)`. The card fix does not depend on it.

### R3.2 Reward, both focuser cards on both modes (`w1-20261114-122318`, `i2-20261114-122548`, `i3-20261114-122640`, `i1-20261114-125725`): card defect

- **What happened.** 5237 and 5238 are autocomplete quests (Method 0) with a PrevQuestId: 5226 for Arbington's, 5236 for Dithers'. For these quests, CanRewardQuest calls `CanTakeQuest(q, false, true)`. That check includes SatisfyQuestPreviousQuest, and the card's world never rewarded the previous quest. The server therefore refused the reward silently and sent the OfferReward frame again. That is what the card saw: `wp after=quest`, no error text and free bags (`QuestHandler.cpp:439-450`, `Player.cpp:14793-14796`). The click form and the reward index were not the cause.
- **Fix.**
  - Each card's `[setup]` gains `quests_rewarded = [5226]` or `[5236]`.
  - Reward reads the previous quest's status, with premises COMPLETE and rewarded, so a world that lacks it is reported as cannot-judge and not as red.
  - Clean also removes the previous quest (`.quest remove`) and reads it back as NONE.

### Rerun

- wp-focuser-arbington and wp-focuser-dithers on both modes.
- wp-lorik-fight on rows. Also on C++, because its card changed (the melee hold).
- The cauldron cards and watchtowers do not rerun.
