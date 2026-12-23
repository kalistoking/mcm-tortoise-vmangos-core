# Nerubian Overseer card review (tc/no-cards from 65b35ab34), 2026-11-18

Scope: the one card `test-cases/Nerubian-Overseer/no_cards.py` builds, no-overseer (Setup, Fight, Kill, Dies, Restore). One
(Alliance) plays it alone against the world boss 16184 (guid 54112) in the Eastern Plaguelands.

The card was checked against:
- SHEET.md (the W / F / K / B rows, the D table, the module defects of 8.2, R1, DECISIONS 1-10);
- the module on fork/1181dev (`modules/mod-wboss-nerubian-overseer/src/boss_nerubian_overseer.cpp`, "bno" below) and the core it
  calls: `Unit.cpp` (`DoKillUnit`, `DealDamage` and the invincibility threshold, `GetFarthestVictimInRange`, `IsImmuneToDamage`),
  `Object.cpp` (`GetDistance`), `Creature.cpp` (`Respawn`, `SaveRespawnTime`, `SetRespawnDelay`), `World.cpp` (the content phase);
- the spell rows of 29484, 24840, 25053, 24111, 20603 and 28407, the world rows of 16184 and 51539, the boss's 150 waypoints and the
  104 spawns of its stretch, from the fork's `sql/` files;
- the `mangos_string` format rows the card reads (539, 542, 582, 1504, 1505) and `mangosd.conf.dist`;
- the runner (`timeline.rs` melee hold, `wire.rs` line formats, `judge.rs` expected fails, `report.rs` exit codes, `card.rs`) and
  `test-cases/README.md`.

There was no DB access, no lab run and no sub-agent. The fixes are in the generator only, and the card was regenerated from it.
The SHEET was not edited; its corrections are listed at the end.

Tool checks, after the fixes:
- `no_cards.py`, then `no_cards.py --check`: up to date, 1 card. The generator and the card are LF only.
- `lint-cards test-cases/Nerubian-Overseer`: 1 card, 1 clean, 0 errors (lua-syntax 0; teleport-floor: the hops follow a walking
  boss and the stand's `.go xyz` is built at run time, so no point is checked).
- `play --dry` (dist 0.2.1-667b0e00d-b383b27b03): "ok: the card resolves and is self-contained".

| card | as built | after the fixes |
|---|---|---|
| no-overseer | NO-GO: the Pull forbid matched One's own swing (Fight red on every world); the stand pulled crypt creatures for most of the boss's loop; the boss could pull One before the Fight's mark | **GO** |

## Findings and fixes

1. **The Pull forbid matched One's own swing.** `forbid "attack start by"` in a..a+62 left out only the boss's and the Nerublings'
   lines. The wire writes One's own auto-attack as `attack start by player on 16184 [..]` (`wire.rs`: the attacker is `player` for
   the lead), and One swings in every run, so the Fight step was red on both modes. Fix: `"attack start by player"` joins
   `without` (it also covers `player-<n>`, which cannot occur with One alone).

