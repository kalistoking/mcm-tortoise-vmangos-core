# Tanaris card review (tc/cards-new-way at 73ac71a5f), 2026-11-15

Scope: the seven cards built by `test-cases/Tanaris/ts_cards.py`:
- ts-tooga (One): Setup, Accept, Walk, Arrive, Turn-in;
- ts-tooga-lost (One): Setup, Accept, Away, End;
- ts-aquementas (One): Setup, First, Kill, Second;
- ts-cuergo (One): Setup, Map, Use, Loot, Turn-in;
- ts-yehkinya (One): Setup, Accept, Walk, Reward;
- ts-slickwick (One): Setup, Alpha, Beta, Gamma, Delta, End;
- ts-slickwick-horde (Orko): Setup, No-item, Toolbox, Alpha, Beta, Gamma, Delta, End.

They were checked against:
- SHEET.md, all sections (the rows W, TG, AQ, LM, YK, SW, X; plan 5 / 5.1; DECISIONS 1-9; D1-D15; open checks 6; lab notes 7);
- the module (`fork/1181dev:modules/mod-zone-tanaris/src/tanaris.cpp`, Tooga at 342-508);
- the core at fork/1181dev, which carries core batch 2 (95b2bf9c4):
  - `ScriptedFollowerAI.cpp` 200-400: `MAX_PLAYER_DISTANCE` 100, the 300 ms check, `SetFollowComplete`, `StartFollow`;
  - `ScriptedEscortAI.cpp` 214-312;
  - `Conditions.cpp` 420-460 (`CONDITION_ESCORT`'s group test);
  - `Commands.cpp` (`.quest status` 4240-4304, `.npc info` string 539, `.npc aiinfo` 10715, `.instance unload`);
  - `CreatureAISelector.cpp` and the `Permissible` of AggressorAI and ReactorAI;
- the fork's base SQL by `git show`:
  - every `creature` row of map 1 within 45 yd (2D) of Tooga's 26 legs and his two away points, with its template's level, faction and wander distance;
  - `FactionTemplate.dbc` of the 1.18.2 data, for the hostility of the factions 14, 15, 16, 35, 38, 49, 290, 413, 1682 and 1689 to the players and to 290;
- the runner's `wire.rs` (the `seen` / `gone` / `items` / `spell` shapes), `card.rs` (`walk_to`, `wait_for`, `melee`, `lab`), `judge.rs` (`lab_unmet`, `MARK_LEAD_MS`);
- the Stranglethorn Vale and Westfall reviews, `sv_cards.py` (its `lab` mark), `sg_cards.py` (its escort defence) and `test-cases/README.md`.

There was no DB access, no lab run, no game client and no sub-agent. The fixes are in the generator only, and the cards were regenerated from it.

Tool checks, after the fixes:
- `ts_cards.py`, then `ts_cards.py --check`: up to date, 7 cards. The generator was CRLF at 73ac71a5f and is LF now: 0 CR.
- `lint-cards test-cases/Tanaris`: 7 cards, 7 clean, 0 errors (teleport-floor: 14 points checked, one new: the hop back of ts-tooga-lost).
- `play --dry` (dist `trt-0.2.1-787508e4-b15a05c378`): all seven resolve ("self-contained").

| card | as built | after the fixes |
|---|---|---|
| ts-tooga | **NO-GO**. F3: TG7's one `.quest status` read can come before the credit. F1: a foe that jumps Tooga on a leg of up to 145 yd holds him while One walks on (TG2 miss, or the 100 yd abort). | **GO** for the first runs, with the lab points of section 4. C++: every judged step green expected. Rows: Accept declared; Walk, Arrive and Turn-in cannot judge by their premise. |
| ts-tooga-lost | **NO-GO**. F2: TG11's `gone` is made by the hop's range alone, so it cannot tell the abort from the range. F1: the hyena 11 yd off the way to the first away point, with no defence: a fight holds the follower's distance check. | **GO**. C++: all green expected. Rows: Accept declared; Away and End cannot judge. |
| ts-aquementas | **NO-GO on rows**. F5: First's `wait_for` on the attack start counts from s, and a rows Aquementas attacks before s: the wait misses and stops the timeline. C++ sound. | **GO**. C++: all green expected. Rows: First declared; Kill and Second cannot judge. |
| ts-cuergo | **GO**, with F6 (the `lab` read is a no-op), F8 (a quote) and F9 (a compass word). | **GO**. C++: all green expected. Rows: Use declared; Loot and Turn-in cannot judge; Map green. |
| ts-yehkinya | **GO**, with F7 (One trails her scene on the click's follow) and F9. | **GO**. C++: all green expected. Rows: Reward declared; Accept green. |
| ts-slickwick | **GO**, with F6 and F9. | **GO**. C++: all green expected. Rows: Alpha..Delta and End declared (D8, D9). |
| ts-slickwick-horde | **GO**, with F6 and F9. | **GO**. C++: all green expected. Rows: No-item and Toolbox green, Alpha..Delta and End declared (D8, D9). |

---

## 1. Findings and fixes

### F1 (blocker, ts-tooga Walk and Arrive, ts-tooga-lost Away). A foe can jump Tooga while One walks on
The builder's claim holds for the spawn points. Every hostile spawn stands 30.1 yd or more off the way:
- Glasshide Gazers (faction 49), Blisterpaw Hyenas (38), Scorpid Tail Lashers and Scorpid Hunters (413), Wastewander Rogues and Thieves and Caliph Scorpidsting (16);
- the factions are all hostile to the players and to 290 by `FactionTemplate.dbc`.

There are three exceptions:
- the Blisterpaw Hyena g22472 stands 11.2 yd off leg 1 and off the way to the first away point. It is 24.5 yd from his spawn, so the Setup's 30 yd clear misses it when he wandered away from his spawn (the hop is `.go creature`, his live place);
- the Steeljaw Snapper g2561083, 3.4 yd off leg 25, is faction 15, which is hostile to nobody;
- the Bronze Defender g2562204 is 43 yd off in 2D but at z -204.7, under the ground.

But the hostiles wander 25 yd (`wander_distance` 25, random movement), so they come to within about 5 yd of the way. Their aggro on Tooga is about 20 yd plus reach:
- Tooga is level 45 and the foes are 40-46;
- One's level 60 shrinks their aggro on One to 5 yd, not on Tooga.

A foe on Tooga gives him a victim, so he stops to fight while `walk_to` carries One to the leg's end (up to 145 yd). Two things then go wrong:
- the defence after the leg sees only enemies within 28 yd of One, so the TG2 read misses;
- if Tooga ends the fight with One beyond 100 yd, the follower aborts (`fai`: the distance check runs with no victim).

Fix:
- a guard helper `trtgd` on the follower:
  - he is selected by name;
  - farther than 11.1 yd, One follows him (FollowUnit);
  - in combat and near, One stays by him and the named FALLBACK `.aoedamage 20000 30` comes 3 s into his fight, at most once in 5 s, counted in `trtAoeN`;
  - his fights are counted in `trtGdN`; there is no swing;
  - it is true when he is near and out of combat, at most 60 s, and gives up after 3 s with no Tooga in view.
- every leg is walked in pieces of at most 50 yd on its own straight line (the same collision line), with the guard after each piece.
- at a leg's end: the old defend, the guard, a walk back to the leg's end (a walk of 0 yd unless the guard moved One; a walk ends the client's follow), then the TG2 read as before.

The same holds for the last leg in Arrive (before the mark a) and for the walk to the first away point in ts-tooga-lost. The walk record `tr` now also prints the guard's fight count.

### F2 (blocker, ts-tooga-lost Away). TG11's `gone 5955` cannot tell the abort from the client's range
The follower's lost check:
- `MAX_PLAYER_DISTANCE` is 100 yd, 3D, checked every 300 ms with no victim;
- on a solo leader beyond it, `OnEscortFailed(false)` + `DisappearAndDie`, with no quest fail.

The client drops a unit beyond 100 yd (the default continent visibility). The hop puts One 141 yd from Tooga, so both make the same `gone` at the same instant.

Fix: a forbid on `seen 5955 ` from l to the step's end:
- One holds at the second away point to l+25. A follower that missed the abort runs after him (MoveFollow works at any range, 8 yd/s) and is back in view within seconds;
- then a named FALLBACK hop back to the first away point (`.go xyz` on the server's floor, a new floor row): a Tooga still standing at his place of l is in view there;
- a `gone` re-arms `seen` in the wire log, so a re-stream is a new `seen` line;
- his respawn is 300 s off and his spawn is 112 yd from the first away point.

The `P_FLAGS0() and lua(...)` slip (it evaluated to the Lua action) is now a plain action.

### F3 (ts-tooga Arrive). TG7 read once, possibly before the credit
The credit comes from Tooga's `MoveInLineOfSight` with Torta within 5 yd and no victim. That is on his next relocation after One's last walk ends, which can be after the single read at about a+0.5.

Fix: `status_reads`, three `.quest status` reads 0.9 s apart (at about a+0.3, a+1.2 and a+2.1, all inside a+0 .. a+3). The Turn-in premise reads the same span.

### F4 (ts-tooga Arrive). TG3's chat forbid opened before the follow is complete
The forbid on his random lines started at a, and a mark with no offset reaches back 2 s. A random line (2/51 each per 5 s tick) in the last moments of the follow, before the credit, would fail it wrongly.

Fix: it now starts at a+3, the end of the credit's own window, and runs to the `.gps` probe as before.

### F5 (blocker on rows, ts-aquementas First). The attack start's `wait_for` waits from s
On rows Aquementas is faction 14 and attacks at the summon (u+3). That is before s, the first client sighting after u+5. A `wait_for` with `after = "s"` misses the line, and a miss stops the timeline, so a rows run would never play Kill and Second.

Fix: `after = "u"`. This is the same on C++, where faction 35 gives no attack before s+10.

### F6 (ts-cuergo, ts-slickwick, ts-slickwick-horde). The `lab` proof was a no-op
`lab_proof()` selected One and said `.npc aiinfo`. With a player selected, the command answers only that a creature must be selected.

Fix: the form of the Stranglethorn review's F7. There is no knob boss here, so the proof is `{ mark = "ai" }` alone. `lab = false` is judged on the chat from it to the step's end, which no knob line may hold.

The Tooga, Aquementas and Yeh'kinya cards keep their real `.npc aiinfo` on the subject (W2) after the mark, which is a valid proof.

### F7 (ts-yehkinya Reward). One trails her scene on the click's follow
`near_click` follows her with FollowUnit, and the follow outlives the click. One would trail her to point 1 and on toward point 2.

Fix: a walk back to the spot 4 yd west of her right after the reward (r+0.3; the walk ends the follow). The YK2 read follows at r+1 as before.

### F8 (ts-cuergo Loot). The loot quote
Cuergo's Key 9275 is a quest drop (-100) of each of 7899, 7901 and 7902 (`w0511`). The first corpse looted gives it and the next give none.

Fix: the quote and the header now say that the card loots the three names in turn and that this reads the same as the SHEET's one corpse. The old wording said it looted "until the key is held", which it does not.

### F9 (prose). Compass words
In WoW, +x is north and +y is west. Corrected:
- "4 yd north of Yeh'kinya" is 4 yd west;
- her points: point 1 lies 6 yd south of her and point 2 86 yd east;
- "6 yd east of the landmark" and "4 yd east of each panel" are north;
- the toolbox lies about 360 yd south-south-east of panel Alpha, not 380 yd south-west of the rig.

### F10 (prose, every card). D10 is wider at 1181dev
Core batch 2 changed only the escort base and `CONDITION_ESCORT`'s group test (`Conditions.cpp` 425-446). There a dead member, one beyond range or one without the quest counts as lost. FollowerAI is untouched: any member within 100 yd counts, dead or alive, and there is no quest filter.

D10 stays open and the gap is wider. The header says so and still calls D9 and D10 open, never accepted.

---

## 2. The builder's open points: accepted or fixed

- **Tooga's route**: fixed by F1.
  - Walls and water cannot be proven offline. The legs are `walk_to`, and the floor table covers only the teleport points.
  - The last leg ends on Torta's line at the shore (her z 0.8).
  - A stall shows as `blocked at` in the run log and as a TG2 miss. That is lab point 1.
- **TG11's window**: fixed by F2.
- **Cuergo's three loots**: accepted, with the quote fix of F8.
- **The unverified text forms**: accepted as records.
  - The monster-say record matches one plain word of each text.
  - YK4's wire form is `spell 24085 by 8579 hit on 8579 [..]` or `... no targets [..]` (wire.rs), and the pattern `spell 24085` matches either.
  - YK4's window r+2 .. r+8 holds the cast at point 1 (about r+3.5).
  - YK5 and YK11 stay shots. The wire log also has `items 8579 <main> <off> <ranged>` on every change of her hands, which the first run reads beside the shots. A judged clause can follow once that run sets the display ids.
- **`lab = false` by `.npc aiinfo` on the lead**: fixed by F6.
- **The walk-to-click follow**: accepted for the reach.
  - `trtnear` needs five ticks inside 9.9 yd while following; the client's follow closes to 2-3 yd, inside the 5.56 yd service range.
  - The follow outlives the click. That is F7 for Yeh'kinya.
  - At Tooga's accept it lasts only until the Walk's first walk (a few seconds, both units within a few yards).
  - Torta and Ironboot stand still.
- **GM off before the premises (Tooga cards)**: accepted.
  - The follow to a wandering Tooga is a player's.
  - The reads are account-level commands.
  - The spawn reads come after `.gm off` + `.gm visible on` + 2 s.

---

## 3. Checked and sound

- **expect_fail on i3 / w1 only, never on a C++ world**:
  - tooga and tooga-lost: Accept;
  - aquementas: First;
  - cuergo: Use;
  - yehkinya: Reward;
  - both Slickwick cards: Alpha..Delta and End.

  Every later rows step has a failing premise:
  - npc flags 0 at the accept + 1 s;
  - faction 35 at s+1;
  - five "X dies." lines;
  - COMPLETE after the loot or at the arrival.

  Map (cuergo) and Accept (yehkinya) are equal on both worlds. No-item reads 0 options on rows (no menu) and Toolbox is green on both (the loot, or its named FALLBACK `.additem`). The module defects TG3 and YK11 are recorded, never expect-failed. There is no `rows:` depends until the rows land.
- **Rows AI**: AggressorAI from `ai_name ''` with no script (the permit check of the selector) is the right rows answer today, and CreatureEventAI once R1 lands.
- **Formats**:
  - `.quest status`: "Quest ID: %u - [%s] - Rewarded: %s (%s)", so `Quest ID: 1560 - [COMPLETE]` and `... - Rewarded: Yes` match;
  - `.npc info`: "Faction: %u." and "npcFlags: %u." on their own lines;
  - `.npc aiinfo`: "AIName: %s (%s) ScriptName: %s".

  The right unit is selected before each read: SELF before `.quest status` and `.gps` on One, the pick by name before `.gps` / `.npc info` on a unit.
- **Windows, by hand**: every `after` / `before` mark exists in its own step. Reads printed after a closing mark fall outside, because `lread` closes 1 s after its chunk and the renderer adds a 1 s margin before a Lua end mark. The merged steps judge each SHEET row in its own window:
  - Arrive: TG7 a .. a+3; TG8 per line from a; TG3 a+3 .. gpe; TG9 wp and a+33 .. a+90;
  - First: AQ1 u+2 .. u+6; AQ2 f1; AQ3 f2 and s+10 .. s+16; AQ4 from c; AQ6-AQ8 from c;
  - Second: AQ1 u2+2 .. u2+6; AQ5 t2 and qc;
  - Use: LM1 u .. u+3; LM2 u .. u+6 and u .. z2;
  - Reward: YK1 ys; YK2 f1; YK3 p1r; YK4 r+2 .. r+8; YK6 yy; YK7 fz; YK8 p1+8 .. p1+25, the `seen` anchored on the `gone`, and eg; YK9 f3.
- **Chat forbids** have a `.gps` reply inside: the probes `sg`, `mg` and `gp`. The wire forbids need none.
- **wait_for**: every one waits on a line both modes write (`npcFlags: `, `AIName: `, `X: `), and after F5 the attack starts too.
- **Fights**:
  - `{ melee = true }` comes before every long fight wait (Kill, Second, Use). In First, One stands as the victim for the timers, with no swing needed and no evade (in reach).
  - `.god on` is never turned off.
  - Swings only within 9.9 yd.
  - Every `.aoedamage` is a named FALLBACK with its count recorded.
  - Deaths are counted by "X dies." lines only.
  - The gossip lists step by 2 (`trtaccept`, `trtturnin`), and `GetGossipOptions` is halved.
- **Orko alone (Horde)**:
  - the Slickwick Workers' faction 1682 is friendly to the Horde (friendly mask 4) and hostile to the Alliance;
  - the Animated Oil (14) is hostile to all;
  - the toolbox is an object;
  - so Orko's clear hits only the oil, and One's card clears both.
- **Lead faction**:
  - One for the neutral goblin content (1560, 2882, 4005, 8181) and for 41762 (Alliance only);
  - Orko for 41764 (Horde only).

  Every Setup is the hop, god mode, the quest or items by GM where the accept is not the subject, the premises and the world proof. The judged parts (accepts, walks, uses, gossips, fights, loot, turn-ins) are a player's.

---

## 4. Left open for the first runs (lab points)

1. **Tooga's way**:
   - the run log's `walk ... reached` for every piece (a `blocked at` sets a new point);
   - the `tr` record's guard fights and FALLBACK count;
   - the Hyena g22472 when he stood away from his spawn.
2. **TG9**: the water point is 95.8 yd from One, inside the default continent visibility of 100 yd with a 5 yd margin. Check `Visibility.Distance.Continents` on each world (it must be at least 97), else that `gone` is the range.
3. **TG7**: which of the three reads first says COMPLETE (the credit's real delay).
4. **TG11**: the `seen 5955` forbid through l+25 and the hop back; the `.gps` records `tp` and `ar`.
5. **Aquementas on rows**: the attack start's line from u, and the `c` mark it sets.
6. **YK4's cast line form**, and her `items 8579` lines for YK5 / YK11 beside the shots.
7. **The monster-say words** of every line (benilla's chat form).
8. **D9 and D10**: open, as the header says.
