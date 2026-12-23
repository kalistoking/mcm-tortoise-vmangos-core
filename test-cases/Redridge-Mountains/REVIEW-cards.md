# Redridge Mountains card review (tc/rr-sheet from 193a5a42e), 2026-11-10

Scope: the two cards built by `test-cases/Redridge-Mountains/rr_cards.py`:
- rr-keeshan-escort: Setup, Accept, Cave, Outside, Home, Cleanup;
- rr-keeshan-lost: Setup, Accept, Away, Back, Cleanup.

Both play One, the level 60 Human Warrior, alone. They were checked against:
- SHEET.md sections 1, 4, 5, 5.1, 7, 8.3 and DECISIONS;
- `agent-wiki/gaps-checklist.md` (its 12 questions), `card-format.md` and `pitfalls.md`;
- the module's C++ (`fork/1181dev:modules/mod-zone-redridge-mountains/src/redridge_mountains.cpp`) and the core's `ScriptedEscortAI.cpp`;
- `sql/base/tw_world_script_waypoint.sql` (the 54 points of 349) and `tw_world_creature.sql` (Keeshan, Marris and the Blackrock orcs round the path);
- benilla's quest log (`GetQuestLogTitle`'s isComplete, `ui_quest_log.rs:635-640`) and its `walk_to` cap (`WALK_MAX` 150 yd);
- the judge in `crates/trt/src/testrun/` (card.rs, lint.rs, judge.rs, wire.rs);
- the run folders in `<wow>/source/tortoise-runs` for the line formats (below);
- the model review `test-cases/Blasted-Lands/REVIEW-cards.md`.

There was no DB access, no lab run and no sub-agent. The fixes are in the generator only, and the cards were regenerated from it.

Tool checks (dist `trt-0.2.0-4a60a943-beb71828b2`), after the fixes:
- `rr_cards.py --check`: up to date, 2 cards. The generator, the cards and this file are LF (0 CR).
- `lint-cards test-cases/Redridge-Mountains`: 2 cards, 2 clean, 0 errors.
- `play --dry`: both cards resolve ("self-contained", precondition `lab=false`). Steps: escort 7, lost 6 (one written by trt each).

| card | as built | after the fixes |
|---|---|---|
| rr-keeshan-escort | **NO-GO** (F2: the KE5 shot is taken after he stands up; F3: the Cave and Home bounds are shorter than a fought escort; F7: the Marris click can stop the run) | **GO** for the first runs. Rows: red at Accept today (D1/D2), then cannot judge at Cave, Outside and Home on their walk premises. |
| rr-keeshan-lost | **NO-GO** (F1: orc 17872 fights Keeshan right when One leaves, so the lost check is held and KE16 reads red on C++) | **GO** for the first runs. Rows: red at Accept today (D1/D2), cannot judge at Away and Back. |

---

## 1. Findings and fixes

### F1 (blocker, rr-keeshan-lost Away, C++ mode). A fight holds the lost check past KE16's window
- The C++ lost check runs only while Keeshan is out of combat (`esc:307-309`). Its timer fires 1 s after the start and then every 5 s (`esc:310-323`).
- The 40 yd sweep leaves orc 17872 (entry 435) 41.4 yd from the spawn and 2.9 yd from his fifth leg. Keeshan comes within 21.7 yd of it at about acc+12, 17 yd at acc+14 and 12.4 yd at acc+16.
- The port comes about 16 s after the accept, not 7 s as the header said:
  - the Accept's reads end about 12 s after the accept (`.gm on`, the `.gps` barrier, `.npc info`, two Lua reads, `GM_OFF`);
  - then Away's 3 s wait, `.gm on` and 1 s.
- **Effect:** the orc takes Keeshan at about acc+13.5. Every 5 s check is skipped while he fights, so the fail comes after `qfe` and `rr q219=failed` reads red on the world that is right.
- **Fix:**
  - the lost card sweeps 65 yd (`SWEEP_LOST`). The closest unit it leaves is 24.7 yd from the path's first 50 yd (17873), past an orc's aggro reach.
  - a premise forbid `attack start by 349 on ` from Away's start to `qfe`. A fight there makes the step cannot judge, not red.
  - the header says about 16 s, and why the fail still lands within 10 s of the port.
  - the card now writes `trash_why`, which states the 65 yd and its reason (F10).