2. **The stand pulled crypt creatures.** `trtstand` took the path point 34-46 yd from the boss with the widest berth of every
   spawn, but it had no floor. It also counted neutral spawns, and it gave every spawn the same weight whatever its level or wander.
   An offline replay of `trtstand` over the 150 path points found that for 111 boss spots the stand or its way came within 15 yd
   of a crypt spawn. The median berth was 10.4 yd. A spawn pulls a level 60 inside its wander radius plus about
   20 yd + level - 60, which is 13-18 yd for these level 53-58 creatures. The boss's own path runs 0-5 yd from many of them.
   Fix:
   - `MOBS` is now the 87 hostile spawns (factions 21 and 14) as (x, y, reach), with reach = wander + aggro radius.
   - `trtclr` is the distance less the reach.
   - `trtstand` takes the least clearance over the stand, four points of the straight way, the boss's spot and the boss's next
     70 yd of path. The boss walks on for about 12 s before `.gm off` and while One runs in, up to about 55 yd, and the pull and
     the fight happen there.
   - `trtstand` takes the widest stand, and only if its clearance is 3 yd or more.
   - A seek loop (`trtseek`: hop, pick, `.gps`, stand; a round of about 4 s) repeats until such a stand exists, at most
     520 s. That is one loop of the path: 1135 yd at speed_walk 1, about 454 s, plus a margin.
   - A new Setup premise `no stand=ok` turns a run that never finds a clear stand into cannot judge, not red.
   - The Setup timeout is now 670 and the card's estimate 520 (card timeout 830).
   
   A line-by-line Python port of the new Lua over every path point accepts the boss at points 66-76 (the spur at x 3024-3052,
   y -2765..-2816): clearance 3.5 yd, stands 36-46 yd off, about 30 s of every loop. The neutral Plagued Swine (faction 7) near
   the spur pull nobody.

3. **The boss could pull One before the Fight's mark.** The old Setup hopped to the stand and then spent about 20 s on the
   `.unaura`s, the aura read, the pool and `.gm off`. In that time the boss walks about 50 yd, so on a stand ahead of it on its
   path it reached its 23 yd aggro range while One was already GM off. Its `attack start` then came before `s1`, the Fight's
   `wait_for ... after = "s1"` missed it, and F15 and every window anchored on it were lost. Fix: the pool and aura work comes
   before the seek loop, the stand hop is the Setup's last act, and `.gm off` / `.gm visible on` open the Fight (after `s1`; other
   cards switch GM inside a judged step too). The wait for the attack line is still 40 s: from a stand behind a walking-away boss
   One closes at about 4.5 yd/s.

4. **The Shadow Shock count counted every target.** 20603 is a 20 yd area (implicit targets 22/15, radius index 9). The wire
   writes one `spell` line per target, so any second unit in reach would push the 4-6 count over 6. Fix: the count reads
   `spell 20603 by 16184 hit on player` or `... miss on player`. The anchor clause (the next shock 7-13.5 s after the first) is
   unchanged; lines of one cast share their time.

5. **The "RUN WITH ... alone" line was not justified.** The card changes no world-wide state: no event clock, overlay, game time,
   restart or module switch. What it uses is a unique boss. Fix: the header is now a NOT WITH line: not with a second run of
   this card on the same world, nor with any card that fights guid 54112 (none exists). This matches SHEET section 5.

6. **Prose.**
   - The loop length "about 800 yd" is now 1135 yd.
   - "99 other spawns" is now 87 hostile ones, because the 99 included the neutral swine, grub and cubs.
   - The setup and estimate texts name the wait for the clear stretch: about 4 to 11 min.

## Accepted as built

- **Deviation 1, Pull and Fight in one step.** Accepted. Every timed window is `anchor_on` the boss's attack line, and the
  runner cuts a window at its own step's end, so the anchor must sit in the same step as the windows.
- **Deviation 2, Dies its own step.** Accepted. The "dies" count is the same on both modes, so it must not hide inside the Kill
  step's `expect_fail`.
- **Deviation 3, no `.god off`.** Accepted. The lint refuses it outside a card whose subject is One's death, and god mode is what
  makes the explosion's kill readable as a fall to 1 hp.
- **Deviation 4, the a+30.5 and a+32 aura reads merged at about a+32.** Accepted. One `.list auras` read takes about 3 s.
  24840 is a persistent area aura of 10 s at the boss (target 18, radius index 13), and 24111 lasts 30 s, so both are on at a+32.
- **Deviation 5, the second Shadow Shock anchored on the first, with a 4-6 count.** Accepted.
  - The first shock is at a+15, the next 8-12 s later: the window a+22..a+28.5 holds it.
  - In a+14..a+62 the casts fall between 15/27/39/51 (four) and 15/23/31/39/47/55 (six).
