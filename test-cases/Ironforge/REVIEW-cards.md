# Ironforge card review (tc/if-cards from 5c43f29fb), 2026-11-14

Scope: the five cards built by `test-cases/Ironforge/if_cards.py`:
- if-magni-fight: Setup, Alone, Pair, Errors, Last, Clean (Orko, Horde, alone);
- if-hateforge-turnin: Setup, Ready, Turn-in, Clean (One);
- if-mekkatorque: Setup, Hello, Clean (One);
- if-myolor: Setup, Hello, Prepare, Weaponsmith, Offer, Switch, Clean (One);
- if-krathok: Setup, Hello, Clean (Orko).

They were checked against:
- SHEET.md (the mechanic rows W, MA, MQ, MK and BS, D1-D14, the plan 5 and 5.1, the lab points 7.1-7.8, DECISIONS 1-9, the module defects 1-11);
- the module's C++ (`fork/1181dev:modules/mod-zone-ironforge/src/ironforge.cpp`) and its README, and the core's `CreatureEventAI.cpp`
  (SUMMON_GUARD), `GuardMgr.cpp`, `Creature.cpp` (`CanAssistTo`), `Spell.cpp` (`CheckRange`) and `Commands.cpp` (`.quest status`, `.setskill`);
- the fork's SQL by `git show` and the base dumps: every `creature` row within 50 yd of Magni, the fight spot and the Clean hop, within
  30 yd of Myolor, Ironus and Mekkatorque, with their templates and factions;
- the judge and the runner (`crates/.../testrun/`): judge.rs (`MECHANICS`, the swing clauses, `when`, `anchored`, the windows),
  card.rs (the Horde leads, the party and companion refusals, `melee`), timeline.rs (`{ melee = false }` stops the swing);
- the Westfall, Searing Gorge, Loch Modan, Undercity, Thunder Bluff and Teldrassil reviews, Silverpine's walk-in (`sp_cards.py`) and
  `test-cases/README.md`.

There was no DB access, no lab run and no sub-agent. The fixes are in the generator only, and the cards were regenerated from it.

Tool checks, after the fixes:
- `if_cards.py`, then `if_cards.py --check`: up to date, 5 cards. The generator and the cards have 0 CR.
- `lint-cards test-cases/Ironforge`: 5 cards, 5 clean, 0 errors (teleport-floor: 9 points checked).
- `play --dry` (dist `trt-0.2.1-1d893d3ab-ba2e0c9c32`): all five resolve ("self-contained", precondition `lab=false`). Steps:
  if-magni-fight 6, if-hateforge-turnin 5 (one written by the runner), if-mekkatorque 3, if-myolor 8 (one written by the runner), if-krathok 3.

| card | as built | after the fixes |
|---|---|---|
| if-magni-fight | **NO-GO**. F1-F3: the pull could fall before its mark, the fight's clock ran up to 3 s behind the judge's anchor, and all three Knock Aways hit a running swing ("swing refused: range", not exempt), so Alone, Pair and Last were red on C++. F4, F5: MA7, MA9's second bolt and MA10 could never be judged. | **GO** for the first runs, with the lab points of section 4. C++: Alone, Errors and Last green; Pair cannot-judge (no second Horde attacker, accepted). Rows: Alone and Last declared; Pair cannot-judge. |
| if-hateforge-turnin | **GO**, with F7 | **GO**. C++: every judged step green. Rows: Turn-in declared. |
| if-mekkatorque | **GO** | **GO**. Green on both modes (D10). |
| if-myolor | **GO** | **GO**. C++: every judged step green. Rows: Hello and Offer declared; Switch cannot-judge by its premise. |
| if-krathok | **GO** | **GO**. C++: green. Rows: Hello declared. |

---

## 1. Findings and fixes

### F1 (blocker, if-magni-fight Alone, both modes). The pull could come before its mark

Alone said `.gm off`, waited 1 s, said `.gm visible on`, waited 1 s, and only then set mark g. Magni pulls a visible level 60 Horde player
4 yd in front of him by sight (aggro radius 20 + 3 = 23 yd). That attack start can come in the second after `.gm visible on`, before g.
MA1 (`attack start` in g..g+4) is then red, and every timed window, which hangs on the first attack start after g, hangs on nothing.

