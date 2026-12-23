# Azshara (map 1, zone 16): the audit sheet

Opus 5.5, 2026-11-02 (board AZ1, EPIC10.27). Same structure as `test-cases/Hateforge-Quarry/SHEET.md` and
`test-cases/Stormwrought-Ruins/SHEET.md`. the owner’s rule of 2026-11-02: a zone is done like a dungeon, by its module and not by
the flat cards. Row ids (SP7, LO3, MW9 ...) are cited in the quotes of the cards to be generated; D-numbers are the parity
differences of section 1.8. It covers the whole module: the Spitelash naga's Polymorph tail for "Fragmented Magic" (seven entries),
Loramus Thalipedes' gossip for "The Demon Hunter" and "Loramus", and Maws, the boss the Arcanite Buoy calls out of the maelstrom for
"The Wrath of Neptulon"; with them the base data those three lean on (quests, the summon event, the focus object, the clone).

**Count:** 51 mechanic rows: M 41, E 4, U 6 (33 M read by a card). **Cards: 4** (az-spitelash, az-loramus, az-maws, az-maws-reset),
none built. **Rows:** the Spitelash tail rows **exist** (d6 `20261020210000_world.sql`, d6 line only, not on fork/1181dev); the rows
for Loramus and Maws **do not exist and are still to be written** (1.8, D7 and D8): on a rows world today Loramus offers neither of
his two options (quests 2744 and 3141 cannot be completed) and Maws is a plain melee mob that stands where he was summoned.

Research only, no run, no MySQL. Live-only facts are open SELECTs in section 6 (literal, for the lab). Sources:

- **C++** = `modules/mod-zone-azshara/` (this worktree, tc/az-sheet off fork tc/cards-new-way 844c5ed8f; the module tree is identical
  to fork/1181dev 85921a006, `git diff` empty): `az` = `src/azshara.cpp` (363 lines: `mobs_spitelashesAI` `az:41-113`, Loramus'
  gossip `az:119-169`, `mob_mawsAI` `az:171-340`, `AddSC_azshara` `az:342-361`); `ldr` = `src/mod_zone_azshara_loader.cpp` (22 lines,
  conf `mod-zone-azshara.Enable`, default 1 (`conf/mod-zone-azshara.conf.dist:12`); startup line "[mod-zone-azshara] Azshara's
  scripts registered from the module" (`ldr:21`) or "[mod-zone-azshara] disabled by mod-zone-azshara.Enable -- no script registered"
  (`ldr:17`)). Three names: `mobs_spitelashes`, `npc_loramus_thalipedes` (gossip hooks only, no AI), `mob_maws`. The module's README:
  copied out of the core's `src/scripts/world/azshara.cpp` by trt `scripts/split_modules.py`. 385 lines of C++ in all.
- **rows** = d6 15c05c6ce (read with `git show`, never checked out), `tail` = `sql/database_updates/world/20261020210000_world.sql`
  (109 lines): conditions 9026802 (type 9: quest 9364 taken, not complete), 9026803 (type 31: field 46 has no `UNIT_FLAG_CONFUSED`,
  flags 1), 9026804 = AND(1000, 9026803) (`tail:41-43`); 28 EventAI rules 9026120-9026147, event 8 (hit by spell), 7 entries x 4
  Polymorph ranks, inverse phase mask 2, flags 1, condition 9026802 (`tail:50-77`); one action script 9026120 (`tail:84-86`: CAST
  29124 on itself, `data_flags` 4; SET_PHASE 1; START_SCRIPT 9026802); generic scripts 9026802 (`tail:93-99`: at delay 5 CAST 28406
  under 9026804, CAST 6924 under 1000, two TEMP_SUMMON 16479 (12000 ms, type 1, position 9, x 8, child 9026806), START_SCRIPT
  9026803 / 9026804 / 9026805 at 25 % each, DESPAWN 1 ms; at delay 6 SET_PHASE 0), 9026803-9026805 (`tail:100-105`, the 3rd-5th
  clone), 9026806 (`tail:106-107`: SET_HOME_POSITION, SET_DEFAULT_MOVEMENT random 55 yd); `ai_name` EventAI on the seven entries where
  '' (`tail:109`). Its header asks a 1181dev core from 90211cdb and a restart. `doc` = `docs/azshara-tail-rows.md` (107 lines, the
  design and its accepted deviations, `doc §1`-`§8`). **No rows exist for 7783 or 15571** on either line (`git grep 7783\|15571
  15c05c6ce -- sql/` finds only the base). fork/1181dev carries only the spell-hit census (`20261020143700`, `20261020150500`, which
  holds Azshara back, `docs/spellhit-census-card14.md` H22). Not this module: the Madness Trigger 987800's rows live in
  `sql/d6/zulgurub_as_rows.sql:84`, `:387-390` (rules 3099001-3099004) with `zulgurub_restore.sql:28`.
- **Core** (this worktree): `CreatureAISelector.cpp:37-87` (a script found by name first, then `ai_name`, then the permit check:
  Loramus' script has no `GetAI`, so both worlds give him the core's default AI), `CreatureAI.cpp:50-80` (`CanCastSpell`: a
  non-triggered cast fails on `UNIT_STAT_CAN_NOT_REACT_OR_LOST_CONTROL`, a sheep), `CreatureAI.cpp:127` (`DoCastSpellIfCan`),
  `ScriptedAI.cpp:88-106` (`EnterEvadeMode`: auras at reset, threat, combat, home, loot recipient, spell list, `Reset()`),
  `Unit.cpp:8147` (`SelectHostileTarget` -> `OnLeaveCombat` -> `AI()->EnterEvadeMode()`, `Creature.cpp:3352-3364`),
  `CreatureEventAI.h:39-76` (event 8 HIT_BY_SPELL, 29 MOVEMENT_INFORM, 37 DAMAGE_TAKEN: what a Maws rows writer has),
  `World.cpp:2999` (`SendWorldText(int32)`: a `mangos_string` to every player of the server), `World.cpp:2966`
  (`SendWorldBroadcastText`, TALK chat type 8 `CHAT_TYPE_WORLD_TEXT`, `Creature.h:130`), `Player.cpp:14387` (`GetGossipTextId`:
  `npc_gossip` by guid, else the default), `Player.cpp:14217-14260` (`SendPreparedGossip`: the same pick for gossip menu 0),
  `Commands.cpp:10719-10728` (`.npc aiinfo`).
- **Same on both sides** (`sql/base`, this worktree, and the same on the d6 line): `creature_template` (`tw_world_creature_template.sql`;
  re-inserted with other stats by `20260510092659_world.sql:6894-6898`, `:7559`, `:7628-7629`, `:10817`: `ai_name` '' and the same
  `script_name` everywhere), `creature` (`tw_world_creature.sql`: 277 Spitelash spawns on map 1, respawn 333 s; Loramus guid 35865;
  no Maws spawn), `npc_gossip` (35865, 1796), `npc_text` 1796 / 1813-1817 (broadcast 4229 / 4246, 4248, 4250, 4253, 4255),
  `mangos_string` and `broadcast_text` 11160, `quest_template` 2744, 3141, 9362, 9364, 8729 and their relations, `event_scripts`
  9542, `gameobject` 99900 (template 300057 "Swirling Maelstrom", focus 1349), the seven "Troll Hero Lightning" 180252 (guids
  397023-397029), `item_template` 21136 / 21137, `spell_template` (118, 12824-12826, 29124, 28406, 6924, 19812, 25743, 25744, 25783).
- **Old cards** = `Azshara/_trash/z7` (i1, module off) and `Azshara/_trash/z7c` (i2, module on), 174 / 173 lines, generated by trt
  `scripts/azshara_cards.py` (read; section 2).

World convention: ONE card per boss or event, the same file run on a C++ world (i1 / i2 / w2: mod-zone-azshara loaded)
and on a rows world (i3 / w1: the module not loaded, the rows applied). The world picks the mode; the card neither cleans nor switches
it: no `module load/unload`, no clean/restore SQL, no `.reload`, no `[env] d6` pin, no `c` / `i3` twin. The C++ is the reference
unless proven wrong (A16); a red rows run beside a green C++ run is a rows defect (section 8.2). A premise failure is "nelze posoudit",
not red. Every card lists both of its runs (green once on a C++ world and once on a rows world).

**World proof.** One read in every Setup, W2: `.npc aiinfo` at a Spitelash (guid 35324) or at Maws, its `AIName: ` reply waited for.
A C++ world shows the module's class (`mobs_spitelashesAI`, `mob_mawsAI`), a rows world `CreatureEventAI` at a Spitelash and the
core's default class at Maws (no rows yet). Loramus cannot prove the world (his script has gossip hooks and no AI, so both worlds
show the same default class): az-loramus reads W2 at Spitelash 35324 before it hops to him. W3 (the AI name) is recorded in the
same reply. The instance store read of the dungeon sheets does not exist here: Azshara is open world (map 1).

Classes: **M** measurable (wire / chat / combat log / trt.log / Lua / GM read), **E** eyes or an event / a long wait, **U**
unobservable (the reason given). Parity: `=` the same on both worlds, or a D-number. Column "Card": the card that reads the row, or
"none" and why. Column "Rows": the cite, or "**to write**" where no row exists yet.