- **Defect 2, the explode-timer drift.** No step meets it with One alone, so there are no module-fix steps.
  - The drift needs a kept web target that misses its explosion.
  - `WebExplode_Timer` counts only while `webTarget` is set, and `WebExplosion()` clears it.
  - One is never immune: `IsImmuneToDamage` reads `m_spellImmune`, and god mode is the invincibility hp threshold, not an
    immunity.
  - One never dies: the threshold leaves 1 hp, even through `DoKillUnit`.
  - The web is still on at every check: 29484 lasts 10 s, with no interrupt flags and no mechanic, and the checks come at +9 s
    and +8 s.
  - A target out of the 45 yd range is never kept: `GetFarthestVictimInRange` returns null.
  - The one way to meet it is an immunity at the spray, such as Divine Shield (F6 / F14). Those rows are U by DECISIONS 6 and
    off the card's path.
- **Web range in melee.** `GetFarthestVictimInRange` needs `GetDistance > 0`, which is the centre distance less both bounding
  radii (4.4 + 0.306). The melee hold stands One about 5.9 yd from the centre, where `GetDistance` is about 1.2, so the web
  lands. Only a stand 4.4-4.7 yd from the centre would give 0 (no web; F4 red on both worlds). The hold's band starts at 4.4
  yd, so this is possible but unlikely; see the notes.
- **Windows.**
  - Every `after` / `before` pair has both marks in its own step: v0, ni0, ai, a0, hp0, sk, p1 (Setup); a, a7, a18, a22, r27,
    r31, a31, a46, r50, r54 (Fight); d, n1 (Kill); dk (Dies); nk, nl, rs, ba, hr, ar (Restore).
  - The reads are inside their marks, and the generator puts a 1 s margin before a Lua end mark.
  - Every chat forbid (`id: N` on `.list auras`) has an `aura_premise` that needs the reply's `Target unit has` line in the
    same window.
  - The one `wait_for` is the boss's attack line, which both modes produce (the default AI attacks).
- **Timers against bno.**
  - spit 5 / +30;
  - shock 15 / +8-12;
  - spray 20 / +24;
  - explosion 9 s after the first spray and 8 s after the second (a+29, a+52);
  - poison 30 / +30;
  - the volley at death, within 2 s of `.die`;
  - the respawn delay `urand(120 h, 168 h)`, read as `SpawnTime: Full:5d/6d/7d` (string 582; secsToTimeString short form).
  
  The Kill comes at about a+64, before the third spray (a+68).
- **Nerublings.**
  - Four per explosion are summoned at One's spot. Their target is the nearest victim within 30 yd: One.
  - The Restore picks them by exact name and kills them by `.die`.
  - A wave's `seen` / `attack start` lines are counted per unit and per caster.
- **The Restore.**
  - `.respawn` on the corpse runs `Respawn()`, which clears the saved `creature_respawn` row and brings the boss back at the
    next tick.
  - The 5-7 day `m_respawnDelay` stays on the live object until the grid reloads or the world restarts. Only the boss's next
    natural death meets it, and the next run of this card sets it again with its own kill. No other card touches 54112.
- **The content gate** (`GetContentPhase() < CONTENT_PHASE_2`) cannot fire on a lab world. `mangosd.conf.dist` has
  `Progression.ContentPhase = 3` and the default is phase 4. A world set to 0 would remove the boss before the Setup's premise,
  so the run would be cannot judge, not red.