### F2 (high, rr-keeshan-escort Outside). The KE5 shot showed a standing Keeshan
- The step began `mark b`, then the `until` for text 27, then the pick, face and `shot "b+3"`.
- **Effect:** the shot was taken after text 27, when he has stood up and walks to WP27. The eyes clause labelled "Keeshan sits" pointed at a picture of the opposite.
- **Fix:** the pick, face, zoom and shot come right after `mark b`, about 6 s into his 16 s sit, before the `until` for text 27.

### F3 (high, rr-keeshan-escort Cave and Home, C++ mode). The bounds were shorter than a fought escort
The 380 s and 700 s were estimates. Worked from the 54 points of `swp:44` and his walk of 2.5 yd/s (`speed_walk` 1):
- **Cave:**
  - path: 13.0 yd to WP1, then 328.1 yd to WP26, so 341.1 yd;
  - time: 2.5 s (the first point's delay, `esc:519`) + 136 s of walk with no fight;
  - fights: about 17 orcs of the cave stand beyond the 40 yd sweep;
  - the old text 26 window was acc+0..360, with the loop's cap of 760 ticks.
- **Home:**
  - path: WP26 to WP53 is 918.5 yd;
  - time: 16 s of sit + 367 s of walk with no fight;
  - fights: about 26 orcs of the valley lie along it (the camp at WP29-31 with Kazon 584 at WP29, and WP46-48);
  - the old text 29 window was 600 s from text 26.

**Effect:** a slow fight in the cave or the valley read KE5 or KE7-KE9 red on the right world. The loops were bounded by ticks, not time, so a slow tick moved the bound.

**Fix:**
- the bounds are `CAVE_MAX` 480 s from the accept and `HOME_MAX` 900 s from text 26;
- the loops end on the text or on `GetTime()` against the accept / text 26;
- each long step has its own `timeout`: Cave 540 s, Home 1020 s;
- the card's estimate is 1200 s, so the timeout is 1710 s. The bound case is about 1550 s.
- the quotes and the header derive the yards and seconds from named constants (`PATH_CAVE`, `PATH_HOME`, `WALK_YD`).

### F4 (medium, rr-keeshan-escort Cave, Outside, Home). No walk premise; the header promised cannot judge
- The header said that on a rows world Cave, Outside and Home "read cannot judge (their anchors never come)". Only KE11/KE12 hang on an anchor:
  - Outside's say26 / say27 / MOVE27 read red;
  - Home's say29 / complete / say30 / gone read red.
- So one root (D2: he never walks) was counted again as seven reds. The SHEET (section 5.1) plans a walk premise per step.
- **Fix:**
  - **Cave:** the premise `move 349 walk to` within 20 s of the step's start.
  - **Outside:** a `.gps` read of One at the step's start, more than 25 yd (2D) from the spawn (`rr ow walked`). WP26 is 140 yd away. It is not a wire move, because the move that ends the sit is KE6's own subject.
  - **Home:** the premise `move 349 walk to` within 30 s of the step's start.
  - **The header:** it says what rows read today.
  - **Home's loop:** it ends after 30 s when Outside read One at home (`trtWalked == false`), so the rows run does not idle 900 s. An unread place does not end it.

### F5 (medium, rr-keeshan-escort Outside). MOVE27 hung on `b` with about 1 s of early margin, and the sit was not read
- `b` is text 26 + about 3 s (the Cave's tail), and WP27's move comes 16 s after text 26. The window `b+12..b+26` therefore opened only about 1 s before the move.
- No clause read that he stays put during the sit.
- **Fix:**
  - MOVE27 is anchored on the chat's text 27, "The Blackrock infestation is thick" (`anchor_log = "chat"`, within 3 s; the same form as bs-stadium);
  - a forbid `move 349 walk to` in `b..b+8` reads the sit. A chase is `run to`, so a fight at the cave mouth does not trip it.

### F6 (medium, rr-keeshan-escort Home). KE9's window opened 0.7 s before the expected `gone`
- Text 29 is followed by WP53's 4 s, then text 30 and WP54's 4 s, then the path's end. That puts `gone 349` about 8-9 s after `h`. The window `h+7..h+12` left too little room either side.
- **Fix:** `h+5..h+13`, and the hold goes to `trtH`+15, so the window ends inside the step.

### F7 (medium, rr-keeshan-escort Cleanup). The Marris click could stop the run
- The escort ends at WP53/WP54 (-9277.47, -2296.19), 6.8 yd from Marshal Marris 6720. One follows 2-4 yd behind, so he stands 4-10 yd from Marris.
- A `click` out of reach stops the run (`card.rs`, `click`).
- **Fix:** `walk_to` (-9281.6, -2297.4), 2.5 yd from Marris, before the pick and the click.

### F8 (low, rr-keeshan-lost Away). KE16's "he goes home and disappears" was not read
- **Fix:** `gone 349` from the fail's read (`lf`, with its 2 s lead) to `qfe` (`esc:318`, `ResetEscort` `esc:332-345`). One at 150 yd still gets it: the lab worlds update to about 250 yd (seen lines at 244-250 yd in the mu-plains and ti-ulag runs).
- Back's `seen 349 hp` stays an expect. Without a despawn no new `seen` comes, since One stays in range the whole time. With the gone it now reads as a pair. Faction 12 and npc flags 2 remain the real KE10 proof.

### F9 (low, rr-keeshan-lost header). The timings were wrong
- The port comes about 16 s after the accept, not 7 s.
- Back starts about 8 s after the port, not 13 s: the check fires about 4.5 s after the port, and the read follows it.
- The respawn comes about 26 s into Back.
- **Fix:** the header now says so.

### F10 (low, both cards). The sweep's reason was not in the card
`TRASH_WHY` was passed to `add()` but never rendered. **Fix:** the card writes `trash_why` (escort: 40 yd; lost: 65 yd and why).

### F11 (low, open, not fixed)
- **The rows run idles:** a rows run of the escort idles through Cave's 480 s before its premise reads cannot judge. Nothing in Lua can see the missing wire move, and benilla's `GetPlayerMapPosition` has no run evidence yet.
- **The fight tick:** `trtkt` alternates between Keeshan and the orc each tick, which roughly halves One's damage in a fight. It slows the escort and is covered by F3's bounds.
- **The walk back:** Back's `walk_to` from AWAY to the spawn is 149.98 yd, at the 150 yd cap, and crosses the cave's hill. It will most likely end `blocked at`, and the `.go xyz` home FALLBACK does the rest. The walk is not Back's subject: KE10 is read at the spawn.

## 2. The builder's deviations

| deviation | verdict |
|---|---|
| Lost has an extra Cleanup step (abandon, `q=absent` premise) | Sound: not judged, so a rerun starts clean. |
| The port in Away about 7 s after the accept, not 4 s | Sound in principle: the Accept's windows must end inside their step. The figure was wrong, though: it is about 16 s. The delay let orc 17872 in (F1), which is fixed by the 65 yd sweep and the no-fight premise. |
| KE10's `seen 349` window, 60 s from Back's start | Sound: the respawn comes about 26 s into Back, so the window has 34 s of slack. KE16's `gone` is now read in Away (F8). |
| Back's premise that the quest failed in Away | Sound: it names the precondition (no fail, nothing to come back) and does not hide KE10, whose clauses are all read after it. |
| KE4's `.gps` distance dropped; the walk premise is 349's wire move | Sound: the wire's `move 349 walk to -8769.6 -2185.7` names WP1 itself, which is a stronger proof than One's distance. The later steps needed their own walk premise (F4). |
| Cross-step texts (WP 26/27/29/30) judged in Lua from the monster-say clock | Sound: `CHAT_MSG_MONSTER_SAY` stamped with `GetTime()` does not care where a step ends, and the chat log carries the same lines. The windows were too short (F3). |

## 3. Checked and sound
- **Lead One:**
  - quest 219 has RequiredRaces 589 (Alliance only);
  - Keeshan and Marris are faction 12 (Stormwind);
  - Lakeshire is an Alliance town;
  - the SHEET says why One leads.
- **The quest dialog:**
  - Keeshan has npc flags 2 and one quest (`w0510:2487`), so the click opens the details panel and `AcceptQuest()` takes it;
  - `trtaccept` also handles a greeting or gossip frame;
  - the turn-in goes through progress, then reward (`trtturnin`).
- **The sweep:**
  - `.aoedamage` hits only the units One may attack, and Keeshan (faction 12) is not one of them;
  - the `v0` premise reads him alive, at full hit points, near and idle after the sweep, so a stray hit would read cannot judge, never green.
- **Line formats, as seen in real runs:**
  - `move <entry> walk to x y z N pts T ms` with the end point at %.1f (mu-plains-vision w2-20261110-102303, an escort's moves). MOVE1 and MOVE27 round to it.
  - `start <spell> by <entry> at <target>`, `attack start by <entry> on <entry>`, `seen <entry> hp`, `gone <entry>`.
  - `.npc info`'s "Faction: N." and "npcFlags: N."; `.npc aiinfo`'s "AIName:".
  - "Name says: text" in WoWChatLog.
  - `GetQuestLogTitle`'s isComplete is 1 / -1 (benilla).
- **The rows side:**
  - it is never falsely green;
  - today it is red at Accept (D1: no text 25, faction 12, npc flags 2; D2: no first move);
  - every later step reads cannot judge on its premise: the walk or the fail;
  - after rr-rows R1, red only at Cave's KE11/KE12 until R2 gives him the spells.
- **W2:**
  - `npc_corporal_keeshan_escortAI` on C++, or AggressorAI / CreatureEventAI on rows, as in the BL pattern;
  - the class is recorded in the chat log.
- **Windows:**
  - every window stays in its step (lint `window-step`, `window-clipped`: 0);
  - the anchors are real events: the accept, text 27 in the chat, his first `attack start`, text 29.
- **KE11/KE12:**
  - the module casts 21008 every 5 s and 11972 every 8 s, counting only while he has a victim (`rr:109-123`), and an evade restarts both;
  - One only watches the first fight for 10 s, so both casts fall inside it.
- **Play like a player:**
  - the accept, the follow, the fights, the walk to Marris, the turn-in and the abandon are a player's;
  - the GM acts are all FALLBACK: the hop, god mode, the sweep, the reads, the port away and the port home if the walk is blocked.
- **No task ids:** none in the code, comments or literals.

## 4. Left open for the first runs
1. **The casts:** whether `start 21008 by 349` comes about 5 s and `start 11972 by 349` about 8 s after his first `attack start`, and whether Shield Bash needs the shield he carries.
2. **The real times:**
   - accept to text 26 (about 140 s without a fight, bound 480 s);
   - text 26 to text 29 (about 383 s without a fight, bound 900 s);
   - the number of fights on the way.

   Narrow the bounds from the first green C++ run.
3. **Lost:**
   - that `.aoedamage 5000 65` leaves no orc that reaches his first legs (the no-fight premise reads it);
   - that the fail comes within 10 s of the port.
4. **`.gps` with GM off** (Outside's walk premise): the command asks the account's level, not GM mode. If it does not answer, the premise reads `noread` and the step is cannot judge, not red.
5. **Marris:** that the walk to (-9281.6, -2297.4) ends `reached` and the click opens the reward.
6. **Back's walk:** most likely blocked by the hill (F11). Expect `rr back=fallback`.
7. **The rows package's shape:** whether R1 makes the same `move 349 walk to` lines (`Start(false)`, walking) and the same texts through the monster say.
8. **Event 152:** do not run between 02:00 and 03:00.

## 5. Running split
One file per card, run on a C++ world (i2 / w2) and on a rows world (i3 / w1, after rr-rows): four runs in all. Per world, one after the other, never in parallel (one Keeshan):
1. rr-keeshan-lost (about 3 min);
2. rr-keeshan-escort (about 17 min expected, up to 26 min at the bounds), at least 30 s after the lost card's Keeshan is back.
