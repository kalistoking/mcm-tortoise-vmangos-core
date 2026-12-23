# The Barrens card review (tc/br-review from e96f292d0, cards of 7bef7e069), 2026-11-15

Scope: the fourteen cards built by `test-cases/The-Barrens/br_cards.py`:
- br-gilthares-lost, br-gilthares (Free From the Hold), br-shredder (The Escape), br-affray (The Affray);
- br-counterattack, br-counterattack-talk (Counterattack!);
- br-fizzule (Deep Cover), br-mission (Mission: Possible But Not Probable), br-polly (Plundering the Plunderers);
- br-principal (The Principal Source), br-sarilus (Sarilus Foulborne), br-jorn (Jorn Skyseer), br-fissure (Bubbling
  Fissure), br-stalker (Razormane Stalker).

They were checked against:
- SHEET.md (the rows W, GI, SH, AF, CA, FZ, MP, PO, DR, JO, FI, RS, the divergences D1-D22, the card plan 5, the open checks 6,
  the defects 8.2, R1-R4, DECISIONS);
- the module's C++ (`tb` below), with `ScriptedEscortAI.cpp`, `Commands.cpp` (`.respawn`, `.npc aiinfo`, `.quest status`,
  `.gps`), `Creature.cpp` (`GetAttackDistance`: the aggro radius by level), the spell table (`castingTimeIndex`) and
  `SpellCastTimes.dbc`, the creature and template rows in `sql/base`;