## 1. Inventory

### 1.1 Units (map 1, `sql/base`)

| Entry | Name | Lvl, hp | Spawn guid (position) | AI on a C++ world | AI on a rows world |
|---|---|---|---|---|---|
| 6190 | Spitelash Warrior | 46-47, 2398-2487 (u0510: 2908-3016), faction 74 | 51 spawns; the cards' 35324 (3555.06 -4724.38 109.43), 35325 (3652.45 -4617.32 109.70), 35326 (3656.37 -4943.18 130.57), 35327 (3377.31 -4745.55 107.16) | `mobs_spitelashesAI` | `CreatureEventAI` (`tail:109`) |
| 6194 | Spitelash Serpent Guard | 48-49 | 75 spawns | the same | the same |
| 6195 | Spitelash Siren | 51-52 | 121 spawns | the same | the same |
| 7885 | Spitelash Battlemaster | 53-54 | 30 spawns (with a `creature_addon` row) | the same | the same |
| 6193, 6196, 7886 | Spitelash Screamer, Myrmidon, Enchantress | 47-55 | no spawn of their own: the second entry (`id2`) of random-entry spawns, 6193 on all 51 of 6190's (the cards' four too: i2 round 1 met 35327 as a Screamer, hp 3125), 6196 on 113 of 6195's, 7886 on the 30 of 7885's (T2, 9.4 R2) | the same | the same |
| 16479 | Polymorph Clone | 10, 39 hp, faction 31, `unit_flags` 8388608 | summoned only (12 s) | core default | core default |
| 7783 | Loramus Thalipedes | 60, 4120 (u0510: 4532), faction 35, `npc_flags` 3, gossip menu 0 | 35865 (3098.16 -6361.30 8.19), respawn 333 s | core default + the module's gossip hooks | core default, the core's gossip |
| 15571 | Maws | 63 elite (rank 3), 1700000, armor 4211, faction 7, scale 8, detection 20, `flags_extra` 2129921, spells 25743 / 19812 / 25744 in the template | summoned only (event 9542, 9000000 ms) at 3561.73 -6647.20 -7.5 o 0.8766 | `mob_mawsAI` | core default (no rows: D8) |
| 987800 | Madness Trigger | 60, faction 35, `flags_extra` 128, `script_name` `npc_brazier` | summoned only (event 9542, at the maelstrom) | mod-zulgurub's `npc_brazier`, not this module | zulgurub as_rows 3099001-3099004 where applied |

The 277 Spitelash spawns: 250 random movement, 18 still, 9 on paths; all respawn 333 s (T3).

### 1.2 Objects, items, events

- GO 99900 (template 300057 "Swirling Maelstrom", type 8, spell focus 1349) at 3512.29 -6618.08 0.01, respawn 180; template 180669 is
  the other focus of the same kind (X1).
- Seven GOs 180252 "Troll Hero Lightning" (type 10), guids 397023-397029, within 10 yd of the maelstrom: the Madness Trigger's
  `npc_brazier` uses 4-12 of them a second and despawns past Var > 24 (`modules/mod-zulgurub/src/zulgurub_brazier_tablets.cpp:15-76`)
  (X2, MW16).
- Item 21136 Arcanite Buoy (the source item of 8729) casts 25783 "Place Arcanite Buoy" (needs focus 1349, cast time index 5, effect
  SEND_EVENT 9542). `event_scripts` 9542: delay 0 TEMP_SUMMON 987800 (9000000 ms) at the maelstrom, delay 7 TEMP_SUMMON 15571 (9000000
  ms) at 3561.73 -6647.2 -7.5 o 0.8766 (MW1). Item 21137 Blue Scepter Shard: Maws' 100 % quest drop for 8729 (Q3).

### 1.3 The way in

Open world, no door, no instance. Spitelash: `.go creature <guid>` and `back_off` 25 yd (the naga aggro at detection range). Loramus:
`.go creature 35865` (faction 35, friendly). Maws: `.go xyz 3512.29 -6618.08 0.01 1` at the maelstrom, then a walk to inside the
focus range; Maws arrives 7 s after the buoy and starts his patrol (MW2) on a 57 yd ring around it.

### 1.4 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the startup line names the module's state | `ldr:17` / `ldr:21` | no line (the module is not loaded) | none: a log read for the lab (6.13) | M | = by design | none |
| W2 | the module at the card's unit | `.npc aiinfo` at 35324: `(...mobs_spitelashesAI) ScriptName: mobs_spitelashes`; at Maws `(...mob_mawsAI)` | `(...CreatureEventAI)` at 35324 (`tail:109`); at Maws the core's default class (**to write**: D8) | `.go creature 35324` / the Maws hop, pick by name, `.npc aiinfo`, `wait_for` the reply 20 s; either class is the premise, the class names the world | M | the reply differs by design | all four |
| W3 | the AI name the same reply records | `AIName:  - ` (base `ai_name` '') unless a world carries `tail:109` | `AIName: EventAI` at the Spitelash; ` - ` at Maws | the same reply, recorded; tells the mode only if 6.1 finds `tail:109` on rows worlds alone | M | = / differs by world (6.1) | all four |

## 1.5 Spitelash naga (6190, 6193, 6194, 6195, 6196, 7885, 7886), "SP"