- **Rows** (i3 / w1, the module not loaded).
  - `expect_fail` = Fight and Kill is right, and complete.
  - Setup is green: the AI premise lists the rows classes, and `boss_nerubian_overseerAI` does not match a 1505 line that ends
    in the script name.
  - Dies reads the same on both modes.
  - The Restore passes: no Nerublings exist (`no nl none`), `.respawn` works, and the auras and pool are One's own.
  - K2 reads `Full:1h26m31s` on rows (the spawn's 5191 s): expected red.
  - The judge marks only Failed steps as expected. An expect_fail step that falls to cannot judge is reported as such and does
    not change exit code 0 / 5.
  - Only a failed control step (Setup) stops the judging. Fight and Kill run to their end on rows.
- **Lessons.**
  - Every GM read selects first: `TargetUnit('player')` before `.list auras`, `.unaura` and `.modify hp`; the boss by exact
    name before `.npc info`, `.npc aiinfo` and `.gps`.
  - TargetByName with exact match keeps "Nerubling" and "Nerubian Overseer" apart.
  - Death is `UnitHealth <= 0`.
  - The melee hold is set after a pick and is held through every long `hold_until`.
  - The swing starts only within reach.

## Notes (no fix in the card)

- **An aborted run after the kill** leaves the boss dead and saved for 5-7 days. The Setup's fallback respawns only a corpse it
  can see. World-boss corpses decay after `Corpse.Decay.WORLDBOSS` (3600 s), so after an hour the Setup's premise turns the
  run into cannot judge. The repair is a `.respawn` with no selection at the boss's spawn, or a restart.
- **The `seen 51539` count of the second wave** may also count repeated `seen` lines of the first four, if the wire repeats them.
  That is weaker, but it cannot turn red falsely. The `attack start` count of the second wave carries the check.
- The client texts (the "explodes" boss emote and the "dies" line) are benilla's and unverified until a first run records them.
- The web-range band above, 4.4-4.7 yd from the centre, would show as F4 red on both worlds with no web line at all.

## SHEET corrections (not applied)

- Section 2: the boss's loop is 1135 yd (150 points, about 454 s at speed_walk 1), not about 800 yd.
- Open check 6: the stretch holds 87 hostile spawns (levels 53-58), plus neutral swine, a grub, cubs and two friendly NPCs.
- 5.1: the stand is no longer "40 yd off on the open side". The Setup waits for the boss's clear stretch, points 66-76.

## Round 1 fixes

Evidence: C++ runs w2-20261121-093344 and w2-20261121-094301, rows runs w1-20261121-093400, w1-20261121-094317 and i3-20261121-093422 (the module and the rows were right; the card was wrong).

- **The Lua clock** (F4, F8, F9, F11 red). The Fight stamped `trtA` in a lua action after the wire `wait_for`; the runner saw the attack line late (`no a stamped` 3.3 s after the line in w2-20261121-093344), so every read ran 3-4 s late.
  Now the watcher frame also registers PLAYER_REGEN_DISABLED and the first fire after the Fight arms `trtArm` sets `trtA`. One enters combat in the same call as the boss's attack start (`AggressorAI` / `CreatureEventAI`: `Attack`, then `SetInCombatWith`), so it is the attack's own update; the pull forbid keeps every other creature off him. The wire wait stays the gate; if `trtA` is still nil after it, the old stamp is taken and logs `no a late`, which a forbid makes red.
- **F12.** The Nerublings never log `attack start by 51539 on player` (they open with spell 28776). Each logs `target 51539 -> player [<guid> -> 0x3f]` at its creation, at a+29.0 and a+52.0 on w2 and a+29.0 and a+52.1 on w1. F12 counts that line per caster, at least 4 in a+28..a+31.5 and in a+51..a+54.5.
- **The Restore read.** The `.respawn` works, but the boss returns at its spawn, about 370 yd from the fight and out of sight, so the read found the old dead unit (`no unit=dead`). After the `.respawn` One goes to the boss (`.go creature 54112`, a FALLBACK), waits 3 s for the visibility pass, then picks and reads, all inside the Restore step.
- **The facing.** `swing refused: facing` (w2-20261121-093344, 09:37:12): the swing started before One faced the boss. Now: pick, hold melee, face, wait 1 s, then the swing (0.5 s after each later read); `trtback` only reports the boss picked and in reach.
- The rows `expect_fail` on Fight and Kill stays until a green rows run.