**Fix.** Mark g is set before `.gm off`, as in the Thunder Bluff fight. MA1 stays g..g+4. The player's first swing cannot start before
g+4.5 (2 s of GM off, the pick, the walk-in hold, 1.5 s, the swing), so an attack start in g..g+4 is Magni's own sight pull.

### F2 (blocker, if-magni-fight Alone and Pair, C++). The fight's clock ran behind the judge's anchor

The holds (Knock Away's mark k at a+19, the swings, the threat read, Pair's t) ran on a Lua stamp taken after the walk-in and after the
`wait_for` on the attack start. The `wait_for` returns at once when the line is already there, so the stamp could be 2.5-3 s after the
line the judge anchors on. The mark k at "a+19" was then a+21.5 on the judge's clock, after Knock Away (a+20 on C++).

**Fix.** The clock is armed before g: a frame stamps the moment the player enters combat (PLAYER_REGEN_DISABLED), which is the moment
of Magni's attack start. After the `wait_for`, the stamp is printed with its age (`if stamp <s>`), and it falls back to "now" only when
no entry came (`if stamp late`, with `if clock in combat` recorded at arming if the Setup left the player in combat).

### F3 (blocker, if-magni-fight Alone, Pair and Last, C++). Knock Away hit a running swing

Knock Away 20686 comes at a+20, a+40 and a+60 on C++. The swing ran through all three: through Alone's k (the hold stopped only after
it), through Pair (swings at a+39 and a+45) and through Last (`{ melee = true }` at its start, with the third Knock Away inside it).
A knocked-back player's running swing logs "swing refused: range". The judge exempts a knockback only for the spells in `MECHANICS`, and
20686 is not there. So each of the three steps was red on C++.

**Fix.**
- Alone: `{ melee = false }` at k (a+19), before the first Knock Away; Orko walks back in after the MA7 read (F4).
- Pair: the swing stops at a+38.5 and starts again in reach after a+43.5 (the second Knock Away is due in a+39..a+42).
- Errors ends with `{ melee = false }`, and Last plays with no swing. The blow is a GM `.damage`, so Last does not need one.
- Tool change that would remove this workaround: add 20686 Knock Away and 22911 Charge to the judge's `MECHANICS`.

### F4 (major, if-magni-fight MA7). The distance read came before the knockback

MA7's premise, the `.gps` read of Orko's place, was taken at about k+0.5 (a+19.5). On C++ Knock Away comes at a+20 (window a+19..a+22),
so the read saw Orko still in melee. It said `far=no` every time, and MA7 was never judged. Also, its `when` line had to fall inside
k..k+3.

**Fix.** The read is held to a+23.3, after the landing. MA7's window is now k..k+6.5 (Knock Away, the landing, the Charge), and the
read's line (about a+24.2) falls inside it. The distance stays measured from Magni's spawn, so a Charge that has already moved Magni
does not change it.

### F5 (major, if-magni-fight MA9 and MA10). `when` that could never hold

MA9's second bolt (b1+0.8..b1+3.5) and MA10 (b1+4.5..b1+10) carried `when = ["by player-"]`, Rogo's opener. That opener comes before
the first bolt b1, so it is never inside those windows. With a second attacker, the clauses would always be not applicable.

**Fix.** The `when` is dropped from both. The anchor on the first bolt is now the guard: with no bolt, the anchor is missing and the
clause is not judged. MA9's first bolt keeps its `when` in t..t+3, where the opener does fall.

### F6 (major, every swing of if-magni-fight). The walk-in rule

The walk-in waited for CheckInteractDistance 3 with no face and no breath, and the swings re-pressed at the holds (a+6, 12, 18, 26, 28,
39, 45, Errors) were not range-guarded. After a knockback, or when Magni moved, a swing could start from beyond the reach.