The tail: a player with quest 9364 incomplete polymorphs a naga with Polymorph (any of four ranks); 5 s later the sheep "explodes"
into 2-5 Polymorph Clones and vanishes; the mage kills 50 clones for 9364.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| SP1 | the gate: a **player** hitter, 9364 incomplete, spell 118 / 12824 / 12825 / 12826 starts the tail | `az:57-63` | `tail:41` (9026802), `tail:50-77` (28 rules) | Tail step: with `.quest add 9364`, Polymorph 35325; the clone lines of SP7 are the proof | M | = | az-spitelash |
| SP2 | without the quest: nothing (an ordinary Polymorph) | `az:61` | condition 9026802 false | No-quest step at 35324: forbid `seen 16479` in p..p+14; `seen 6190` still at p+14 (not gone) | M | = | az-spitelash |
| SP3 | once per life: a second Polymorph in the tail adds no second tail | `az:59` (`!spellhit`) | inverse phase mask 2 after SET_PHASE 1 (`tail:85`) | Twice step at 35326: two Polymorphs 2 s apart; clones `mx 5` in p..p+14, one `gone 6190` | M | = | az-spitelash |
| SP4 | "become a sheep": 29124 cast on itself | `az:65`, refused on a sheep (`CreatureAI.cpp:50-80`) | `tail:84`, refused alike (`doc §5`) | forbid `start 29124 by 6190` in p..p+6 (Tail step): not cast (removed, AZ2 item 2) | M | = (both dead, AZ2 item 2) | az-spitelash |
| SP5 | "summon copies": 28406 at 5 s | `az:85`, refused on a sheep | `tail:93` under 9026804 (not confused), so refused alike (`doc §5`; lab run 253 `i1-20261020-203845` showed 8 clones before 9026804) | forbid `start 28406 by 6190` in p..p+14 (Tail step) | M | = | az-spitelash |
| SP6 | "visual explosion": 6924 at 5 s | `az:86`, refused on a sheep | `tail:94`, refused alike | forbid `start 6924 by 6190` in p..p+14 (cast triggered: no start); expect `spell 6924 by 6190` in p..p+9 (the sheep's explosion shows, AZ2 item 2) | M | = (AZ2 item 2) | az-spitelash |
| SP7 | 2-5 clones of 16479 at about 5 s, within 8 yd, 12 s timed-or-dead | `az:87-98` (`rand()%4+2`, `DoSpawnCreature(16479, 8, TIMED_OR_DEAD, 12000)`) | `tail:95-96` (two), `tail:97` + `tail:100-105` (three more at 25 % each), delay 5 | forbid `seen 16479` in p..p+3; `seen 16479` per_unit `mn 2 mx 5` in p..p+14; `gone 16479` of each by p+30 | M | D1 (timing 4.0-5.0 s), D3 (place) | az-spitelash |
| SP8 | the clones' home (orientation 0) and 55 yd random wander | `az:93-95` | `tail:106-107` (orientation kept, wander from the next movement init, `doc §4`, `§8`) | none: a clone lives 12 s; its motion type is not on the wire and a few steps prove no radius | U | D4 | none |
| SP9 | the naga despawns on the update after the summons: no corpse, no loot, no kill | `az:73-77` (`ForcedDespawn`) | `tail:98` (DESPAWN 1 ms, after the 3rd-5th clones) | `gone 6190` (that guid) in p+4..p+8, `mn 1`; no `hp-` to 0 on it | M | = | az-spitelash |
| SP10 | a sheep killed in the 5 s gives no clones | `UpdateAI` does not run for the dead | condition 1000 on every tail step (`doc` line 40) | Kill step at 35327: Polymorph, gated kill at p+2 (a Warrior or a Screamer, 9.4 R2), premise `hp- 6190|6193 0/`; forbid `seen 16479` in p..p+14 | M | = | az-spitelash |
| SP11 | an evade inside the 5 s cancels the tail | `Reset()` `az:51-55` clears `spellhit` / `morphtimer` | not cancelled (`doc §2`, accepted) | none: a sheep does not evade inside 5 s in play (the caster stands near) | U | D2 | none |
| SP12 | the next life of the naga can be polymorphed again | `Reset()` on respawn | SET_PHASE 0 at delay 6 (`tail:99`) | none: a 333 s respawn wait | E | D6 | none |
| SP13 | melee only (`TODO: add abilities`), no spell list | `az:102-106` | EventAI default melee, `spell_list_id` 0 | none: an ordinary swing proves nothing of the module | M | = | none |
| SP14 | a clone killed counts 1/50 for 9364 | base (`quest_template` 9364: 16479 x 50) | the same | Tail step: One kills one clone (`.damage`), the quest progress line `Polymorph Clone slain: 1/50` | M | = | az-spitelash |
| SP15 | the 2-5 spread, uniform | `az:87-88` (2, 3, 4, 5 each 25 %) | `tail:97`: START_SCRIPT picks one of 9026803 / 9026804 / 9026805 at 25 % each or none (+0..+3, each 25 %) | none: needs many runs | E | = | none |
| SP16 | a non-player caster starts nothing | `az:59` (`TYPEID_PLAYER`) | condition type 9 on a creature invoker fails and logs "bad parameters" (`doc §6`) | none: no creature polymorphs a naga in Azshara | U | D5 | none |
| SP17 | a sheep that broke free before 5 s casts 28406: its own 1+1d4 clones beside the scripted 2-5 (4-10), and turns into a sheep by 28406's trigger | `az:85` with `:91` | the same: 9026804 is true for an unconfused naga (`doc §5`) | Broken step at a fifth Warrior (`pick_alive` near 35324): Polymorph, `.damage 1` at p+1 (`aura- 6190 118`), then forbid `start 28406 by 6190` in p..p+14, `seen 16479` per_unit `mn 2 mx 5` in p..p+14 and `spell 6924 by 6190` `mn 1` in p+3..p+9 (reads AZ2 item 1 fixed) | M | = | az-spitelash |

## 1.6 Loramus Thalipedes (7783), "LO"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| LO1 | the greeting: npc_text 1796 ("Can you see them, mortal? ...", broadcast 4229) with his quest menu | `az:121-122`, `az:130` | the core's gossip: `npc_gossip` 35865 -> 1796 and the quest menu (`Player.cpp:14217-14260`) | Lua `GetGossipText()` starts "Can you see them, mortal?" | M | = | az-loramus |
| LO2 | "Can you help me?" only while 2744 is incomplete | `az:124-125` | **to write** (none) | with `.quest add 2744`: `GetGossipOptions()` holds "Can you help me?" | M | D7 | az-loramus |
| LO3 | choosing it closes the window and completes 2744 | `az:139-142` | **to write** | `SelectGossipOption`; quest log 2744 complete (Lua `GetQuestLogTitle` complete flag 1) | M | D7 | az-loramus |
| LO4 | "Tell me your story" only while 3141 is incomplete | `az:127-128` | **to write** | with `.quest add 3141`: the option shown | M | D7 | az-loramus |
| LO5 | the story: five pages 1813-1817 (broadcast 4246 "In the age of war, Razelikh ...", 4248 "Tragically, it was Thrall's wisdom ...", 4250 "What Sevine, Allistarj, and Grol ...", 4253 "Their minds are now tainted ...", 4255 "Then let us pretend ..."), options "Please continue", "I do not understand", "Indeed", "I will do this with ...", "Yes" | `az:143-162` | **to write** | per page: `GetGossipText()` prefix, the one option's text, select it | M | D7 | az-loramus |
| LO6 | "Yes" closes the window and completes 3141 | `az:163-166` | **to write** | quest log 3141 complete | M | D7 | az-loramus |
| LO7 | without either quest: neither option, only the greeting and the quest menu | `az:124`, `az:127` | the same today (no option at all) | `GetGossipOptions()` empty: the read ends `opts=` and holds no `opts=[` (9.4 R1); `GetGossipText()` as LO1 | M | = | az-loramus |

## 1.7 Maws (15571), "MW"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| MW1 | the buoy at the maelstrom calls him: Madness Trigger at once, Maws at 7 s | base, event 9542 | the same | Setup: use 21136 at the focus (FALLBACK `.cast 25783`); `seen 15571` in u+5..u+12 (premise) | M | = | az-maws, az-maws-reset |
| MW2 | out of combat he patrols 15 points (1 -> 2 ... 14 -> 1), a 57 yd ring | `az:186-206`, `az:212`, `az:227-239`, `az:332` | **to write** (waypoints or MOVEMENT_INFORM rules); today he stands | Patrol step: two `.gps` reads at the selected Maws 15 s apart differ by more than 10 yd | M | D8 | az-maws |
| MW3 | after a reset he walks to the last reached point, not home | `az:236-237`, `az:332` | **to write** | none; seen in round 1 (9.4 R7): after the combat stop he ran to ronde[2] (3569.5 -6601.5) and on round his ring, and nobody re-pulled him (faction 7 does not pull on sight); the walk's target is not asserted | U | D8 | none |
| MW4 | phase one: Rampage 25744 on the victim at a random 20-120 s, re-rolled each time | `az:265-272`, `az:326` | **to write** | none: up to a 120 s wait per cast | E | D8 | none |
| MW5 | Frenzy 19812 on himself at 25 s, then every 25 s | `az:277-283`, `az:328-329` | **to write** | Fight step: `start 19812 by 15571` in a+23..a+28 `mn 1`, again in a+48..a+53 | M | D8 | az-maws |
| MW6 | below 20 % (phase two) the timers drop to 12 s / 15 s, the pending ones clamped | `az:253-263` | **to write** | Phase-two step: after the push to 19 % at h, `start 25744 by 15571` in h..h+13 `mn 1` and `start 19812 by 15571` in h..h+16 `mn 1` | M | D8 | az-maws |
| MW7 | phase two: Rampage every 12 s | `az:256`, `az:272` | **to write** | the second Rampage 11-13 s after the first | M | D8 | az-maws |
| MW8 | phase two: Frenzy every 15 s | `az:257`, `az:280` | **to write** | the second Frenzy 14-16 s after the first | M | D8 | az-maws |
| MW9 | phase two: Dark Water 25743 15 s after entry, then every 15 s (the timer counts only in phase two) | `az:285-294`, `az:330` | **to write** | `start 25743 by 15571` in h+13..h+17 `mn 1`, again 14-16 s later | M | D8 | az-maws |
| MW10 | an idle Maws in combat is set back to chasing | `az:296-297` | **to write** (the EventAI chase is the default) | none: no way to make him idle in combat | U | = expected | none |
| MW11 | anti-kite: 30 s without damage taken, he resets (threat, combat, auras, timers, phase) | `az:245-250`, `az:307-310`, `az:317-333` | **to write** (DAMAGE_TAKEN 37 and an in-combat timer are the tools) | Reset step: One stops all damage at s; `aura- 15571 19812` in s+28..s+34 `mn 1` while Maws lives (Frenzy landed at 25 s); a new `attack start by 15571` within 4 s of the first blow that lands after it (One's swing or the FALLBACK ping, 9.4 R7) | M | D8 | az-maws-reset |
| MW12 | the reset keeps his health (no full heal, no evade home) | `az:317-333` (no `SetHealth`, `MovePoint` not `MoveTargetedHome`) | **to write** | after MW11, on the wire (9.4 R6): a regeneration `hp+ 15571` in stop..stop+4, no `hp+ 15571 1700000/1700000` in stop..stop+1.9; the Lua record prints the percent at the first out-of-combat moment | M | D8 | az-maws-reset |
| MW13 | death: "The beast returns from whence it came. The wrath of Neptulon has subsided." to every player of the server | `az:312-315` (`SendWorldText(11160)`) | **to write** (TALK broadcast 11160 with chat type 8, world text) | Death step: system chat `The beast returns from whence it came` in d..d+3 `mn 1 mx 1` | M | D8 | az-maws |
| MW14 | the loot recipient cleared on every reset | `az:323` | **to write** | none: no read of the tap | U | D8 | none |
| MW15 | melee on his victim | `az:300` | the core default | Fight step: `hp-` on One by 15571 in a..a+10 | M | = | az-maws |
| MW16 | the maelstrom's lightning while he is out (Madness Trigger, GOs 180252) | not this module (mod-zulgurub's `npc_brazier`) | zulgurub as_rows where applied | none: another module's; a shot only | E | D9 | none |

## 1.8 Quests, templates, objects ("Q", "T", "X")

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| Q1 | 2744 "The Demon Hunter" and 3141 "Loramus" carry SpecialFlags 2: only the gossip completes them | base `quest_template` | the same | LO3 / LO6 read it | M | = | az-loramus |
| Q2 | 9364 "Fragmented Magic": mage only, prev 9362, source item 23250, 50 clones, reward spell 28272; Xylem 8379 gives and ends it | base | the same | none: the card sets the quest by `.quest add` | M | = | none |
| Q3 | 8729 "The Wrath of Neptulon": buoy 21136, Maws drops 21137 at 100 % (quest drop) | base | the same | none: a quest-drop needs the quest; the death read is MW13 | M | = | none |
| T1 | the templates of the 7 naga, 7783, 15571 are re-inserted by u0510 with other stats, same script names | `20260510092659_world.sql:6894-10817` | the same | none (6.1 reads what each world holds) | M | = | none |
| T2 | 6193, 6196, 7886 have no spawn of their own: they are the `id2` of random-entry spawns (6190 / 6193 51, 6195 / 6196 113, 7885 / 7886 30); each life is either entry, the wire names the life's entry, the guid keeps the first entry's bits (corrected in round 1, 9.4 R2) | base | the same | az-spitelash: every naga pick accepts both names, every naga wire text both entries | M | = | az-spitelash |
| T3 | every naga respawns in 333 s | base | the same | none | M | = | none |
| X1 | the focus 99900 (300057) at the maelstrom lets 25783 be cast | base | the same | MW1's premise | M | = | az-maws, az-maws-reset |
| X2 | the seven 180252 near the maelstrom | base | the same | none: MW16's, another module | M | = | none |

## 1.9 Parity differences (D)

| D | What differs | C++ | Rows | Kind, severity | Seen by |
|---|---|---|---|---|---|
| D1 | the tail's time | `morphtimer` reaches 5000 ms of update diffs, about 5.0-5.1 s | a step at `GetGameTime() + 5`, whole seconds: 4.0-5.0 s (`doc §1`) | none: the windows are 3..14 s | nobody |
| D2 | an evade inside the 5 s | cancels the tail (`az:51-55`) | does not (`doc §2`) | accepted, low | nobody (SP11 U) |
| D3 | where a clone stands | `DoSpawnCreature(.., 8)`, a point near the naga | position type 9, a disc point at 8 yd (`doc §3`) | none | nobody |
| D4 | the clone's home orientation | 0 (`az:93`) | kept (`doc §4`) | none | nobody |
| D5 | a non-player Polymorph | ignored | ignored, with a console line "bad parameters" (`doc §6`) | none in play; FERR would catch it | nobody |
| D6 | the reset for the next life | `Reset()` on respawn | SET_PHASE 0 at delay 6 (`tail:99`) | none | nobody (SP12 E) |
| D7 | Loramus' two options, the five pages and the completions of 2744 / 3141 | `az:119-169` | **no rows**: on a rows world neither option exists, so 2744 and 3141 (SpecialFlags 2) cannot be completed and the 2744 -> 3141 -> 3508 chain stops | **rows gap, high** (to write: `gossip_menu` with text 1796, `gossip_menu_option` under quest conditions, five page menus 1813-1817, `QUEST_EXPLORED` (command 7) on the last options) | az-loramus Help / Story (red on rows worlds until written) |
| D8 | Maws' whole script | `az:171-340` | **no rows**: the core default AI melees and stands; no patrol, no Rampage / Frenzy / Dark Water, no phase two, no anti-kite reset, no world text | **rows gap, high** (to write: waypoints or MOVEMENT_INFORM 29 rules for the ring; in-combat timers per phase; HP 2 at 20 % with SET_PHASE; DAMAGE_TAKEN 37 for the 30 s; DEATH -> TALK 11160 chat type 8) | az-maws, az-maws-reset (red on rows worlds until written) |
| D9 | the maelstrom's lightning | mod-zulgurub's `npc_brazier` on 987800 | zulgurub as_rows 3099001-3099004 where applied | not this module; follows mod-zulgurub's world | nobody |

Equal by construction: the gate (SP1-SP3), the 2-5 spread (SP15), the refusals (SP4-SP6), the despawn (SP9), a dead sheep (SP10), the broken-out sheep
(SP17), Loramus' greeting and his empty menu (LO1, LO7), the summon (MW1), all base data (Q, T, X).

### 1.10 Under the loaded module

On a C++ world the seven naga find `mobs_spitelashes` by name first (`CreatureAISelector.cpp:37-87`): the tail rules of `tail:50-77`
never run even where a world carries `ai_name` EventAI, so the tail cannot run twice. Loramus and Maws have no rows to collide.

## 2. Existing cards (read)

| Old card | Covers | Measures what it claims? | Fate |
|---|---|---|---|
| z7 (174 lines, i1, module off) | Step 1 SP2 (35324); Step 2 SP1, SP5 (forbid `28406 by`), SP7 (no clone before 3 s, 2-5 per_unit in 14 s, gone in 30 s), SP9, SP14 (1/50), an eyes shot (35325); Step 3 SP10 (35327); Step 4 SP3 (35326); "World (control)" `.npc aiinfo` | yes for the tail; the control step is the W2 read; it pins a world by name (i1) and the FALLBACKs (`.quest add/remove 9364`, `.cast 118 triggered`, `.damage`, `.die`) are said | **rewritten** as az-spitelash (plus SP4, SP6, SP17, W2 in Setup) |
| z7c (173 lines, i2, module on) | the same steps; it differs only in its header, id, depends and the control step | the same | **removed**: az-spitelash runs on both worlds |

Rewritten 1 (az-spitelash from z7), new 3 (az-loramus, az-maws, az-maws-reset), removed 1 (z7c), none kept. `retire` removes
`Azshara/_trash/z7` and `Azshara/_trash/z7c` with their `MAP.tsv` (lines 2-3) and `INDEX.md` (lines 799-800) entries, and the flat
`Claude outputs/karty/test/<id>.toml` on trt main if one exists. Nothing covered Loramus or Maws before.

## 3. Gap classes (every E and U line)

- **E** (4): SP12 (a 333 s respawn), SP15 (the spread needs many runs; equal by construction), MW4 (phase-one Rampage, up to 120 s), MW16 (another module's
  lightning, a shot).
- **U** (6): SP8 (a 12 s clone's wander), SP11 (no evade in 5 s in play), SP16 (no creature caster), MW3 (re-pulled at once), MW10 (no
  idle in combat), MW14 (the tap is not read).

## 4. Party spec

One alone (level 60; a mage if the lab has one, else Polymorph by FALLBACK `.cast 118 triggered`, which still comes from a player: the
gate reads the hitter's type, not his class). Two is not needed: no card reads a group. For Maws One stays alive by `.modify hp
500000` heals between reads (memory: `.modify hp` sets max too) and `.god` is not used (it would stop Maws' melee read MW15).

## 5. Card plan (4 cards)

| Card | Group | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|
| az-spitelash | `_trash` | i2 (or i1 / w2) | i3 (or w1) | Setup; No quest; Tail; Kill; Twice; Broken | W2, W3, SP1-SP7, SP9, SP10, SP14, SP17 | 200 s |
| az-loramus | `Loramus` | i2 | i3 | Setup; Greeting; Help; Story; Out | W2 (at 35324), W3, LO1-LO7, Q1 | 120 s |
| az-maws | `Maws` | i2 | i3 | Setup; Patrol; Fight; Phase two; Death | W2, W3, MW1, MW2, MW5-MW9, MW13, MW15, X1 | 240 s |
| az-maws-reset | `Maws` | i2 | i3 | Setup; Fight; Reset | W2, W3, MW1, MW11, MW12, X1 | 120 s |

Four cards, none built. Every card runs on both worlds and is written to the C++. Expected reds on the rows world until the rows are
written: az-loramus Help and Story (D7), az-maws Patrol, Fight (MW5), Phase two and Death (D8), az-maws-reset Reset (D8). az-spitelash
should be green on both.

### 5.1 Card spec

A generator `test-cases/Azshara/az_cards.py` on the pattern of `Hateforge-Quarry/hq_cards.py` (`render`, `write_card`, `update_map`,
`pick`, `pick_alive`, `gm_kill`, `hp_to`, `lab_proof`, `engage_at_spawn`, `back_off`, `gps_probe`, `trtheard`, `FERR`). Each card's
`[card]`: `dungeon = "Azshara"`, `suites = ["Azshara"]`, `covers = ["modules/mod-zone-azshara/"]`, `depends` = the module,
`rows:Azshara`, `trt:crates/trt/`; a header comment naming its C++ run and its rows run. Quotes cite the row ids. English text.
`retire` removes z7 and z7c (section 2).

Rules every card keeps:
- **Setup premises, said, with room.** W2 waits for its reply (`wait_for` 20 s) in a 22 s window; `lab_proof` puts a `.gps` round trip
  between the pick and `.npc aiinfo`; the unit's `seen <entry>` at the hop. A premise failure is "nelze posoudit". FERR from Setup.
- **Played where a player can.** Polymorph is One's cast (FALLBACK `.cast 118 triggered`, marked); the buoy is used from the bag at the
  focus (FALLBACK `.cast 25783`, marked); Loramus is clicked (`{ click = guid }`) and his options picked by `SelectGossipOption`. GM only
  for the quests (`.quest add` / `.quest remove`, FALLBACK marked), the health pushes and the gated kills.
- **Every window hangs on a mark** set by the act (`p` the Polymorph, `u` the buoy, `a` the first swing, `h` the push to 19 %, `s` the
  last damage, `d` the kill) and ends inside its step.

Per card:
- **az-spitelash.** Setup: W2 / W3 at 35324, `.quest remove 9364`. No quest (35324): Polymorph at p; forbid `seen 16479` p..p+14;
  35324 still `seen` at p+14 (SP2). Tail (35325): `.quest add 9364`; Polymorph at p; forbid `seen 16479` p..p+3; `seen 16479` per_unit
  `mn 2 mx 5` p..p+14 (SP7); forbid `start 29124 by`, `start 28406 by`, `start 6924 by` the naga p..p+14 (SP4-SP6); `gone` the naga
  p+4..p+8 (SP9); kill one clone, `Polymorph Clone slain: 1/50` (SP14); every clone `gone` by p+30; an eyes shot at p+6. Kill (35327):
  Polymorph, gated kill at p+2, forbid `seen 16479` p..p+14 (SP10). Twice (35326): two Polymorphs 2 s apart, clones `mx 5`, one `gone`
  (SP3). Broken (a fifth Warrior, `pick_alive` within 60 yd of 35324): Polymorph, `.damage 1` at p+1 (`aura-` 118), forbid `start 28406 by
  6190` p..p+14, clones per_unit `mn 2 mx 5` p..p+14, `spell 6924 by 6190` p+3..p+9 `mn 1` (SP17, AZ2 item 1 fixed). Out: `.quest remove 9364`.
- **az-loramus.** Setup: W2 / W3 at 35324, then `.go creature 35865`, `.quest remove 2744`, `.quest remove 3141`. Greeting: click,
  `GetGossipText()` "Can you see them, mortal?" and `GetGossipOptions()` empty (LO1, LO7). Help: `.quest add 2744`, click, the option
  "Can you help me?" (LO2), select, 2744 complete (LO3, Q1). Story: `.quest add 3141`, click, "Tell me your story" (LO4), five pages by
  their text prefixes and option texts, reading only "I will do this with" for page 4 so the AZ2 item 3 fix stays green (LO5), "Yes"
  then 3141 complete (LO6). Out: both quests removed.
- **az-maws.** Setup: at the maelstrom, `.additem 21136`, use it (u), `seen 15571` u+5..u+12, W2 / W3 at Maws. Patrol: no pull (stand
  more than 25 yd off the ring), two `.gps` reads at Maws 15 s apart, moved more than 10 yd (MW2). Fight: engage at a, `hp-` on One by
  15571 (MW15), Frenzy at a+23..a+28 and a+48..a+53 (MW5); One heals between. Phase two: `.damage` (never `.modify hp`) to 19 % at h;
  Rampage h..h+13 then 11-13 s later (MW6, MW7), Frenzy h..h+16 then 14-16 s later (MW8), Dark Water h+13..h+17 then 14-16 s later
  (MW9); One keeps swinging so MW11 does not fire. Death: gated kill at d, system chat `The beast returns from whence it came` d..d+3
  `mn 1 mx 1` (MW13).
- **az-maws-reset.** Setup as az-maws. Fight: engage at a, one hit, then One stops all damage at s = a+1 and stands in melee (healed).
  Reset: Frenzy `aura+` at a+23..a+28 premise; `aura- 15571 19812` s+28..s+34 `mn 1` with Maws alive (MW11); a new `attack start by
  15571` on the first blow that lands after it (9.4 R7); no refill to full on the wire (MW12, 9.4 R6). Out: gated kill (its world text is not asserted here).

## 6. Open SELECTs (the lab, read-only)

Thirteen points (twelve SELECTs and one log read). Run each on the world DB of i1, i2, w2, i3 and w1 and answer per world in
the port notes, then a section 9.x here. Points 1, 2, 4 and 13 matter first.

1. The templates per world (W3, T1):
   ```sql
   SELECT `entry`, `name`, `ai_name`, `script_name`, `health_min`, `health_max`, `faction`, `npc_flags`, `gossip_menu_id`, `flags_extra`, `unit_flags`, `detection_range`, `leash_range`, `movement_type`, `spell_list_id` FROM `creature_template` WHERE `entry` IN (6190, 6193, 6194, 6195, 6196, 7885, 7886, 7783, 15571, 16479, 987800);
   ```
2. Which worlds carry the tail rows (`tail`); expected on rows worlds: 4 conditions, 28 rules, 3 action steps, 15 generic steps:
   ```sql
   SELECT `condition_entry`, `type`, `value1`, `value2`, `value3`, `flags` FROM `conditions` WHERE `condition_entry` IN (1000, 9026802, 9026803, 9026804);
   SELECT COUNT(*) AS `rules` FROM `creature_ai_events` WHERE `id` BETWEEN 9026120 AND 9026147;
   SELECT COUNT(*) AS `steps` FROM `creature_ai_scripts` WHERE `id` = 9026120;
   SELECT `id`, `delay`, `command`, `datalong`, `condition_id` FROM `generic_scripts` WHERE `id` BETWEEN 9026802 AND 9026806 ORDER BY `id`, `delay`;
   ```
3. Any other EventAI on the module's units (expected none; a hit means rows written elsewhere):
   ```sql
   SELECT `id`, `creature_id`, `event_type` FROM `creature_ai_events` WHERE `creature_id` IN (6190, 6193, 6194, 6195, 6196, 7885, 7886, 7783, 15571, 16479) AND `id` NOT BETWEEN 9026120 AND 9026147;
   ```
4. The spawns the cards stand on (35324-35327, 35865; any 15571 spawn):
   ```sql
   SELECT `guid`, `id`, `map`, `position_x`, `position_y`, `position_z`, `spawntimesecsmin`, `movement_type` FROM `creature` WHERE `guid` IN (35324, 35325, 35326, 35327, 35865) OR `id` = 15571;
   SELECT `id`, COUNT(*) FROM `creature` WHERE `id` IN (6190, 6193, 6194, 6195, 6196, 7885, 7886) GROUP BY `id`;
   ```
5. Loramus' texts (LO1, LO5):
   ```sql
   SELECT * FROM `npc_gossip` WHERE `npc_guid` = 35865;
   SELECT `ID`, `BroadcastTextID0` FROM `npc_text` WHERE `ID` IN (1796, 1813, 1814, 1815, 1816, 1817);
   SELECT `entry`, LEFT(`male_text`, 60), LEFT(`female_text`, 60) FROM `broadcast_text` WHERE `entry` IN (4229, 4246, 4248, 4250, 4253, 4255);
   ```
6. The quests and who gives / ends them (Q1-Q3):
   ```sql
   SELECT `entry`, `Title`, `SpecialFlags`, `RequiredClasses`, `PrevQuestId`, `NextQuestId`, `SrcItemId`, `ReqCreatureOrGOId1`, `ReqCreatureOrGOCount1`, `ReqItemId1` FROM `quest_template` WHERE `entry` IN (2744, 3141, 9362, 9364, 8729);
   SELECT 'start', `id`, `quest` FROM `creature_questrelation` WHERE `quest` IN (2744, 3141, 9362, 9364, 8729) UNION ALL SELECT 'end', `id`, `quest` FROM `creature_involvedrelation` WHERE `quest` IN (2744, 3141, 9362, 9364, 8729);
   ```
7. The spells (SP4-SP7, MW5-MW9, MW1):
   ```sql
   SELECT `entry`, `name`, `attributes`, `attributesEx`, `castingTimeIndex`, `durationIndex`, `rangeIndex`, `requiresSpellFocus`, `effect1`, `effect2`, `effect3`, `effectApplyAuraName1`, `effectMiscValue3`, `effectTriggerSpell2` FROM `spell_template` WHERE `entry` IN (118, 12824, 12825, 12826, 29124, 28406, 6924, 19812, 25743, 25744, 25783);
   ```
8. The summon (MW1, X1):
   ```sql
   SELECT * FROM `event_scripts` WHERE `id` = 9542;
   SELECT `guid`, `id`, `position_x`, `position_y`, `position_z`, `spawntimesecsmin` FROM `gameobject` WHERE `id` IN (300057, 180669);
   SELECT `entry`, `name`, `spellid_1` FROM `item_template` WHERE `entry` IN (21136, 21137);
   ```
9. The death text (MW13):
   ```sql
   SELECT `entry`, `content_default` FROM `mangos_string` WHERE `entry` = 11160;
   SELECT `entry`, `male_text`, `chat_type` FROM `broadcast_text` WHERE `entry` = 11160;
   ```
10. Any waypoints for Maws (expected none: the ring is in C++):
    ```sql
    SELECT COUNT(*) FROM `creature_movement_template` WHERE `entry` = 15571;
    ```
11. Maws' loot (Q3):
    ```sql
    SELECT `item`, `ChanceOrQuestChance`, `mincountOrRef`, `maxcount` FROM `creature_loot_template` WHERE `entry` = 15571;
    ```
12. The lightning beside the maelstrom (MW16, X2, D9):
    ```sql
    SELECT `guid`, `id`, `position_x`, `position_y`, `position_z` FROM `gameobject` WHERE `id` = 180252 AND `map` = 1 AND ABS(`position_x` - 3512.29) < 15 AND ABS(`position_y` + 6618.08) < 15;
    SELECT COUNT(*) AS `madness_rules` FROM `creature_ai_events` WHERE `creature_id` = 987800;
    ```
13. (A log read, not a SELECT.) The latest startup log of each world: the `[mod-zone-azshara]` line (W1) and any `Script not found` /
    `ScriptName` line naming `mobs_spitelashes`, `npc_loramus_thalipedes` or `mob_maws` (expected on rows worlds, where the names are
    unregistered); with it whether mod-zulgurub is loaded (D9).

## 7. Notes for the first runs (guesses, said)

- Faction 7 for Maws is an old "creature" faction: round 1 proved he does not attack One on sight (9.4 R7: after his reset he ran his
  ring past One for 23 s); a fight starts on a landed blow. The Fight step engages him by One's swing (`AttackTarget()`).
- benilla's `UnitHealth('target')` / `UnitHealthMax('target')` of an enemy are the raw health (850000 / 1700000), not a percent: a percent
  is their ratio (9.4 R5, R6).
- `.modify hp` on Maws sets his max as well: push him with `.damage` only, else his percent stays 100 and phase two never comes.
- Maws' Rampage 25744 is a charge with a knockback: One may land out of melee; the Phase-two step heals and re-engages (AttackTarget)
  after each Rampage, so the anti-kite timer is fed.
- The buoy needs the focus within its range: walk from the maelstrom's GO toward the ring until `IsUsableItem` / the cast starts; Maws'
  summon point is 54 yd from the focus.
- `SendWorldText` reaches every player of the server: on a shared world (w1 / w2) another session hears it too.
- A rows world needs a core with 90211cdb (`tail` header) for condition type 31; 6.2 tells which worlds carry the tail at all.
- The old flat cards' guids 35324-35327 are random-entry spawns (6190 / 6193): any life may be a Spitelash Screamer (9.4 R2).

## 8. Coverage check (Opus, 2026-11-02)

Board task AZ1. An independent inventory of the module (three registered names, 385 lines) against `sql/base`: every entry naming
one of the three scripts (seven naga, 7783, 15571), the clone 16479 they summon, the event 9542 that brings Maws and the trigger
987800 beside him, the focus and lightning objects, the five quests the three touch; against the d6 rows at 15c05c6ce (the tail only).

### 8.1 Every row to its card

Read by a card: W2, W3, SP1-SP7, SP9, SP10, SP14, SP17, LO1-LO7, MW1, MW2, MW5-MW9, MW11, MW12, MW13, MW15, Q1, X1.
No card: W1, SP13, Q2, Q3, T1-T3, X2 (each with its reason); E: SP12, SP15, MW4, MW16; U: SP8, SP11, SP16, MW3, MW10, MW14.

### 8.2 Rows defects and module defects

Rows defects and gaps (d6 / the rows wip):
- D7 (high, a gap): Loramus has no rows; on a rows world 2744 and 3141 cannot be completed. To write.
- D8 (high, a gap): Maws has no rows; on a rows world he is a plain melee mob. To write.
- D2 (accepted in `doc §2`): no cancel on an evade inside the 5 s.

Module defects, the **AZ2 list** (a fix on a branch off fork/1181dev):
1. `az:85` with `az:87-98`: 28406 "summon copies" is cast beside the 2-5 manual clones. On a sheep it is refused, but a naga that
   broke free of the Polymorph inside the 5 s casts it: 28406 summons 1+1d4 more and turns it into a sheep, so 4-10 clones and a sheep
   that then vanishes (SP17). Low. The rows copy it on purpose (9026804 mirrors the refusal, `tail:93`): drop the cast in both.
2. `az:65` and `az:86`: 29124 "become a sheep" and 6924 "visual explosion" are non-triggered casts on a creature that is already a
   sheep, refused by `CanCastSpell` (`CreatureAI.cpp:50-80`): dead casts, the explosion visual never shows. Low, cosmetic. The rows copy
   it (`tail:84`, `tail:94`). Fix: cast 6924 triggered (or drop it) and drop 29124 (the player's Polymorph is already the sheep).
3. `az:156`: the option text "I will do this with or your help, Loramus" lacks "without". Cosmetic. No rows yet; the rows to write
   should carry the fixed text (the card reads only "I will do this with", LO5).
4. `az:186-206`: `ronde[0]` (z -20, "Not used") is dead data and points 2 and 3 stand 1.9 yd apart (one is redundant). Low, cosmetic.
   No rows yet; the rows' ring should use 14 points.
5. `az:25`: the header's ContentData names `go_southfury_moonstone`, which the file does not hold or register. Cosmetic.

Not module defects, said: the world text goes to every player of the server (`az:314`, the original's choice); the anti-kite reset keeps
Maws' health and does not walk him home (`az:317-333`, MW12: by design against kiting, not an evade); `Reset()` runs twice on the core's
evade path (`ScriptedAI::EnterEvadeMode` then `az:248`), harmless.

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`), the ten questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | every clone count has `mn` and `mx`; every forbid has its window; the world text `mn 1 mx 1`; the Frenzy and Dark Water lines a second read; MW11 needs Maws alive |
| 2. GM-set vs played | played: Polymorph, the buoy at the focus, the clicks and options, the pulls and swings. GM-set: the quests, the health pushes, the gated kills (FALLBACK marked) |
| 3. places a player cannot reach | every naga hop is followed by `back_off`; the maelstrom shore is walkable; no door |
| 4. which world | W2 at a Spitelash (or Maws) in every Setup, W3 recorded; the header names each card's C++ and rows run |
| 5. shortcut kills | the naga are not killed except in the Kill step (the point of SP10); Maws is killed only after his read windows |
| 6. anchored windows | `p`, `u`, `a`, `h`, `s`, `d`, each set by the act and ending inside its step |
| 7. scaled | nothing scaled; MW4's 120 s and the 333 s respawn are not waited on |
| 8. what the card does not see | the U rows (section 3); the spread SP15; another module's lightning |
| 9. console errors | FERR from Setup in every card |
| 10. staleness | `depends` = the module, `rows:Azshara`, `trt:crates/trt/` |

## Mechanic count

51 rows: M 41, E 4 (SP12, SP15, MW4, MW16), U 6 (SP8, SP11, SP16, MW3, MW10, MW14) (W1-W3, SP1-SP17, LO1-LO7, MW1-MW16, Q1-Q3,
T1-T3, X1-X2). 33 M read by a card, 8 M with no card (W1, SP13, Q2, Q3, T1-T3, X2). D: 9 (D1-D9; rows gaps D7, D8; accepted D2; none D1, D3, D4,
D5, D6, D9). AZ2: 5 items. Rows: the tail (SP) exists in d6 `20261020210000_world.sql`; Loramus
(LO2-LO6) and Maws (MW2-MW14) are to be written. Cards: 4 (az-spitelash, az-loramus, az-maws, az-maws-reset), none built. Old cards z7
(rewritten) and z7c (removed) retired by `az_cards.py`.

## 9. Notes

### 9.1 Build notes (AZ1 box 2, 2026-11-02)

Built by `az_cards.py` (generator, `--check` clean): `_trash/az-spitelash` (7 steps: Setup, No quest, Tail, Kill, Twice, Broken, Out; 49 checks, 22 of
them premises), `Loramus/az-loramus` (5 steps; 33 checks, 12 premises), `Maws/az-maws` (5 steps: Setup, Patrol, Fight, Phase two, Death; 24 checks,
6 premises), `Maws/az-maws-reset` (4 steps: Setup, Fight, Reset, Out; 14 checks, 5 premises). The old flat `_trash/z7` (rewritten into az-spitelash) and
`_trash/z7c` are removed; MAP.tsv and INDEX.md follow. `trt lint-cards` 0 errors; `trt play --dry` ok on all four. Every clause quotes its row (SP/LO/MW/W/Q/X)
and the C++ line (`az:NN`). Not built (no card by section 8.1): W1, SP8, SP11-SP13, SP15, SP16, Q2 read only as the tail's quest premise, Q3, MW3, MW4, MW10,
MW14, MW16, X2.

S6 status: all twelve points answered by the lab (9.2); no `# S6` line stays open. The values taken from them: warrior hp 3016 (kill damage), Loramus 4532,
Maws 1700000; guids 35324-35327 (6190) and 35865 (Loramus); quests 2744 / 3141 (SpecialFlags 2) and 9364 (mage only, 16479 x50); the maelstrom
3512.29 -6618.08 0.01 (GO 99900); the buoy 21136; the world text from mangos_string 11160.

Expected reds on the rows world (i3, w1) until the rows are written: az-loramus Help (LO2, LO3) and Story (LO4-LO6) = D7; az-maws Setup class
(`mob_mawsAI`, W2), Patrol (MW2), Fight (MW5), Phase two (MW6-MW9), Death (MW13) = D8; az-maws-reset Setup class and Reset (MW11, MW12) = D8. az-spitelash and
the Greeting step (LO1, LO7) should be green on both. Expected reds on the C++ world: none.

Deviations from the plan and risks:
- Maws: One is `.god` (the invincibility threshold keeps 1 hp, drowning included). Section 4 said no `.god`, but Maws' ring runs under water at z -7.5; MW15 is read
  from `melee by 15571 on player` instead of a hp- line.
- The class of Maws on a rows world is the core's default (unread); the Setup quote says red there; if the lab’s lab shows a mode-neutral class the clause is dropped.
- MW11 (az-maws-reset): `aura- 15571 19812` can also be the natural end of Frenzy (duration index 31 not read); `attack stop by 15571` is the reset-specific clause.
- The buoy is used from the bag at the focus; `.cast 25783 triggered` is the marked FALLBACK. A premise (`seen 15571` after the use) replaces the plan's u+5..u+12 window.
  A living Maws of an earlier run is killed first (he lives 9000000 ms; no spawn). Maws' live spot comes from `.gps` and `.go xyz` (underwater, a melee swim: unverified).
- az-spitelash: the `gone 6190` window is p+4..p+9 (5 s timer plus one update). Broken uses 35324 again and breaks the Polymorph only after the sheep is confirmed.
  The pick runs with GM off (the lint's gm-target rule), so a naga at the hop's spot may already aggro One (a god) before the step back; the windows start at the later p mark.
- The Madness Trigger `seen 987800` is not asserted (a trigger is not always on the wire). A rerun of az-spitelash needs the 333 s respawn of the guids or the
  other three guids; the card uses 35324-35327 once each per run.

### 9.2 the lab’s answers (section 6, file the port notes, 2026-11-02)

All SELECT points give the same result on all five worlds (i1, i2, w2 = C++; i3, w1 = rows); the mode is told by the AI class only.
- P1 templates: the seven naga: ai_name EventAI, script_name `mobs_spitelashes`; Warrior 6190 hp 2908-3016, faction 74, unit_flags 32768, detection 18. 7783 Loramus hp 4532,
  faction 35, npc_flags 3, flags_extra 2, script `npc_loramus_thalipedes`, ai_name ''. 15571 Maws hp 1700000, faction 7, flags_extra 2129921, detection 20, script `mob_maws`,
  ai_name ''. 16479 hp 46, faction 31, unit_flags 8388608, no AI. 987800: EventAI + npc_brazier.
- P2 the tail rows (conditions 1000 / 9026802-9026804, 28 rules, 3 steps, 15 generic rows) are on ALL five worlds: `tail` does not tell the mode.
- P3 Maws has 7 EventAI rules 1557101-07 on every world, inactive (ai_name '').
- P4 guids: 35324-35327 = 6190, 35865 = Loramus (map 1); no 15571 spawn anywhere; counts 6190 x51, 6194 x75, 6195 x121, 7885 x30.
- P5 gossip: npc_gossip 35865 -> 1796; npc_text 1796 / 1813-1817 -> broadcast 4229 / 4246 / 4248 / 4250 / 4253 / 4255.
- P6 quests: 2744 (prev 2743, SpecialFlags 2), 3141 (prev 2744, SF 2), 8729, 9362, 9364 (mage-only, 16479 x50); 2744 start 7572 / end 7783; 3141 start and end 7783.
- P7 spells: 118 cast index 16, 28406 cast 1, 25783 cast index 5 (focus 1349), Frenzy 19812 duration index 31, Rampage 25744 range 5.
- P8 event 9542: delay 0 summon 987800, delay 7 summon 15571 at 3561.73 -6647.2 -7.5. GO 99900 (template 300057) at 3512.29 -6618.08 0.01. Items 21136 / 21137.
- P9 broadcast_text 11160 chat_type is 2 (not 8); mangos_string 11160 = "The beast returns from whence it came. The wrath of Neptulon has subsided." A rows writer must send it to the world.
- P10 0 waypoints (Maws' patrol has no rows source). P11 Maws loot 21137 at -100 (quest drop). P12 seven lightning GOs 180252 near the maelstrom; 4 Madness rules.
- P13 modules: mod-zone-azshara and mod-zulgurub load on i1 / i2 / w2 only (not on i3 / w1); no `Script not found` for the three names on any world (D9: mod-zulgurub is C++-only).

### 9.3 Opus card review (AZ1 box 2, 2026-11-02)

Read against `agent-wiki/gaps-checklist.md`, sections 3, 5 and 8 here, the Stormwrought SHEET 9.3-9.7 and the Hateforge SHEET 9.5-9.7 lessons, and the
az-rows package (trt branch az-rows, d6 wip `az-rows`; read, not edited). Fixed in `az_cards.py` and regenerated: `--check` clean, `trt lint-cards` 0 errors,
`trt play --dry` ok on all four. Checks after the review (expects / premises / forbids / forbid_err / eyes): az-spitelash 11 / 22 / 8 / 7 / 1 (49),
az-loramus 17 / 11 / 0 / 5 / 0 (33), az-maws 13 / 7 / 0 / 5 / 0 (25), az-maws-reset 7 / 5 / 0 / 4 / 0 (16). This section replaces 9.1's counts, its
expected reds and its "Deviations" items on MW11 and on the class of Maws.

Fixed:
- F1 A window's end mark right after its Lua read (Stormwrought 9.6: the read's line can land after the mark). A 1 s wait now sits before `su` (az-spitelash,
  az-loramus), `ou1` (az-loramus Out), `g3` (az-maws Patrol) and `roe` (az-maws-reset Reset).
- F2 az-spitelash Tail: the clone's kill was a plain `.damage 20000`, which starts One's melee from range when One has no victim (Hateforge 9.7). It is now
  the spell form.
- F3 Maws' Setup: the buoy's fallback `until` picked and read in one tick. TargetByName's target lands a frame late, so the first tick would have said
  `.cast 25783 triggered` and called a second Maws. Now a pick loop runs first (it asks, then picks), and the cast fallback asks the same question before it says.
  The stray self-pick before it is gone.
- F4 W2 at Maws: the `mob_mawsAI` expect alone was red on every rows world, before and after the AZ rows. Now there is a premise for any of mob_mawsAI /
  CreatureEventAI / AggressorAI / ReactorAI (the class names the world). Then an expect for mob_mawsAI or CreatureEventAI: red on rows only until the AZ rows
  set ai_name EventAI. AggressorAI or ReactorAI also tells faction 7's stance (unread, 9.2 P1).
- F5 MW11's `aura- 15571 19812` in a+29..a+35 was decoration: Frenzy (duration index 31, 8 s) cast at a+25 ends by itself at a+33. Now the aura- is
  anchored on the aura+: 3-6.5 s after it, before the natural end at 8 s. The pull was reordered so the combat starts at the hit: `.gm visible on`, then
  `.gm off`, the pick, the 50 % hit at mark `a`. So the reset (30 s after the hit) comes about 5 s after Frenzy (25 s after the combat start).
- F6 MW12 was read at a+38, about 8 s after the reset. The core refills an out-of-combat Maws by a third every 2 s (regeneration 3), so both worlds would
  read 100 %: a false red. Now the pull is a 50 % hit (a crit leaves 25 %, still phase one), and a recorder polls every 0.25 s from a+27. It keeps his health
  at the first moment the client sees him out of combat, before a second regeneration tick (one tick gives at most 83 %).
- F7 az-maws-reset had no melee hold: a phase-one Rampage (timer 20-120 s, `az:326`) can knock One away into an unreachable chase. MELEE_ON holds range
  through Fight and Reset (no swing: Hateforge 9.5). There is no hop inside those steps, because a near teleport's CombatStop would put an `attack stop` on
  the wire before the reset.
- F8 Rejoin before a push and before a gated kill (Stormwrought 9.5 / 9.7): a Rampage knockback can leave One where Maws evades. In that state spell-form
  hits are dropped and he regenerates. `maws_rejoin` (pick, `.gps`, `.go xyz`, step back, face, `trtswing()`) now runs before the phase-two push, before
  the az-maws Death kill and before the az-maws-reset Out kill. A ping before the phase-two rejoin feeds the anti-kite timer. The push stays plain (no crit).
- F9 W3's quote kept a Hateforge leftover ("only 60738 differs by mode"). It now cites the lab’s P1 / P2 (ai_name EventAI and the tail rows on all five worlds).
- F10 Rows-package convention (Stormwrought / Hateforge): every card's header carries ROWS_PENDING. Every D7 / D8 clause quotes "D7 / D8: red on a rows
  world until the AZ rows apply". Each card's "Expected reds" names both states.
- F11 Three premises hid the rows defect as `nelze posoudit`: Help's `sel+ Can you help me?` (no option on a rows world before the AZ rows), and
  az-maws-reset's Frenzy aura+ and its out-of-combat read (no Frenzy, no reset there). They are expects now, quoted D7 / D8, so the step reads red.

Open (no card fix; for the first runs):
- `.god` under water (z -7.5) is assumed to keep One alive through drowning (the invincibility threshold); the first Maws run shows it. Also unverified:
  `.go xyz` to his live spot under water, and the melee swim to him.
- The Frenzy duration (index 31 = 8 s) comes from the standard table, not read; F5's window holds if it is over 6.5 s.
- MW9's window h+13..h+17 holds if the push's mark `h` is within about 2 s of the real phase-two entry.
- az-spitelash: the pick runs with GM off (lint gm-target), so a naga may aggro One (god) before the step back; the windows start at the later `p`.
  `gone 6190` has no per-guid match: a Warrior walking out of view inside its window can add a line (fixed in round 1, 9.4 R2: the gone
  clauses carry the step's guid tag). The step_back legs are not fixed points (no walk_to,
  so no navmesh check applies).
- Reruns: the four Warriors respawn in 333 s; the premises say `nelze posoudit` before that. Every Maws run adds a Madness Trigger 987800 (summoned by event
  9542, delay 0); a lab with many runs should be restarted.

Expected reds (replaces 9.1). C++ world (i1, i2, w2): none. Rows world (i3, w1) before the AZ rows apply: az-loramus Help (LO2, LO3) and Story (LO4-LO6),
D7. az-maws: the Setup's script clause (W2), Patrol (MW2), Fight (MW5), Phase two (MW6-MW9) and Death (MW13), D8. az-maws-reset: the Setup's script clause
and Reset (MW5 aura, MW11, MW12), D8. az-spitelash and Greeting: green. After the AZ rows apply: none on either world. The kept differences of az-rows
stay green here: K1 (the phase-two clamp) and K3 (500 ms ticks) sit inside the windows; K2 (the tap) and K4 (Rampage in ms) are not read by any card.

### 9.4 C++ round 1 reds (AZ1, 2026-11-02)

Runs (release, C++ worlds): i1-20261102-155715 (az-loramus), i2-20261102-155715 (az-spitelash), i1-20261102-160419 (az-maws),
i2-20261102-160419 (az-maws-reset). Fixed in `az_cards.py` and regenerated; every changed card was rejudged over its recorded run
(`rejudge_a_new_card_over_a_recorded_run`): no step got worse. Class a: a card defect; b: the C++ does what the card did not expect (the card
follows the C++); c: a module defect (AZ2). No red is class c: nothing goes to AZ2.

- R1 az-loramus Greeting (LO7), class a. `trtgo()` prints nothing for an empty option list, so the line was `lo greet text=ok opts=` and the
  expect `opts=[]` could never match; the C++ showed no option, as LO7 says. Fix: a premise `lo greet text=ok opts=` (the read came) and a
  forbid `opts=[` in gr0..gr1. Rejudge: Greeting green (was red). Rows: nothing new (no option on either world today).
- R2 az-spitelash Kill (SP10) `nelze posoudit`, class a. 35327 came as entry 6193 (Spitelash Screamer, hp 3125): the four guids are
  random-entry spawns (id 6190, id2 6193; T2 was wrong). benilla's `TargetByName('Spitelash Warrior')` selects such a life (`by_name.rs` takes
  the name of the guid's entry, 6190's: the guid is 0xf13000182e0089ff), while `UnitName` says 'Spitelash Screamer', so `kill_named`'s gate
  never said `.damage` (none in trt.log 16:01:18-16:01:31). The sheep lived and its tail ran (clones at p+5): SP10's forbid matched a sheep
  that was never killed, not a module defect. Fix: every naga pick and the kill gate accept both names, the kill is sized for 6193
  (`.damage 6300 1 585`), every naga wire text reads both entries (`any`), and the gone clauses carry the step's guid tag (9.3's open
  per-guid item). Rejudge: Kill stays `nelze posoudit` (the run has no kill), every other step as before, the new clauses green. The next
  lab round must prove the kill.
