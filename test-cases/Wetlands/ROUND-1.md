# Wetlands, round 1: the reds and their causes

Round 1 ran every card once per mode on 2026-11-14: C++ on w2, rows on i3.

## wl-diplomat

### C++ (w2-20261114-180101)

**Fight, FT7 (`gone 4971` in b..fe): red.**

- **Cause:** the window closed too early. It ended 1.5 s after 1743, but the friend's unsummon (2 s after the surrender) reaches the client 2 s after the line.
  - Deciding lines: mark fe at 18:02:38.450, wire `18:02:38.517 gone 4971`.
  - The rows run shows the same gap: 1743 at 19:12:15.02, `gone 4971` at 19:12:17.036.
- **Class:** card.
- **Fix:** fe now comes 4 s after 1743, not 1.5 s. The quote cites the run.

**Beaten, FT8 (`gone 4962` and `seen 4962` in t2..bz): red.**

- **Cause:** One's client keeps Tapoke's object over the 1 s despawn and the 2 s respawn, so no destroy and no create reach the wire. The wire shows only:
  - `18:02:46.668 move 4962 run to -3808.8 -825.6 ... 8 pts 2688 ms`;
  - `18:02:47.651 move 4962 stop at -3800.8 -834.5`: the run is cut by the despawn;
  - `18:02:49.100 hp+ 4962 1407/1407 (+1167)`: the respawn's full health.

  The SHEET assumed a destroy and a create.
- **Class:** card (the SHEET's assumption).
- **Fix:** FT8 is now judged by his health, which the client samples (`trthp`). It must rise by 50 points of its maximum or more in one sample, between 1 s before and 8 s after the credit was seen (`wl blink=jump`).
  - Only a respawn does that: JUST_ALIVED sets full health, while regeneration gives at most a third per 2 s tick.
  - Home's place read stays. The SHEET's FT8 row and its section 5 text are fixed.
- **No further red on C++.**

### Rows (i3-20261114-190911)

**Fight, FT6 (`wl say5828=ok`): red.** (FT7 `gone 4971` was red too, but only because the mark b came 60 s late, after `19:12:17.036 gone 4971`: the card fault below; with the Fight ending at the surrender it falls inside b..fe.)

- **Cause:** the surrender script never reaches the friend. Evidence:
  - The surrender fires at 20 %: `19:12:12.838 hp- 4962 281/1407`, then `19:12:13.089 attack stop by 4962 on player`, then 1743 and 1744 at +2 s and +6 s.
  - But the friend keeps fighting (`19:12:14.668 start 15582 by 4971 at player`) until `19:12:15.025 attack stop by 4971`, and he never says 5828.
  - 1150011's steps p0 to p3 (`COMBAT_STOP`, `REMOVE_AURA`, `MODIFY_FLAGS`, `TALK 5828`) target `TARGET_T_NEAREST_CREATURE_WITH_ENTRY` 4971 within 30 yd. That target type goes through `FindNearestCreature`, which visits only the `GridTypeMapContainer` (`Object.cpp:2739-2755`).
  - The friend is a guardian summoned by 12724 (guid 0xF140...). Guardians live in the world container (`GridDefines.h:63-64`: "Creature/*pets*/" versus "Creature/*except pets*/"). So the search finds nothing, and flags 18 skip the steps silently. Step 11 (the friend's turn, START_SCRIPT_FOR_ALL on 4971) is likely lost the same way.
  - The C++ uses `FindGuardianWithEntry`.
- **Class:** rows.
- **Cheapest fix:** either of these:
  - a core target type, or a change to the nearest-creature search, that also visits world objects (pets and guardians);
  - a package delta that moves the friend's part into his own `creature_ai_events`. 1150035 already runs on him, so an event there can fire on his owner's surrender.
- **Bridge:** no expect_fail added. The clause stays red on rows until the fix.

**Beaten, Home and Chain: red, or could not be judged.**

- **Cause:** the card. It waited 60 s for 5828 alone, so it missed the surrender it had seen. Its fallback `.damage 2000` then killed Tapoke, who was mortal again 12 s after the surrender:
  - `19:12:54.958 melee by player on 4962 2000`;
  - `hp- 4962 0/1407`;
  - then `wl alive=no`, `Faction: 123.`, `npcFlags: 0.`, `nothing to do: no service on creature 10873 (step Chain, line 402)`.

  The death also left the world dirty for wl-diplomat-escape.
- **Class:** card.
- **Fix:**
  - The Fight now ends at the surrender: the line 5828, or the client's first tick that finds Tapoke alive and no longer attackable (faction 35) after One's blows (`trtsur`).
  - `.damage 2000` fires only when neither came in 60 s.
  - Beaten's premise and its clock take the earlier of the two (`trtsurat`).
  - FT6 (5828) is still judged in the Fight.

**Rows divergence seen, not judged by a clause before this round:** after the surrender the rows regenerate Tapoke to full in 5.5 s (`19:12:14.635 hp+ 4962 750/1407 (+469)` ... `19:12:18.647 hp+ 4962 1407/1407`). On C++ his health stays at 240 until the blink.

- The C++ zeroes the blow in `DamageTaken`. `DealDamage` then takes the zero blow as absorbed and puts him back in combat (`SetInCombatWithAggressor`, the `!damage` branch), after the module's `CombatStop`. So he does not regenerate.
- The new FT8 clause needs his health low at the blink, so on rows it shows this divergence as a red.
- **Cheapest fix:** in the package, keep him from regenerating between the surrender and the blink. One option is to leave him in combat with the starter, as the C++ does; another is to set the health back with the despawn's respawn.

## wl-diplomat-escape

**C++ (w2-20261114-180412): green.**

**Rows (i3-20261114-191513), Setup: premises unmet (`wl unit=ok idle`, `wl rest=ok`).**

- **Cause:** wl-diplomat's fallback killed Tapoke at 19:12:54.958. His 300 s respawn came at `19:17:54.067 seen 4962 hp 1407/1407`, while this card's Setup ran earlier: `19:17:22.356 seen 4962 hp 0/1407` (his corpse), `19:17:32.127 gone 4962`, `wl unit=wrong nil`, `wl rest=off r=10.4`. The rest of the card ran once he was back (Run green).
- **Class:** world (a leftover of the card before), caused by the wl-diplomat card fault above.
- **Fix:**
  - wl-diplomat no longer kills him after a surrender.
  - The common Setup now resets him itself, which is fair: before the premises it picks Tapoke by name, and if he is dead or not there it sends `.respawn`. That command acts on the selected corpse, and with no selection on the dead around the player (`Commands.cpp` HandleRespawnCommand). The fallback is named and recorded.
  - A Tapoke who is alive but away (an escort not over) is left to the premises.
- **Gate (expect_fail on rows):** Mikhail's gossip gate is not copied by the rows (D8), and a core spec is pending. Unchanged.

## Ready for round 2

- wl-diplomat: ready, both modes. Expected on rows:
  - FT6 stays red (the friend is not reached), and FT8 shows the regeneration;
  - the rest should be green, including the credit, the blink, the flags and the chain.
- wl-diplomat-escape: ready, both modes. Gate stays expected red on rows.
- **Order and spacing:** run wl-diplomat before wl-diplomat-escape on one world, never at the same time (both use Tapoke and Mikhail). After the escape, Tapoke is away for 300 s; the card waits for that itself. If wl-diplomat ever ends with its fallback kill again, the next card's Setup now respawns him.