- the judge and the runner rules (marks, windows, `until` against `wait_for`, premises, the lint's window-owner checks).

There was no DB access, no lab run, no game client and no sub-agent. The fixes are in the generator only; the cards and the
floor table were regenerated from it, and the SHEET rows that named the old forms were corrected in the same commit.

The rule this review applies (the brief, overriding DECISIONS 2 and 4 for the cards): `expect_fail` only on i3 / w1. Where a
card meets a module defect of SHEET 8.2, a step judges the FIXED behaviour: red on C++ until the fix lands, named in the prose
as an open fix, never expect-failed on a C++ world. Where no player way meets a defect, the prose says so.

Tool checks, after the fixes:
- `br_cards.py`, then `br_cards.py --check`: up to date, 14 cards. The generator has 0 CR (LF only).
- `br_floor.tsv`: four rows added (the off-position place (-228, -1932) and Sarilus' melee spot (321.1, -2265.9)).
- `lint-cards test-cases/The-Barrens`: 14 cards, 14 clean, 0 errors; window-owner-maybe 0; teleport-floor 28 points checked.
- `play --dry` (dist `trt-0.2.1-787508e4-b15a05c378`): all fourteen say "ok: the card resolves and is self-contained".
- A window check by hand (a script over every check of every card): each `after` / `before` mark is set in its step, no window
  is reversed or open-ended, and every chat forbid has a chat line (`.gps` probe) inside its window.

| card | as built | after the fixes |
|---|---|---|
| br-gilthares-lost | GO; its Clean `.respawn` did nothing (F1). | **GO**. |
| br-gilthares | **NO-GO** after br-gilthares-lost: the Setup's `.respawn` did nothing, so the premise "alive at the cell" failed for 413 s (F1). | **GO**. |
| br-shredder | **NO-GO** on a rerun: the same `.respawn` (F1). | **GO**. |
| br-affray | GO; the prose claimed a fix is read by the next run (F9). | **GO**. |
| br-counterattack | **NO-GO**: CA6 / CA7 read lines no Lua ever printed (F5); items 4 and 6 not judged (F6, F7); the banner click stops a rows run unlisted (F8). | **GO**; Fight and End red on C++ until items 4 and 6 are fixed. |
| br-counterattack-talk | GO; item 5 not named (F10). | **GO**. |
| br-fizzule | **NO-GO**: FZ5 read before the evade (F2). | **GO**. |
| br-mission | GO (no finding of its own). | **GO**. |
| br-polly | GO (no finding of its own). | **GO**. |
| br-principal | GO with a risk: the W2 read on Sarilus stops the run if he is dead (F4). | **GO**. |
| br-sarilus | **NO-GO**: the walk never pulls him (F3). | **GO**. |
| br-jorn | **NO-GO** under the rule: JO2 judged the defect's page (F11). | **GO**; Talk red on C++ until item 7 is fixed. |
| br-fissure | GO with a risk: the W2 read on the Snapjaw (F4). | **GO**. |
| br-stalker | GO (no finding of its own). | **GO**. |

## 1. Findings and fixes

### F1 (blocker, Setup and Clean; br-gilthares-lost, br-gilthares, br-shredder). `.respawn` with One selected

br-gilthares-lost ended its Clean step with `.respawn`. br-gilthares and br-shredder sent `.respawn` in the Setup when the
subject was missing. In each place, One was selected: `here()` and the `.gps` probe select him, and a Lua `ClearTarget` clears
only the client, not the server's selection. With a unit selected, `.respawn` (`Commands.cpp:4979`) answers "select a creature"
and respawns nothing; its nearby mode runs only when no unit is selected. So the ORDER (lost card, then the escort) broke: the
escort card's premise failed for the whole 413 s respawn.

**Fix:** no `.respawn`. The Setup of br-gilthares and br-shredder waits until the subject is back (`until` every 5 s, at most
500 s, recorded), and the Clean step only abandons 898. The ORDER note, the headers and the card estimates were updated: the
card timeouts grew to 1600 s and 1130 s.

### F2 (blocker, Back; br-fizzule). FZ5 read before the evade

Fizzule's 120 s Reset_Timer counts down only while IsFriend, which is set at the second flare's SpellHit. So the evade and the
faction's return come at about f2 + 120.1, but the card read at f2 + 119: red on C++.

**Fix:** the read is at f2 + 123 (`hold_until("trtF2", 123)`), inside f2 + 118..130; the quote says so.

### F3 (blocker, Fight; br-sarilus). The walk never pulls a level-60 lead

The walk ended 12 yd from Sarilus. A level-60 lead against a level-~20 creature has an aggro radius of about 5 yd (the detection
range less the level difference, clamped, with a 5 yd floor: `GetAttackDistance`). Sarilus never pulled, the premise failed,
and the card could never judge. His casts (Summon elementals 6490, Frostbolt 20806) are 3 s each (`castingTimeIndex` 14) and
wait for each other, so the a..a+30 window was at its edge.

**Fix:** a second walk to 3 yd from him (`SAR_MELEE`, with a floor row); the window is a..a+36 with the hold at 36; `EYES` is at
a36; the step text and the deviation explain the 3 s casts and the second summon by aggro + 27 s.

### F4 (risk, Setup reads; br-principal, br-fissure). The W2 read on a creature that may be dead

These two cards read `.npc aiinfo` on a nearby creature (Sarilus, the Oasis Snapjaw) with a `wait_for` and a premise. If an
earlier run (br-sarilus, or the fissure's own clear) left it dead, the premise fails. Worse, a `wait_for` miss stops the
timeline.

**Fix:** `aiinfo_record`, which uses a plain wait and has no premise. The class is recorded, not judged (the world is told by
the run's world name). The fissure keeps its `.aoedamage 5000 20` clear after the read.

The open point "u + 12" in br-principal is **accepted**: the sampler 19565 has a 3 s cast (`castingTimeIndex` 14), so u..u+4
was too short.

### F5 (blocker, Fight; br-counterattack). CA6 and CA7 read lines no Lua printed

`br dies>=10` and `br dies>=20` were expected in the y10 / y20 reads. Those reads called only `trtsayat`, so the lines never
appeared and CA6 / CA7 were red on every world. The 214 window was also tied to the card's own count of the tenth death, but
the yell is sent before the tenth death's update reaches the client.

**Fix:** see F6. The fight now runs until 214 (then 218) is heard, and `trtdies(10)` / `trtdies(20)` are read at 214 + 2 s /
218 + 2 s.

### F6 (rule, Fight; br-counterattack). SHEET 8.2 item 4 judged in its fixed behaviour

The module counts every summoned Invader and Stormseer toward 10 and 20 (`tb:908-935`), including the four off-position
kolkars that respawn every 30 s near (-207.98, -1925.86). The card met the defect (its count includes whatever dies in view) and
judged the defective coincidence.

**Fix:** a player's way into the defect. After the accept, the lead runs 88 yd east (floor sampled: off Regthar's rise, then flat
at about 93) and kills the off-position kolkars there. He fights until four of his own "You have slain" lines, or one and none
left within 28 yd; a FALLBACK `.aoedamage` fires after 60 s. His own kills are counted apart: LUA_BR's new `trtSL` counts them,
and `trtSD` records the death count at a text's first hearing. Those kills are taken out of the baseline. Then he walks 73 yd to
the line and fights until 214, then until 218. CA6 and CA7 judge at least ten and at least twenty deaths at 214 + 2 s and at
218 + 2 s.
- Under the fix, the slot deaths alone yell 214, and the log holds at least those: green.
- Under the defect, the server also counted his off-position kills, which the log count leaves out: fewer than ten, red.

A new check, `br off=ok`, judges that he killed at least one. The Accept step raises the client's combat-log range for deaths to
200 yd where the setting exists (`pcall`, recorded). Fight is red on i1 / i2 / w2 until the module fix lands.

### F7 (rule, Banner and End; br-counterattack). SHEET 8.2 item 6 judged in its fixed behaviour

CA19 was only recorded. Krom'zar's two Invaders are not stored, so the end does not remove them (`tb:950-968`, `tb:874-906`).

**Fix:** the Banner fight targets Krom'zar only; the two Invaders are left to the guards. End reads at d + 56 whether a Kolkar
Invader is there (`TargetByName`, alive or dead) and expects `br adds=none`. End is red on C++ until the fix. No static 9524
exists in `sql/base`, so the read sees only event units.

### F8 (rows run; br-counterattack). The banner click stops a rows run

On i3 / w1 there is no event and no banner. The Banner step's click on object 164690 stops the run there, and it was not
listed.

**Fix:** Banner is added to the i3 / w1 `expect_fail`, with the reason in the prose. End and Turn-in are not reached there.
Every other click in the fourteen cards is on a static spawn that both modes have.

### F9 (prose; br-affray). Items 1-3

The prose said the fixes of items 1-3 are "read by the next run's rest state". A player does meet these defects: by dying or
logging out mid event, by losing a challenger from the ring, or by Twiggy's evade. This card plays one whole event from rest,
with one god-mode lead who stays.

**Fix:** the prose names items 1-3 as open fixes that this card does not meet, and says what a card for them would need. AF11 /
AF12 in the SHEET say the same.

### F10 (prose; br-counterattack-talk, br-counterattack). Items 5 and 8

Item 5 (any option of menu 1882 starts the event) has no player way: the menu has one option today. Item 8 (215 said by the last
summon, null if it failed) has no player way either: the summon does not fail in play.

**Fix:** both are named in the prose of the card that meets their code.

### F11 (rule, Talk; br-jorn). SHEET 8.2 item 7

JO2 expected the default page 1875, which is the defect: the module sends 90152 and then at once the default page.

**Fix:** JO2 judges the fixed page, the 90152 text (`still wandering around`, benilla's text, unverified). Talk is red on C++
until the module fix lands. The header names the open fix, and the SHEET's JO2 row and open check 6 say the same.

### Not module defects: DR1, DR2, DR3, RS2, D20, D21

These are rows divergences (SHEET D18-D22: "rows wrong", R1 / R3), not module defects:
- DR1 and DR2 are D18;
- DR3 is D19;
- D20 is Jorn's rows;
- D21 is the fissure;
- RS2 is D22.

Their quotes already call them rows divergences, and their `expect_fail` is only on i3 / w1. No change was needed, apart from
JO2's item 7 (F11).

## 2. The builder's open points

- **Sarilus a+30 and principal u+12:** sarilus is now a+36 (F3); principal's u+12 is accepted (F4).
- **The robust aiinfo reads:** done by `aiinfo_record` (F4).
- **The `setup_esc` flag skips:** accepted.
  - br-stalker's subject has no gossip flags to assert (None).
  - br-counterattack-talk asserts Regthar's ("125", "3").
  - Both still read W2.
- **The rows clicks:** F8. The other clicks are on static spawns.
- **Jorn's substrings:** accepted. The option and the page texts are read by substring, and every read records the page text.
  JO2 now judges the 90152 substring (F11).
- **The order and the shared NPCs:**
  - br-principal before br-sarilus is right: the principal's clear radius (20 yd) does not reach Sarilus (24 yd and 33 yd).
  - Gilthares' and the shredder's 413 s are waited for (F1).
  - br-counterattack-talk stays last.
  - The Counterattack card now also waits out Krom'zar's two Invaders on C++ while item 6 is open (their 10 min).
- **Trash n/a spots:** the walk legs pass only friendly units, units the event fights, or cleared spots. Gilthares' cell stands
  among the Theramore Marines: those are the escort's own fights.

## 3. Lab lessons applied

- Deaths are counted by "X dies." lines; the FALLBACK's kills are counted too.
- The lead's own "You have slain" lines are used only to take his off-position kills out (F6).
- `TargetByName` takes the nearest unit: End's read accepts alive or dead (F7).
- The aggro radius at level 60 decides the walks (F3).
- `ClearTarget` is client-only (F1).
- A `wait_for` miss stops the run (F4).
- The fights hold melee before their long waits, and god mode stays on.

## 4. Lead faction and Setup

Every card's lead matches its content:
- Orko for the Horde quests;
- Rogo for the Rogue quests 2458, 2478 and 2381;
- One for br-sarilus (1017 is Alliance).

The Setups are god mode, one hop and the subject's reads. The judged parts walk, fight, click and loot as a player does; their
FALLBACKs are named and recorded.

## 5. Open lab checks

1. The client's death-log range. The Accept step raises `CombatDeathLogRange` / `CombatLogRangeCreature` where they exist, and
   the result is recorded. The slot kolkars die up to 95 yd from the fight spot and up to 150 yd from the off-position place
   (F6).
2. "You have slain" for the lead's melee kills, and for a FALLBACK `.aoedamage` kill (F6).
3. Off-position kolkars must be present when the lead arrives (30 s respawn), and 214 must not come during that phase on a
   fixed module.
4. Krom'zar's Invaders:
   - corpses that decay before d + 56 only lower the detection;
   - the banner loot happens while the Invaders hit the lead (F7).
5. Sarilus pulls at 3 yd, and his casts land inside a..a+36 (F3).
6. Fizzule's evade comes at f2 + 120..123 (F2).
7. The 90152 text substring (F11).
8. The Setup wait of up to 500 s for Gilthares and the shredder (F1).
9. The stalker's patrol (movement_type 2; its `.go creature` hop is not floor-checked).