- R3 az-spitelash Out (Q2), class a. `.quest add 9364` was said four times (Tail, Kill, Twice, Broken) and `.quest remove` once. `.quest add`
  gives every call a new log slot (`Player::AddQuest` into `FindQuestSlot(0)`, no duplicate check); `.quest remove` frees only the first slot
  holding it (`FindQuestSlot(9364)`) and still answers "Quest removed.". The Out read saw a copy left (`Polymorph Clone slain: 0/50`); i2's
  One may still hold copies. Fix: `quest_clear`, an `until` that says `.quest remove 9364` every 2 s while the log holds it (max 6): in the
  Setup, before each step's add, and in Out. Rejudge: Out stays red (the run said one remove). The next lab round must prove it (it also
  clears i2's leftovers).
- R4 az-spitelash Tail eyes: `nelze posoudit` by design (`shots/01-clones.png`: about three sheep clones, no naga): the owner’s look, no
  red.
- R5 az-maws Phase two `nelze posoudit`, class a. benilla's `UnitHealth('target')` gives an enemy's raw health (306000), not a percent, so
  `< 20` read `low=no`; the wire has `hp- 15571 306000/1700000` (18 %) at 16:08:31: the push held. Fix: the read is UnitHealth over
  UnitHealthMax (`mw p2 low=yes pct=18`). Rejudge: the step stays `nelze posoudit` on the old line, and every phase-two clause is green over
  the run: MW6 Rampage 16:08:43 and Frenzy 16:08:41, MW7 Rampage again 12 s later, MW8 Frenzy again 15 s later, MW9 Dark Water 16:08:46
  and again 15 s later. The next lab round must prove the read.