**Fix.** The walk-in is the Silverpine form: pick Magni, face, `{ melee = true }`, then hold with `face` until CheckInteractDistance 2
(11.1 yd). After 1.5 s, the swing starts once within 9.9 yd (CheckInteractDistance 3). Every later swing is guarded too: it starts only
within 9.9 yd, else it records `if swing out of reach`.

### F7 (minor, if-hateforge-turnin MQ3). The second-say forbid started 0.6 s after the reward

MQ3 forbade a say in rq..rqe, where rq was 0.6 s after the reward. A first say that came later than 0.6 s would be read as a second
one. That can happen through a rows world's script tick after R1, or on i1's latency.

**Fix.** MQ3 is now "exactly one say" (min 1, max 1) from r to the window's end (about r+6.5, with the `.gps` probe inside it). The
mark rq is dropped. On a rows world today MQ3 is red with MQ1, because there is no say; Turn-in is declared there.

### F8 (minor, prose)

- The Clean hop was called "76 yd north"; it is 76 yd west (+Y is west). Fixed in the constant, the hop's comment and the step.
- The fight's header named the runner by its tool name; it now says "the runner". The world header's crate, named by the tool's name, is now "the test
  runner's crate".
- The world header said every wire window starts at least 2 s after `.gm off`. The pull's window (F1) is now named as the one exception:
  it reads only Magni's attack on the player, which a GM is never sent.
- The fight's header now describes the clock, the knockback stops and MA9 / MA10's anchor.

---

## 2. The builder's points