- R6 az-maws-reset Reset MW12, class a. The same raw UnitHealth: the record said `pct=850000` (50 %), so `below=no`. The wire proves the
  health kept: `attack stop by 15571` at 16:07:46.858, then the first regeneration tick `hp+ 15571 1416666/1700000 (+566666)` at
  16:07:48.485, from 850000. Fix: the Lua record is a percent and only a record (`mwr reset ooc=yes pct=50`; MW11's `mwr reset ooc=yes`
  stays); MW12 is read on the wire: a regeneration `hp+ 15571` in stop..stop+4 and no `hp+ 15571 1700000/1700000` in stop..stop+1.9 (one
  tick from 50 % reaches 83 %, the second comes 2 s after the first). Rejudge: both green. The Lua record needs the lab.
- R7 az-maws-reset Reset MW11 (fights again), class b. After the reset Maws ran to ronde[2] (3569.5 -6601.5, his LastWayPoint: MW3, seen)
  and on round his ring at run speed; One's swing (16:07:48.8) never reached him and faction 7 did not pull One on sight. He fought again
  only at 16:08:10.385, the tick One's blow landed (`hp- 15571 1699948/1700000`), 23.5 s after the stop: the card's 15 s window missed it.
  Fix: a FALLBACK ping (`.damage 1 1 585`) 2 s after One's swing; the clause is `attack start by 15571` within 4 s of the first `hp- 15571`
  after `ro`. Rejudge: green (on One's blow); the ping needs the lab.

What the rows must match (the C++ as seen): the reset is a combat stop with no heal and no evade home, auras off, then a walk to the last
reached ring point (MW3, MW11, MW12); after it he is a normal mob that does not pull on sight (faction 7, base data) and fights on the first
blow. The az-rows package (trt branch az-rows, d6 wip `az-rows`; read, not edited) matches: REMOVE_AURA 0, COMBAT_STOP, then START_SCRIPT
1557170 (MOVE_TO the last reached point, FIRST_POINT 2), no SetHealth, no evade. The naga entries (T2) are base data on every world, and the
tail rows cover all seven entries (28 EventAI rules, 7 entries x 4 Polymorph ranks, `tail:50-77`); a Screamer life made the C++ tail in
round 1 too (the Kill step's clones), so R2 asks nothing new of the rows.

Checks after the fix: `az_cards.py --check` clean, `trt lint-cards` clean, `trt play --dry` ok on all four, CRLF on every touched file.

### 9.5 C++ round 2 (AZ1, 2026-11-02)

the lab ran round 2 (cards 55bacab0a, C++ i1/i2, core b8bcc358). Green: az-loramus (i1-20261102-163233), az-maws (i1-20261102-163934),
az-spitelash (i2-20261102-163232; every clause passed but the eyes clause). Red: az-maws-reset (i2-20261102-163934), only the last
Reset clause. Neither is a module defect, and nothing changes what the rows must do.

- az-maws-reset Reset, MW11 "fights again" (card, window): the clause was anchored on the first `hp- 15571` after the reset. On the
  wire his `attack start by 15571 on player` came at 16:42:51.011, 1.1 s before that `hp-` (16:42:52.111): One's swing pulled him
  before a blow landed. Fix: a mark `rsw` right before One's swing, and the clause wants his attack start within 8 s of it (the
  FALLBACK ping 2 s later included). Offline rejudge over the run (a scratch copy with the window on `roe`, the mark 0.5 s before
  `rsw`): the step turns Passed, all clauses green.
- az-spitelash Tail, the eyes clause (the shot's framing): One stood inside the clones and the camera behind him hid all but one
  nameplate, so 2-5 could not be counted from shots/01-clones.png. The wire already counts them per unit (SP1 / SP7, green). Fix: six
  steps back from a clone, then the face and `CameraZoomOut(10)` right before the shot (a face sets its own camera distance). The eyes
  clause needs the lab; no rejudge applies.

Both cards have had their two lab rounds. This was the offline root cause and rejudge before a third.

### 9.6 C++ round 3 (AZ1, 2026-11-02)

the lab ran round 3 (cards f0f23f83a, C++, core b8bcc358). az-maws-reset passed on i2 (i2-20261102-164927); MW11 is green on the swing
window. az-spitelash passed on i1 (i1-20261102-164928) except the eyes clause: the six steps back took One down a slope, and the hill
between him and the clones hid every clone. The target frame still read "Polymorph Clone", and the wire had them (`seen 16479` x2).

Fix: no step back. One faces the clone he picked, `CameraZoomOut(10)` follows right before the shot, and the camera stands above and
behind him. In round 2, without the zoom, that view held a clone. All of the card's other clauses were green in rounds 2 and 3. Only
the eyes clause is open, so a rerun of this one card on C++ checks the framing and nothing else.