1. **Rogo is dropped; Orko plays the fight alone.** Accepted.
   - Verified in card.rs: Orko and Rogo are the Horde leads, and a Horde lead plays alone. A `party` naming anyone after the lead is
     refused ("names Rogo after its lead"). The companion bots all have Human bases and are refused beside a Horde lead (the reader's
     refusals and their tests).
   - No card on tc/cards-new-way plays two Horde characters; Durotar and Hillsbrad name Rogo only as an alternative lead.
   - Without a second attacker, Pair cannot be judged. That is not a fail and not in `expect_fail`. Pair still plays the fight on (the
     second Knock Away, the threat list recorded at t+1).
   - Tool change that would lift it: a Horde companion base (an Orc or Troll bot), or the second own Horde character allowed in `party`
     after a Horde lead. A legal in-game second attacker (an Engineer's Mechanical Dragonling, item 4396, needs Engineering 200) was
     considered and not built. Its threat entry is a pet, not the player-to-player pair that MA9 reads, and it adds a craft skill to the
     seat.
2. **MA7's premise: one `.gps` read, "far" at 15 yd from Magni's spawn.** Accepted, and moved after the landing (F4).
   - The Charge's 8 yd minimum is combat distance (`Spell::CheckRange` uses `GetCombatDistance`). Magni's and Orko's bounding radii make
     that about 15 yd centre to centre.
   - Knock Away pushes about 9-10 yd from melee, so the landing is about 13-14 yd. MA7 will often be not applicable; that is lab point 4.3.
3. **MA10 as a forbid at b1+4.5..b1+10.** Accepted. The window stays inside Pair (pe is at a+47.5, b1 at most a+36). The `when` is dropped (F5).
4. **The Clean hop at (-4870, -950, 501.44).** Accepted.
   - It is 76 yd west of the fight spot. The floor table puts the hall floor at 501.44, with the next surface 60 yd above it (835 is the
     city's roof shell, 397 is the deep below). So it is open floor inside the city, not in a wall.
   - The nearest spawn is guard 1750 at 13.4 yd. Orko hops under `.gm on` and stays GM to the card's end, so nothing pulls him.
5. **The six guards by `.damage 6000` in Setup.** Accepted.
   - 6000 is over the guard's 5737 health. The pick skips corpses, so each living guard dies.
   - The premise counts six "Ironforge Guard dies" lines (with "is slain" accepted too). That is the 1.12 death string, as in the Thunder
     Bluff card.
   - Every other NPC near Magni was checked:
     - Royal Historian Archesonus (7.4 yd) and Barin Redstone (7.7 yd) carry NO_AGGRO (flags_extra 2), and `CanAssistTo` is false for them.
     - Ryedol (61051, level 30, 33 yd) has a 5 yd radius against a level 60.
     - The other spawn in the room exists only under its game event (160).
     - The two remaining guards (2085, 2024) are about 36 yd off, outside sight aggro and outside the assist radius.
   - SUMMON_GUARD exists only in CreatureEventAI and ReactorAI. The C++ Magni (ScriptedAI) never calls a guard. The SHEET's MA16 "same on
     both modes" is wrong for C++. MA16 is not covered by any card; this is recorded here only.
6. **Every swing within reach.** Fixed (F6).
7. **Module defects 1, 2, 3 and 11 in prose only.** Accepted.
   - No C++ world has an `expect_fail`.
   - Defect 1's console line ("EnterEvadeIfOutOfCombatArea used for creature entry 2784", every 2.5 s of the fight) is kept out of the
     verdict this way: Alone reads no console, and the later steps read only new texts.
   - Defects 2, 3 and 11 are named in if-myolor's header. Its Switch reads stay true after the module fix.

---

## 3. Checked and sound

- **Coverage.**
  - if-magni-fight judges W2, MA1-MA3, MA5-MA11 and MA14 (recorded).
  - if-hateforge-turnin judges W2, MQ1 and MQ3.
  - if-mekkatorque judges W2, MK1 and MK3.
  - if-myolor judges W2, BS1, BS3, BS4 and BS6.
  - if-krathok judges W2, BS2 and BS3.
  - The E and U rows not covered are named in each header.
  - expect_fail is set only on i3 and w1: fight Alone and Last, Turn-in, Myolor's Hello and Offer, Krathok's Hello. It is never set on a C++ world.
  - There are no `rows:` depends yet; the headers say the rows update joins `depends` when R1 lands.
- **Windows, by hand.**
  - Every window's start and end marks are set in its own step.
  - Every Lua read is closed by its own mark 1 s after its line. Reads printed after a closing mark (the `.quest status` after the reward,
    the Switch's later reads) belong to their own windows.
  - The one chat forbid left is the fight's "Rogo is not on the list" premise, in the `.list threat` window whose reply lines (Orko's
    entry, itself a premise) put chat inside it. MQ3 is now a count (F7) and keeps its `.gps` probe; Errors keeps its probe too.
  - The `wait_for`s wait only for GM replies both modes give (`AIName: `, `X: `) and for Magni's attack start, which both modes produce
    (a hostile at 4 yd). None waits on a module-only line.
  - The fight's long holds run under `{ melee = true }` (Alone between the walk-ins, Pair, Errors). `.god on` is said once in Setup and
    never undone.
  - Lua state outlives the steps: the clock is reset at Alone's start (`trtA = nil`), and its frame is made once.
- **GM and visibility.** Every dialog read and click is made 2 s or more after `.gm off` and `.gm visible on`, so a GM's gossip view
  (which skips conditions) cannot be read. Every hop is made under `.gm on`, including Orko's hop to Magni for the world proof in
  if-krathok.
- **Reads.**
  - Quest state is read with `.quest status <id>`; the format "Quest ID: N - [STATE] - Rewarded: X" was checked at `Commands.cpp:4276`.
  - `GetGossipActiveQuests` / `GetGossipAvailableQuests` are halved (2 values per quest).
  - The `.setskill` error and set lines are premises. The say text, the window texts and the option title are unverified until a first run.
- **Spots, in 3D, against hostiles.**
  - One's spots (Magni's dais, the Great Forge at Myolor and Ironus, Mekkatorque's spot) have no hostile spawn within 30-50 yd; every NPC
    there is Ironforge or Gnomeregan, friendly to the Alliance.
  - Orko's spot at Krathok is in Orgrimmar, friendly.
  - Orko's fight spot is covered in section 2, point 5. Orko is never GM-off anywhere but the dais.
  - Myolor's walk (15.8 yd on the forge floor to Ironus and back) crosses no hostile.
- **Lead faction and Setup.**
  - Each header has a "Lead faction" line that matches its content: Orko for the attack on the Alliance's king and for Orgrimmar's
    Krathok; One for the Alliance quest, Gnomeregan's Mekkatorque and Ironforge's Myolor.
  - Setup is the shortest legal way: `.go creature` hops (no game_tele names these spots), the same-level read, W2 on Magni (the subjects
    with no `GetAI` share their class on both worlds) and the quest and skill premises.
  - The judged parts are a player's: the clicks, the selects, the reward, the walk, the pull and the swings. GM is used only for the
    reads, the FALLBACK quest, skill and item moves, the guard clear, the killing blow and the respawn.

---

## 4. Left open for the first runs

1. **The clock (F2).** Read `if clock armed` and the `if stamp <s>` age (expected under 3 s, not "late"). Check that k falls before the
   first `spell 20686 by 2784`.
2. **The knockback stops (F3).** No "swing refused" line in Alone, Pair or Last. Check the `melee: off` lines at k and at a+38.5.
3. **MA1 by sight.** The first attack start falls in g+2..g+4 before Orko's first swing; if it comes only after the swing, MA1 is red
   and Magni does not pull by sight.
4. **MA7.** The `if far=` read and its distance. With a landing of about 13-14 yd, MA7 may stay not applicable. If it never applies,
   the next step is a walk out after the knockback, not a lower threshold.
5. **benilla's texts, unverified:** Magni's say (66155) and its speaker form, the window texts of Mekkatorque (60002), Myolor (3937)
   and Krathok (3953), the armorsmith option's title, and Magni's hits in the combat log ("hits you" / "crits you").
6. **SHEET lab point 1.** Pair is judged only once a lab puts a second Horde attacker in the group by hand.
7. **The Errors / Last timing.** Errors stops the swing at about a+55. The third Knock Away is due at a+59..a+62.

---

## 5. Running split

As the SHEET says: across worlds every card runs in parallel. Within one world, if-magni-fight runs while no other card stands at Magni
(the fight, the clear and the guard call reach the whole Royal Quarter; the guards come back after 300 s). if-hateforge-turnin never
runs with `hq-hargesh` on one world (both move 40489 on One). if-mekkatorque, if-myolor and if-krathok read Magni under GM only, so they
run together and with if-hateforge-turnin. Times: about 3.5 min, 1 min, 40 s, 2 min and 40 s.

## Round 2

Round 1: if-myolor's Prepare could not be judged on both modes, and if-magni-fight was red on both. The other three cards were green and their card.toml files are unchanged (the fight's new Lua lives in its own `LUA_FIGHT`, loaded by its Setup only).

- **if-myolor, a card defect.** 5284 asks for four item kinds (3853 x4, 3855 x4, 7941 x2, 7945 x2). The card added one kind only, and an earlier run's leftovers stayed in the bags. Now the bags are read and emptied of the four kinds first, all four are added, and an "if items" premise reads them before the accept.
- **if-magni-fight, card defects (three).**
  - The clear picked by name from the fight spot. It hit the first guard's corpse again and left the other guards alive. Now each of the 14 units (ten Ironforge Guards, Archesonus, Barin, Deliana, Ryedol) gets its own `.go creature` hop, the pick, `.damage 6000` and a dead read. The nobles are cleared because each of them summons a guard on sight.
  - MA7's premise measured Orko's distance from Magni's spawn, not from Magni. Now the client watches the distance to Magni himself, each frame, from k to a+23.3.
  - Last's `.damage` started Orko's swing (`Unit.cpp:926-931`). A ready swing timer hit in the same update and killed Magni at 1 health, before Lay on Hands. Now the blow goes out the moment one of Orko's swings lands.
- **Not a defect.** Magni's own guard call (SUMMON_GUARD in his flags_extra, `Creature.cpp:3558-3559`) brings one summoned guard at the pull, in both modes. That guard fights Orko and stays off Magni's threat list.
- **Rerun.**
  - if-myolor: both modes.
  - if-magni-fight: both modes, each run alone on its world. The clear keeps the guards dead for 300 s, Archesonus and Barin for 430 s, Ryedol for 300 s, and Deliana for 25000 s.
