# Avatar of Pompa (a GM-summoned world boss 50055, no map of its own): the audit sheet

Opus 5.5 (the coverage check of the event module). Same structure as `test-cases/Nerubian-Overseer/SHEET.md` (the event sheet
before this one) and `test-cases/Bloody-Coins/SHEET.md` (the first event sheet, whose cards also `.npc summon` an NPC that has
no spawn). the owner’s rule: an event is done like a dungeon, by its module and not by the flat cards; measure the C++ first,
then make the rows identical (rows that differ from the C++ are a rows defect unless the C++ is proven wrong). Row ids (F4, K2
...) are cited in the quotes of the card to be generated; D-numbers are the parity differences of section 1.7.

It covers the whole module `modules/mod-wboss-pompa`: **one struct and one registered name**, `boss_avatar_of_pompa`
(`bp:191-203`, a `GetAI`), the AI of **Avatar of Pompa 50055** (level 63 boss, rank 3, 512000 hp, faction 31, scale 2, the
Ashbringer in its hand). No struct is left without a name: **no dead code** (one member is dead, item 5). In a fight it times
four abilities (`bp:144-187`):
- **Cleave** 16044 on the victim at 3 s, then every 6-12 s, the timer reset only when the cast starts (`CAST_OK`);
- **Thunderclap** 8078 (area around the boss, a slow) at 4-8 s, then every 7.5-12 s, on `CAST_OK`;
- **Holy Nova** 23858 (area around the boss) at 8-12 s, then every 8-14 s, by `DoCast`: skipped while the boss casts, the timer
  rolled again anyway (item 3);
- **Holy Smite** 20696 on the victim (a cast bar) at 10 s, then every 9-12 s, on `CAST_OK`.

At every aggro it yells **"Who dares challenge the powerful Pompa!?"** (`bp:64`). When it kills a **player of level 50 or more
with at least 10 items in the backpack** (`bp:79-100`; the variable says "equipped", item 1), or a **pet or totem** of level 50
or more that is not a guardian (`bp:101-119`), it casts **Capture Soul** 21054 on itself (a 70000 heal, `bp:124`) and yells
**"Behold the power of Pompa!"** (`bp:126`, whether the cast went off or not, item 2). At death it sets a respawn of **3-7 days**
(`bp:129-142`).

**The module is an event in name only, and the boss is in no world.** No `creature` row spawns 50055, no `game_event` names it,
and nothing summons it: no spell, no script, no item, no EventAI row, no gossip (S2, S3, G1). The boss exists only when a GM
types `.npc summon 50055`; the card does exactly that and deletes it in its Restore (1.2). Its respawn code therefore never
acts: a summon has no spawn data to save (`SaveRespawnTime` returns) and is never respawned (K8, item 4).

**No stored pointer:** the AI keeps four integer timers and a bool; the kill hook reads its victim only inside the call. There
is no dangling-pointer risk in the module (8.2). The rows copy the victim by the event's invoker, which also lives only for the
event.

**Count:** 34 mechanic rows: M 12, E 17, U 5 (11 M read by the card; W1 is a log read for the lab). **Cards: 1** new (`po-` prefix,
free in `test-cases/`, in `MAP.tsv` and in the flat cards): **po-avatar**. No old card covers the module (section 2). **Rows
today** (fork/1181dev **168a3031d**, the base world and every dated update): 50055 has `ai_name` '', `spell_list_id` 0 and
`script_name` 'boss_avatar_of_pompa'; no EventAI row, no spell list, no text. On a rows world it is a plain melee boss
(AggressorAI): no yell, no Cleave, no Thunderclap, no Nova, no Smite, no Capture Soul, no 3-7 day respawn. **A rows wip package
is needed** (R1, section 8.2; free ids **5502101-5502199**; no quest, so no quest scripts). **D: 13** (rows wrong 4, open 0 (D6 and D7 closed by update 20261118880000),
accepted 1, equal on both 6). **Module defects: 9 items** (medium 1, low 3, trivial 3, doc 2). **Rows defects: 1** (R1 high).
**Lead faction (4.1):** One, the level 60 Human Paladin (Alliance, alone): the boss is neutral to everyone (faction 31, "Prey"),
the content belongs to no faction.

Research only: no run, no MySQL, no lab, no trt.exe. Live-only facts are open checks in section 6; lab questions in section 7.
Sources:

- **C++** = `modules/mod-wboss-pompa/` on fork/1181dev **168a3031d** (the module's last commit **bfc12d0a1**), read by
  `git show`. This worktree is tc/po-sheet off fork tc/cards-new-way 0c95ec65a. 205 + 22 lines of C++, the README and the conf:
  - `bp` = `src/boss_pompa.cpp` (205):
    - `bp:14-33` the enum: `SPELL_HOLY_NOVA` 23858, `SPELL_CLEAVE` 16044, `SPELL_THUNDERCLAP` 8078, `SPELL_HOLY_SMITE` 20696,
      `SPELL_CAPTURESOUL` 21054, with comments copied from a wiki ("Cleave ... 1000-2000 damage", "70,000 health").
    - `bp:35` `struct boss_avatar_of_pompaAI : public ScriptedAI`; the constructor calls `Reset()` (`bp:37-40`); `bp:42-46` the
      four timers and `bool first_aggro`.
    - `Reset` `bp:48-55`: `first_aggro = true`; Nova `urand(8000, 12000)`; Cleave 3000; Thunderclap `urand(4000, 8000)`; Smite
      10000.
    - `Aggro` `bp:57-65`: `first_aggro = false` when set (never read anywhere, item 5); `PMonsterYell("Who dares challenge the
      powerful Pompa!?")` at every aggro (`bp:64`).
    - The comment `bp:67-70`: "75K heal", "the shadow bolt volley to heal Kazzak" (copied from Kazzak's script; item 8).
    - `KilledUnit` `bp:71-127`: a switch on the victim's type. `TYPEID_PLAYER` (`bp:79-100`): `GetAffectingPlayer()`; return
      under level 50; count the items in `INVENTORY_SLOT_BAG_0` slots `INVENTORY_SLOT_ITEM_START` .. `INVENTORY_SLOT_ITEM_END`
      (23 .. 38, the 16 backpack slots; the equipment is 0 .. 18, `Player.h:608-620`) into `countOfEquippedItems`; return under
      10. `TYPEID_UNIT` (`bp:101-119`): return unless `IsPet()` or `IsTotem()`; return for a `GUARDIAN_PET`; return under
      level 50. Any other type: return (`bp:120-121`). Then `DoCastSpellIfCan(m_creature, 21054)` (`bp:124`, the result not
      read) and `PMonsterYell("Behold the power of Pompa!")` (`bp:126`).
    - `JustDied` `bp:129-142`: `urand(3, 6) * DAY + urand(0, 24 * HOUR)` (`bp:131`, 259200 .. 604800 s, not uniform); the DRRS
      scaling when the spawn has `SPAWN_FLAG_DYNAMIC_RESPAWN_TIME` and more sessions than `BLIZZLIKE_REALM_POPULATION`
      (`bp:134-137`, an `if` without braces whose body is indented as if it were not one, item 6); `SetRespawnDelay`,
      `SetRespawnTime`, `SaveRespawnTime` (`bp:139-141`).
    - `UpdateAI` `bp:144-187`: no hostile target or no victim -> return (`bp:147-148`); Nova `bp:151-157` (`DoCast` on self,
      always re-rolled 8000-14000); Cleave `bp:160-166`, Thunderclap `bp:169-175`, Smite `bp:178-184` (each
      `DoCastSpellIfCan` on the victim, re-rolled only on `CAST_OK`: 6000-12000, 7500-12000, 9000-12000; any other result
      tries again on the next update); `DoMeleeAttackIfReady()` (`bp:186`).
    - `bp:191-203` the registration: one name, `boss_avatar_of_pompa`, a `GetAI`.
  - `ldr` = `src/mod_wboss_pompa_loader.cpp` (22): `ldr:15` reads `mod-wboss-pompa.Enable` (default true); `ldr:17` "[mod-event-
    pompa] disabled by mod-wboss-pompa.Enable -- no script registered"; `ldr:21` "[mod-wboss-pompa] Pompa's scripts registered
    from the module".
  - `conf` = `conf/mod-wboss-pompa.conf.dist`: `Enable = 1`.
  - `readme` = `README.md`: "taken from the core: `src/scripts/events/boss_pompa.cpp`"; a task token in parentheses (item 9).
- **Core** (fork/1181dev, read by `git show`):
  - `CAI` = `src/game/AI/CreatureAI.cpp`: `DoCastSpellIfCan` `CAI:128` (refuses with `CAST_FAIL_IS_CASTING` while the caster
    casts a generic spell, unless triggered; range and sight checks; a self-range spell passes); `DoCast` `CAI:354` (returns
    while casting unless triggered, then `CastSpell` with no check); the spell list tick `CAI:200-300`
    (`CREATURE_CASTING_DELAY` 1200 ms).
  - `Obj` = `src/game/Objects/Object.cpp`: `IsNonMeleeSpellCasted` `Obj:5552` (a generic spell that is not finished and not
    delayed; the melee-slot spells excluded: Cleave 16044 is a next-swing spell, attributes 0x40014, and never blocks);
    `PMonsterYell(const char*)` `Obj:3188` (a universal yell in yell range).
  - `Sel` = `src/game/AI/CreatureAISelector.cpp:37-106`: a registered `script_name` wins over `ai_name`; with neither,
    AggressorAI (`PERMIT_BASE_PROACTIVE` 200) beats ReactorAI (100) for this template.
  - `EAI` = `src/game/AI/CreatureEventAI.cpp` / `.h`: `EVENT_T_KILL` 5 (players only unless `EFLAG_KILL_ANY_VICTIM` 0x100;
    `KilledUnit` `EAI:1297`, the event `EAI:255`), the event condition read with the invoker (the victim) as target and the
    creature as source (`EAI:185`); the flags `.h:112-128` (`EFLAG_REPEATABLE` 0x01, `EFLAG_RANDOM_ACTION` 0x02,
    `EFLAG_CHECK_RESULT` 0x08, `EFLAG_PRECISE` 0x80).
  - `SC` = `src/game/ScriptCommands.cpp:1100-1260` (CAST_SPELL; `CF_AI_CAST_PATH` 0x4000 casts through `DoCastSpellIfCan` and
    the step fails exactly when it would); `SMh` = `src/game/ScriptMgr.h:2488-2512` (the cast flags).
  - `Cr` = `src/game/Objects/Creature.cpp`: `SaveRespawnTime` `Cr:2740` (returns for a creature without static spawn data);
    `Creature.h:889` `SetRespawnTime`, `:896` `SetRespawnDelay`.
  - `Cmd` = `src/game/Commands.cpp`: `.npc summon` `Cmd:10574` (`SummonCreature` at the GM's spot, `TEMPSUMMON_DEAD_DESPAWN`,
    no DB write); `.npc delete` `Cmd:10838` (a temporary summon is unsummoned, `Cmd:10896-10898`); `.npc info` `Cmd:3409`
    (mangos_string 539 "... Faction: %u ... Entry: %u ...", 541 "Health (base): %u. (max): %u. (current): %u.", 582 "SpawnTime:
    Full:%s Remain:%s"); `.die` `Cmd:2862`; `.damage` `Cmd:2986`; `.revive` `Cmd:3096`; `.npc aiinfo` `Cmd:10715`.
  - `TS` = `src/game/Objects/TemporarySummon.cpp:92` (a dead-despawn summon is unsummoned when its corpse goes; the corpse of a
    rank 3 boss lasts `Corpse.Decay.WORLDBOSS` 3600 s); `Object.h:1098-1099` (the `SummonCreature` defaults).
  - `Sp` = `src/game/Spells/Spell.cpp:8230-8320` (area targets: units not friendly to the caster that pass
    `IsValidAttackTarget`); `DBCStructure.h:370` `IsNeutralToAll`.
  - `Cond` = `src/game/Conditions.h` (the condition types: `LEVEL` 15, `IS_PLAYER` 28, `AND` -1, `OR` -2,
    `CONDITION_FLAG_REVERSE_RESULT` 0x1; no item-count-in-slots type, no pet-type type).
- **Rows** (fork/1181dev 168a3031d, the base world plus every dated update, read from files):
  - `ctb` = `sql/base/tw_world_creature_template.sql`, and `w0510` = `sql/database_updates/world/20260510092659_world.sql:11630`
    (a REPLACE of the same row): 50055 'Avatar of Pompa', display 40, level 63, 512000 hp, 120000 mana, armor 4426, faction 31,
    scale 2, rank 3, damage 2617-2818, attack power 312, attack time 1800, unit class 1, type 10, `type_flags` 4, `loot_id` 0,
    no gold, all resistances 30, `spell_list_id` 0, `ai_name` '', `movement_type` 1, `equipment_id` 50055,
    `mechanic_immune_mask` 617299803, `flags_extra` 0, `script_name` 'boss_avatar_of_pompa'.
  - `ceq` = `creature_equip_template` 50055: `equipentry1` 13262 (Ashbringer).
  - `st` = `spell_template` 23858, 16044, 8078, 20696, 21054 (base; one dated update sets 23858's `effectBonusCoefficient1`
    0.071).
  - `ft` = `faction_template` 31: faction 28 "Prey", all masks 0, friend factions 148 and 28, no enemies: neutral to all
    (yellow, attackable, never aggressive).
  - The searches that found nothing: no `creature` row with id 50055; no `game_event_creature` / `game_event_creature_data`;
    no `creature_ai_events`, `creature_spells` or `broadcast_text` for the boss; no text with "Pompa" in `broadcast_text`; no
    spell, script, item or gossip that summons 50055.
- **Lab rules** (memory): "Card plays like a player", "Cards run in parallel", "Card window rules", "Card Lua pitfalls + DST",
  "wait_for needs a melee hold", "Lead faction by content", "Cards single, mode-agnostic", "Alone only for global state",
  "No eyes clauses", ".modify hp sets max".

## 1. Inventory

### 1.1 Units, spells, texts

| Name | Id | Where | Role |
|---|---|---|---|
| Avatar of Pompa | 50055 | nowhere: no spawn, no summoner (S2, S3); `.npc summon 50055` only | the boss, `script_name` 'boss_avatar_of_pompa' |
| Cleave | 16044 | the victim (melee range, a next-swing spell) | weapon damage + 50 (+5 a level), chains to 10 |
| Thunderclap | 8078 | self, area (radius index 13, about 10 yd) | 24-26 nature (+1 a level), a 40 % slow, 10 s; a 1.5 s global cooldown (category 133) |
| Holy Nova | 23858 | self, area (radius index 18, about 15 yd) | 875-1125 holy to enemies; 1750-2250 heal to friends (the boss itself is open, 7.6) |
| Holy Smite | 20696 | the victim | 1350-1650 holy, a cast bar (cast time index 16, 1.5 s, 7.7), interruptible |
| Capture Soul | 21054 | self | a 70000 heal, instant, no global cooldown |
| "Who dares challenge the powerful Pompa!?" | (no row) | a yell at every aggro | the module's literal (`bp:64`) |
| "Behold the power of Pompa!" | (no row) | a yell after a qualifying kill | the module's literal (`bp:126`) |

The name "Pompa" elsewhere is not the module's: Don Pompa 12657 "The Impostor" (faction 11, no script); the items Pompa's
Scratching Stick 50243 and Pompa's Rubber Duck 51635. The number 50055 elsewhere is other things: item 50055, spell 50055
(Scarlet Charger), creature guid 50055 (entry 11824), gameobject guid 50055 (a Campfire, 179846), loot 50055 (S5).

### 1.2 The way in

There is none for a player. The boss has no spawn and nothing summons it (S2, S3): it is a GM-run event boss. The card does what
a GM does: `.npc summon 50055` at One's spot (a temporary summon, no DB write, `Cmd:10574`), and deletes it in the Restore
(`.npc delete`, `Cmd:10896-10898`). An aborted run leaves a live neutral boss until `.npc delete` or a world restart (a
temporary summon is not saved); the Setup's first premise clears a leftover.

The spot: open ground with nothing hostile in reach. The boss is neutral (faction 31) and never pulls by itself (F12), but its
Thunderclap and Nova hit every unit that is not its friend within 10-15 yd (`Sp`), so no other unit may be near. The default is
the Forgotten Coast in Feralas by Zorbin Fandazzle (guid 50014, entry 14637, faction 35, map 1, (-4378.62, 2327.33, 1.55)): no
other creature spawn within 120 yd but a World Trigger 104.5 yd off, one Campfire gameobject at Zorbin's feet. The card stands
40 yd from Zorbin (the side a lab point, 7.5). A level 60 is pulled from about 23 yd by a level 63: nothing hostile spawns near
(6.4).

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the module's startup line | `ldr:17` / `ldr:21` | none (not loaded) or `ldr:17` (Enable 0); a "Script not found" line for `boss_avatar_of_pompa` | the world log at start: a log read for the lab (6.7) | M | n/a | none |
| W2 | the AI class tells the worlds apart | the script's AI (`bp:191-203`) | rows today: AggressorAI (`ai_name` '', `Sel`); after R1: EventAI | Setup: `.npc aiinfo` on the summoned boss, recorded, and a premise per world: the script name on i1 / i2 / w2, not it on i3 / w1 (the in-card world proof, memory "Cards run in parallel") | M | D10 | po-avatar |
| W3 | the module unloaded while running | the AI stays on a live boss until it is summoned again | the rows from the next summon | none: `module unload` is a console command | U | D11 | none |
| W4 | one struct, one registered name: no dead code | `bp:35`, `bp:191-203` | n/a | none: reading | E | n/a | none |

### 1.4 The fight, "F"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| F1 | the aggro yell, at every aggro | `bp:57-65` | today none; R1 5502121 (AGGRO, repeatable, TALK 5502101) | the recorder: "Who dares challenge the powerful Pompa!?" (benilla, unverified) in a-1..a+2 and in b-1..b+2; exactly two in the card | M | D2 | po-avatar |
| F2 | Cleave at 3 s, then 6-12 s after each start | `bp:160-166` | today none; R1 5502125 | wire `start 16044 by 50055` first in a+2..a+4.5; each later 5..13.5 s after the one before; 2 to 5 lines in a+2..a+30 | M | D1 | po-avatar |
| F3 | Thunderclap at 4-8 s, then 7.5-12 s; its slow on One | `bp:169-175` | today none; R1 5502126 | wire `start 8078 by 50055` first in a+3..a+9.5; each later 6.5..13.5 s after the one before; `.list auras` on One at a+10.5 "id: 8078 " | M | D1 | po-avatar |
| F4 | Holy Nova at 8-12 s, then 8-14 s | `bp:151-157` | today none; R1 5502124 | wire `start 23858 by 50055`: none before a+7; at least one in a+7..a+30; each later 7..29.5 s after the one before (one skip allowed, F6) | M | D1 | po-avatar |
| F5 | Holy Smite at 10 s, then 9-12 s after each start; a 1.5 s cast bar | `bp:178-184` | today none; R1 5502127 | wire `start 20696 by 50055` first in a+9..a+11.5; each later 8..13.5 s after the one before; each start's `spell 20696 by 50055` 1..2.5 s after it | M | D1 | po-avatar |
| F6 | a Nova due during a Smite bar is dropped and re-rolled | `bp:153-154` with `CAI:354` | R1: CAST_SPELL with `CF_AI_CAST_PATH`, no `EFLAG_CHECK_RESULT` (fails while casting, re-rolled anyway) | none: not forced; F4's gap window holds one skip (item 3) | E | D8 | none |
| F7 | Cleave, Thunderclap and Smite due during a Smite bar wait for its end (tried on every update) | `bp:162`, `bp:171`, `bp:180` with `CAI:128` | R1: `EFLAG_CHECK_RESULT` with `CF_AI_CAST_PATH` (no cooldown on a failed try) | none: the +1.5 s upper edge of F2, F3 and F5 holds the wait | E | equal | none |
| F8 | melee, 1.8 s swings, no swing during a cast bar | `bp:186` | the same (AggressorAI and EventAI swing) | none: the Pull's wire line is the boss's attack start; swings not counted | E | equal | none |
| F9 | Holy Nova's heal effect on the boss itself | the spell (`st`) | the same spell | none: open (7.6); the K1 window is wide enough for it | U | equal | none |
| F10 | Nova and Thunderclap hit any non-friendly unit in 10-15 yd (neutral NPCs too) | the spells, `Sp` | the same | none: the spot keeps every other unit 40 yd off (1.2) | U | equal | none |
| F11 | no ability and no timer without a hostile target | `bp:147-148` | R1: TIMER_IN_COMBAT only | none: reading | E | equal | none |
| F12 | the boss never aggros by itself (faction 31, neutral to all) | `ft`; ScriptedAI does not attack a neutral unit in sight | the same template (AggressorAI and EventAI read the same faction) | Setup: no wire `attack start by 50055` from the GM-off mark to the Pull's act (a forbid ending on a `gps_probe`); `UnitAffectingCombat('target')` nil before the act | M | equal | po-avatar |
| F13 | `first_aggro` written, never read | `bp:46`, `bp:50`, `bp:59-62` | n/a | none: reading (item 5) | E | n/a | none |

### 1.5 The kill, the death and the life, "K", "B"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| K1 | Capture Soul when it kills a player of level 50+ with 10+ backpack items: a 70000 self heal | `bp:79-100`, `bp:124` | today none; R1 5502122 (KILL under 5502111, CAST 21054 self, `CF_AI_CAST_PATH`) | wire `start 21054 by 50055` in d-0.5..d+1.5; `UnitHealth('target')` (per cent) at d+0.5 minus h0 in 12..22 (70000 of 512000 is 13.7; a crit up to 20.5) | M | D3, D6 | po-avatar |
| K2 | the "Behold" yell with it | `bp:126` | today none; R1 5502122 (TALK 5502102) | the recorder: "Behold the power of Pompa!" (benilla, unverified) exactly once in d-0.5..d+2; none in a..a+30 (One under god does not die) | M | D2 | po-avatar |
| K3 | no heal and no yell for a player under level 50 or with fewer than 10 backpack items | `bp:87-97` | R1: the level gate (5502111) and the item gate (condition 110 in 5502115/5502116, update 20261118880000: closed, D6) | none: One is level 60 and the card fills his backpack; emptying a real backpack is not a card's act (DECISIONS 2) | U | D6 | none |
| K4 | a pet or a totem of level 50+ counts; a guardian, a charmed creature or any other unit does not | `bp:101-119` | R1 5502123 (KILL any victim under 5502120, update 20261118880000: closed, D7; conditions 111 pet or totem, level 50+, not a player) | none: no pet class in the party (4) | U | D7 | none |
| K5 | the yell comes even when Capture Soul is not cast (the boss mid-Smite) | `bp:124-126` | R1: the TALK step runs after a failed CAST step (the builder checks against `SC`) | none: the kill during a Smite bar is the rare edge (item 2, 7.9) | E | D9 | none |
| K6 | the respawn delay of 3-7 days, set at death | `bp:131`, `bp:139-141` | today: the summon's default; R1 5502128 (DEATH, random action: 3.5, 5 or 6.5 days, SET_RESPAWN_DELAY) | `.npc info` on the corpse at k+2: "SpawnTime: Full:" between 3 and 7 days (the format a lab point, 7.8) | M | D4, D5 | po-avatar |
| K7 | DRRS | `bp:134-137` | none | none: a summon has no spawn flags; never (item 6) | E | D12 | none |
| K8 | the respawn never acts: `SaveRespawnTime` returns for a summon; the corpse stays 1 h, then the summon is gone | `bp:141`, `Cr:2740`, `TS:92` | the same | none: the Restore deletes the corpse | E | D13 | none |
| K9 | death: one "dies" line | the core's kill | the same | exactly one "Avatar of Pompa dies." (benilla, unverified) in k..k+3; count the "dies" lines, not "You have slain" | M | equal | po-avatar |
| K10 | no loot, no gold | `ctb` (`loot_id` 0, gold 0) | the same | none: reading | E | equal | none |
| B1 | the evade at the victim's death; `Reset` re-arms the timers | `bp:48-55` (ScriptedAI's evade calls `Reset`) | EventAI re-arms its events at evade | none: the Rematch's second yell (F1) shows a fresh aggro, its timers are not judged | E | equal | none |

### 1.6 The data and the event, "S", "G"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| S1 | the template: level 63, 512000 hp, faction 31, scale 2, the Ashbringer, an immune mask | n/a | `ctb`, `w0510`, `ceq` | Setup premises: `.npc info` "Entry: 50055" and "Faction: 31" | E | equal | none |
| S2 | no `creature` row spawns 50055 | n/a | the base and every dated update | none: 6.2 | E | D13 | none |
| S3 | nothing summons it (spell, script, item, EventAI, gossip) | n/a | the same | none: 6.2 | E | D13 | none |
| S4 | no EventAI row, no spell list, no text for 50055 | n/a | the same (R1 adds them) | none: 6.3 | E | n/a | none |
| S5 | the name and number hits that are not the module's (1.1) | n/a | Don Pompa 12657, items 50243, 51635; the other tables' 50055 | none: reading | E | n/a | none |
| G1 | no `game_event` | n/a | no `game_event_creature` / `_data` row (there is no guid to name) | none: no `.event start`; the card's summon is the event's start and its `.npc delete` the stop | E | equal | none |

**The event in the lab:** the event is the summon. It starts inside the card (`.npc summon 50055`) and stops inside it
(`.npc delete` on the corpse in the Restore); nothing is left running. No world clock, no game event, no shared spawn: the card
needs nobody to stay off its world (memory "Alone only for global state"); two copies on one world would each summon their own
boss, but both would read `TargetByName('Avatar of Pompa')`, so the card runs "not with" another po-avatar on the same world.

### 1.7 Parity differences (D)

| D | What differs | C++ | Rows | Kind | Seen by |
|---|---|---|---|---|---|
| D1 | the four abilities | Cleave, Thunderclap, Nova, Smite on their timers | a plain melee boss | **rows wrong** (R1) | F2-F5 |
| D2 | the two yells | at every aggro; after a qualifying kill | nothing | **rows wrong** (R1) | F1, K2 |
| D3 | Capture Soul | a 70000 self heal on a qualifying kill | nothing | **rows wrong** (R1) | K1 |
| D4 | the respawn delay | 3-7 days | the summon's default | **rows wrong** (R1) | K6 |
| D5 | the respawn's spread | `urand(3, 6)` days + `urand(0, 24)` hours | R1: three values (3.5, 5, 6.5 days) | **accepted** (DECISIONS 4): K6's window holds both; never acts on a summon (K8); the exact core request: SET_RESPAWN_DELAY `datalong3` = a maximum, the delay `urand(datalong, datalong3)` | K6 |
| D6 | the 10-item gate | 10 items in the 16 backpack slots (item 1: meant as the equipment) | R1: condition 110 (10, 1) in 5502115/5502116 | **closed** by update 20261118880000 (was open, DECISIONS 2): equal on the card's path (One has 10+ in both places); the core request, now met: "a condition: the target player has at least `value1` items in the inventory slots of `value2` (0 = the backpack 23-38, 1 = the equipment 0-18)" | K1, K3 (U) |
| D7 | the pet branch | a pet or a totem, not a guardian, level 50+ | R1: conditions 111 (0 and 1) in 5502117-5502120 | **closed** by update 20261118880000 (was open, DECISIONS 3); the core request, now met: "a condition: the target is a pet of type `value1` (0 = summon or hunter pet, 1 = totem; a guardian never)" | K4 (U) |
| D8 | a Nova due during a Smite bar | dropped, re-rolled (`DoCast`) | R1: the same (`CF_AI_CAST_PATH`, no `EFLAG_CHECK_RESULT`) | **equal on both** by R1's layout | F6 (E) |
| D9 | the yell when Capture Soul fails | yelled | R1: yelled (the TALK step runs after a failed CAST step) | **equal on both** by R1's layout | K5 (E) |
| D10 | the rows on a C++ world | the script's AI | R1's EventAI rows inert (1.8) | **equal on both** by design | 1.8 |
| D11 | the module unloaded at run time | the live AI until the next summon | the rows from the next summon | **equal on both** by design | W3 (U) |
| D12 | DRRS | never (a summon has no spawn flags) | none | **equal on both** | K7 |
| D13 | no spawn, no summoner | GM-only | GM-only | **equal on both** (item 4 is a design note) | S2, S3, K8 |

### 1.8 Under the loaded module (what the rows do on a C++ world)

| Rows (R1) | Acts on a C++ world? | Why |
|---|---|---|
| `creature_template.ai_name` 'EventAI' on 50055 | no | the registered script wins in the AI selector (`Sel`); `ai_name` is read only without one |
| R1's `creature_ai_events` and `creature_ai_scripts` | no | read only by the EventAI, which the boss does not get |
| R1's `conditions` and `broadcast_text` | no | read only by R1's scripts |

Verdict: nothing doubles; R1 needs no "the C++ runs" gate. Unloading the module (or `Enable = 0`) hands the next summoned boss
to R1's EventAI.

## 2. Existing cards (read)

No flat card (`Claude outputs/karty/test/`) and no `test-cases/` card names Pompa, 50055 or `boss_avatar_of_pompa`, and none
uses 23858, 8078, 20696 or 21054. The name hits for "Avatar" are other bosses:

| Card(s) | What it is | Verdict |
|---|---|---|
| a30p5p, a30p5pc, a30p5pc1, a30p5pg, a30p5pgc, a30p5pw, a30p5pwc, ar10b, ar10b-d6 | Patchwerk ("Avatar of War" in its text) | keep: not this module |
| b85 | "drives the avatar" (a camera phrase) | keep: not this module |
| brd-emperor (and the BRD SHEET) | Avatar of Flame 15636 | keep: not this module |
| if-magni-fight (and the Ironforge SHEET) | Avatar 19135 | keep: not this module |
| si-colossus | "avatar" in its text | keep: not this module |
| wh-lords | uses Cleave 16044 by another boss (`start 16044 by 62784`) | keep, an overlap note: the same spell and the same wire line form; the entry tells them apart |

None is rewritten or deleted. No old twin exists to retire.

## 3. Gap classes (every E and U line)

| Class | Rows | Why not on a card |
|---|---|---|
| reading only | W4, F11, F13, K10, S4, S5 | code or data with no act to judge |
| covered by another check's window | F7, F8, B1 | a wait or a swing that F2-F5 and F1 already hold |
| a rare edge, not forced | F6, K5 | the Nova skip and the failed cast need a kill or a Nova inside a 1.5 s bar |
| no actor in the party | K4 | no hunter, warlock or shaman: no pet, no totem |
| destructive to force | K3 | needs One under level 50 or with an empty backpack |
| unreachable by design | K7, K8, S2, S3, G1 | no spawn, no spawn flags, no event |
| open in the lab | F9, F10 | the Nova's own heal and the neutral bystanders (7.6) |
| a console act | W3 | `module unload` is not a client act |
| data premises | S1 | a premise, not a mechanic check |

## 4. Party

One alone (the level 60 Human Paladin). Two (the warrior companion), Orko (Orc Warrior) and Rogo (Orc Rogue) are not needed: the
boss's only player-facing branches are "the victim" and "the killed player", both One. No one in the roster has a pet or a totem,
so K4 stays U. No grouped login.

How One survives: `.god on` and `.modify hp 500000` for the Setup, the Pull and the Fight; the Soul step is One's death on
purpose (`.god off`, `.modify hp 800`), then `.revive`, `.god on`, `.modify hp 500000` and `.repairitems`. `.god off` appears
only there, because One's death is that step's subject.

### 4.1 Character and faction

Lead faction: One (Alliance). The boss is neutral to everyone (`ft`: faction 31 "Prey", no enemy and no hostile mask), it
belongs to no faction's content, and nothing in the module reads the player's faction or race. Feralas's Forgotten Coast at
Zorbin is neutral ground. Any level 60 would do; One is the default lead for neutral content.

## 5. Card plan (1 card)

| Card | Folder | Lead | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|---|
| po-avatar | `Avatar` | One | i1 / i2 / w2 | i3 / w1 | Setup; Pull; Fight; Soul; Rematch; Kill; Restore | W2, F1-F5, F12, K1, K2, K6, K9 | about 2.5 min |

One card for both modes: no `-cpp` twin. The world proof is W2 (`.npc aiinfo`). Every clause expects the C++ value; the checks
the rows do not meet today carry a per-world `expect_fail` on i3 / w1 naming R1 (lifted when R1 is applied and its run is
green). No check reads a module defect of 8.2: those are recorded, not expect-failed.

Expected:
- C++: green.
- Rows today: the Setup (F12), the Pull and the "dies" count (K9) are green (AggressorAI attacks back and dies alike); F1-F5,
  K1, K2 and K6 are red, expect-failed on i3 / w1 by R1. After R1: green.

**Split across worlds:** yes. The card is one file run on a C++ world and on a rows world; the runs share nothing (each summons
its own boss). **Within one world:** "not with" another po-avatar (both read the boss by name, 1.6). **No cut into sub-cards**
(memory "Split cards for the lab"): the Soul and the Kill could be a second card (it would summon and pull again), but the whole is
under 3 min and a cut doubles the summon, the pull and the Restore; the default is one card (DECISIONS 1).

### 5.1 Card spec

Build it with a generator `test-cases/Pompa/po_cards.py` that copies, as they stand, the `.list auras` read `self_auras` /
`ult_has` of `test-cases/Stratholme/st_cards.py`, the chat recorder of `test-cases/Arathi-Highlands/ah_cards.py` (its event list
holds `CHAT_MSG_MONSTER_YELL`), the `gps_probe` of `test-cases/Blackrock-Spire/bs_cards.py` (`TargetUnit('player')` first, then
`.gps`, then a plain wait), the summon and `.npc delete` of `test-cases/Bloody-Coins/` and the wire reads (`attack start by`,
`start ... by`, `spell ... by`) of `test-cases/Nerubian-Overseer/no_cards.py`.

The card's `[card]`:
- `dungeon = "Pompa"`, `family = "po"`, `suites = ["Pompa"]`, `covers = ["modules/mod-wboss-pompa/"]`;
- `depends` = `core:modules/mod-wboss-pompa/`, the rows update of po-rows (once R1 has its dated update), and `trt:crates/trt/`;
- a header comment naming the C++ run (i1 / i2 / w2), the rows run (i3 / w1), the world proof (W2), the `expect_fail`s (R1 on
  i3 / w1) and the line `Lead faction: One (Alliance): the boss is neutral to all, no faction's content`;
- `trash` = none known (6.4), with the Pull's forbid on any other attacker.

Quotes cite the row ids. English text. No task ids in code comments.

Rules the card keeps:
- **Setup = the shortest legal way to the subject**: `.gm on`, `.god on`, one `.go creature 50014`, one `.go xyz` 40 yd off, the
  summon. No AoE clear: nothing is near (6.4). The summon is GM because there is no player way to the boss (1.2).
- **`.gm off` takes about 2 s to reach the client**: wait 2 s after it before any `seen` / `gone` check or any read of what a
  player sees. No quest is involved, so no `.quest status` read is needed.
- **benilla is the client**: the two yells, the "dies" line, the `.npc info` lines and "Mode GOD : [OFF]" as the client shows
  them are assumptions until a first run records them; every quote of a text says "benilla, unverified" until then (7.1).
- **A chat forbid needs a chat line in its window**: every step with a forbid ends with a `gps_probe` (`TargetUnit('player')`
  first) before its last mark. Windows close on the end mark.
- **No `wait_for` on a line one mode may never produce**: the yells and the four abilities never come on a rows world today;
  every window is a clock window from its mark. The only `wait_for`s are the boss's `attack start by 50055 on player` (both
  modes: AggressorAI attacks back) for marks `a` and `b`; One's death (mark `d`) is a Lua poll of `UnitHealth('player') <= 0`,
  which both modes reach.
- **Timer windows:** each C++ time `T` (from `bp`) is judged in `a+T-1 .. a+T+1.5`: the C++ fires on the first update past `T`;
  R1's precise EventAI timers fire on the same update; the 1.5 s upper edge holds both a wait behind a Smite bar (F7) and a rows
  spell-list tick of 1.25-1.35 s, if the R1 builder chooses a spell list for any ability (DECISIONS 8). The random gaps are
  judged as `min-1 .. max+1.5` between two lines.
- **Played like a player**: the pull and the fight (`AttackTarget()`), One's death to the boss's own hits, the second pull; GM
  only for the summon, god mode, the health pools, the reads, the boss's damage before the Soul (`.damage`), the kill (`.die`)
  and the Restore.
- **Every window hangs on a mark set by the act and ends inside its step.**
- **Count the "dies" lines** (exactly one), not "You have slain".

The card (played by One, 4.1):
- **po-avatar**. Lead faction: One (Alliance), because the boss is neutral to all and belongs to no faction's content.
  - Setup: `.gm on`, `.god on`; `.go creature 50014`, wait 5 s; a `gps_probe` (s0); `.go xyz` 40 yd from s0 on the open side
    (Lua-built from s0; the side a lab point, 7.5), wait 3 s. Premise: no Avatar of Pompa in reach (`TargetByName('Avatar of
    Pompa')` gives no target; a leftover of an aborted run: select it and `.npc delete`, FALLBACK). One: `TargetUnit('player')`,
    `UnitHealthMax('player')` recorded (h_one); the backpack read (`GetContainerItemLink(0, 1..16)`, n0); if n0 < 10,
    `.additem 25 <10 - n0>` (Worn Shortsword, not stackable) and the count read again: premise 10 or more (n_added recorded,
    7.4); `.list auras` on One without 8078 (`.unaura 8078` first, FALLBACK); `.modify hp 500000`. `.npc summon 50055`, wait
    1 s; `TargetByName('Avatar of Pompa')` (a frame late, then re-read); premises: alive, `.npc info` "Entry: 50055" and
    "Faction: 31"; `.npc aiinfo` recorded and its class as the world's premise (W2: the script name on i1 / i2 / w2, not it on
    i3 / w1). The chat recorder armed. `.gm off` (mark g); wait 2 s. F12: premise `UnitAffectingCombat('target')` nil; a forbid
    wire `attack start by 50055` in g..g+3, ending on a `gps_probe`. `forbid_err` from Setup.
  - Pull (mark `a`): `TargetByName('Avatar of Pompa')`, `AttackTarget()`; `wait_for` wire `attack start by 50055 on player`
    (10 s); its time is mark `a` (memory "wait_for needs a melee hold": One's own swing holds the melee). A forbid wire `attack
    start by` any other entry on player in a..a+30, ending on a `gps_probe`.
    - F1 (first): the recorder holds "Who dares challenge the powerful Pompa!?" in a-1..a+2 (`expect_fail` i3 / w1: R1).
  - Fight (F2-F5; every check `expect_fail` i3 / w1: R1), One swinging the whole time:
    - F2: wire `start 16044 by 50055` first in a+2..a+4.5; each later line 5..13.5 s after the one before; 2 to 5 lines in
      a+2..a+30.
    - F3: wire `start 8078 by 50055` first in a+3..a+9.5; each later line 6.5..13.5 s after the one before; `.list auras` on One
      at a+10.5 "id: 8078 " (a self read: `TargetUnit('player')`, the read, then `TargetByName('Avatar of Pompa')` and
      `AttackTarget()` again).
    - F4: wire `start 23858 by 50055`: none in a..a+7; at least one in a+7..a+30; each later line 7..29.5 s after the one before.
    - F5: wire `start 20696 by 50055` first in a+9..a+11.5; each later line 8..13.5 s after the one before; for each start, wire
      `spell 20696 by 50055` 1..2.5 s after it.
    - K2 (the negative): no "Behold the power of Pompa!" in a..a+30 (a forbid ending on a `gps_probe` at a+30).
  - Soul (K1, K2; mark `d`): at a+31: `StopAttack()`; the boss selected; `.damage 300000`; at a+32 h0 = `UnitHealth('target')`
    (per cent), premise 35..45. `TargetUnit('player')`; `.god off` (premise "Mode GOD : [OFF]", benilla, unverified);
    `.modify hp 800` (every hit of the boss but a Thunderclap kills); `TargetByName('Avatar of Pompa')`. A Lua poll every 0.1 s
    for `UnitHealth('player') <= 0`, at most 15 s: its time is mark `d`. At d+0.5 h1 = `UnitHealth('target')` (7.3).
    - K1: wire `start 21054 by 50055` in d-0.5..d+1.5; h1 - h0 in 12..22 (`expect_fail` i3 / w1: R1).
    - K2: exactly one "Behold the power of Pompa!" in d-0.5..d+2 (`expect_fail` i3 / w1: R1).
    - Then: `TargetUnit('player')`; `.revive`; `.god on`; `.modify hp 500000`; `.repairitems`; wait 3 s.
  - Rematch (F1 again; mark `b`): `TargetByName('Avatar of Pompa')`; a Lua poll until `UnitAffectingCombat('target')` is nil (the
    evade, at most 10 s); `AttackTarget()`; `wait_for` wire `attack start by 50055 on player` (10 s): mark `b`.
    - F1 (second): "Who dares challenge the powerful Pompa!?" in b-1..b+2; exactly two in the card (`expect_fail` i3 / w1: R1).
  - Kill (K6, K9; mark `k`): at b+3, the boss selected, `.die` (mark `k`).
    - K9: exactly one "Avatar of Pompa dies." in k..k+3 (benilla, unverified).
    - K6: `.npc info` on the corpse at k+2: "SpawnTime: Full:" between 3 and 7 days (`expect_fail` i3 / w1: R1; the format a
      lab point, 7.8).
  - Restore: `.gm on`; `TargetByName('Avatar of Pompa')`, `.npc delete` (the corpse, a temporary summon: unsummoned); wait 2 s;
    premise no target by that name. The added items removed: `.additem 25 -<n_added>` (7.4), the backpack count back to n0.
    `TargetUnit('player')`; `.unaura 8078`; `.modify hp <h_one>` (One's own max, read in the Setup); `.god off`. Nothing else to
    undo: no event, no quest, no spawn, no DB row.

## 6. Open checks (the lab, read-only)

Seven points (six SELECT groups and one log read). Answer per world in the port notes, then a
section 9.x here. Points 1, 2 and 4 decide whether a world can run the card.

1. The template and its equipment as each world has them (S1, the Setup's premises):
   ```sql
   SELECT `entry`, `name`, `level_min`, `rank`, `health_min`, `faction`, `scale`, `equipment_id`, `loot_id`, `spell_list_id`, `ai_name`, `script_name` FROM `creature_template` WHERE `entry` = 50055;
   SELECT * FROM `creature_equip_template` WHERE `entry` = 50055;
   SELECT `id`, `faction_id`, `faction_flags`, `our_mask`, `friendly_mask`, `hostile_mask` FROM `faction_template` WHERE `id` = 31;
   ```
   Expected: as `ctb` / `w0510`: faction 31, `loot_id` 0, `spell_list_id` 0, `ai_name` '', 'boss_avatar_of_pompa'; equipment
   13262; faction 28 with all masks 0.
2. No spawn, no event, no summoner (S2, S3, G1):
   ```sql
   SELECT `guid`, `map`, `position_x`, `position_y` FROM `creature` WHERE `id` = 50055;
   SELECT * FROM `game_event_creature` WHERE `guid` IN (SELECT `guid` FROM `creature` WHERE `id` = 50055);
   SELECT `id`, `command`, `datalong` FROM `generic_scripts` WHERE `command` = 10 AND `datalong` = 50055;
   SELECT `entry` FROM `spell_template` WHERE 50055 IN (`effectMiscValue1`, `effectMiscValue2`, `effectMiscValue3`) AND 28 IN (`effect1`, `effect2`, `effect3`);
   ```
   Expected: every set empty. A spawn on some world changes 1.2 (the card would `.go creature` it instead of summoning).
3. The boss's own rows (S4):
   ```sql
   SELECT `id` FROM `creature_ai_events` WHERE `creature_id` = 50055;
   SELECT `entry` FROM `creature_spells` WHERE `entry` = 50055;
   SELECT `entry`, `male_text` FROM `broadcast_text` WHERE `male_text` LIKE '%Pompa%';
   ```
   Expected: empty (until R1).
4. The summon spot (1.2, the Setup): Zorbin and what stands near him:
   ```sql
   SELECT `guid`, `id`, `map`, `position_x`, `position_y`, `position_z` FROM `creature` WHERE `guid` = 50014;
   SELECT c.`guid`, c.`id`, t.`name`, t.`faction`, c.`position_x`, c.`position_y` FROM `creature` c JOIN `creature_template` t ON t.`entry` = c.`id` WHERE c.`map` = 1 AND c.`position_x` BETWEEN -4500 AND -4260 AND c.`position_y` BETWEEN 2200 AND 2450;
   ```
   Expected: 50014 at (-4378.62, 2327.33, 1.55); in the box only 50014 and the World Trigger 50007. A hostile creature or a
   waypoint patrol in the box moves the spot (DECISIONS 10).
5. The R1 block is free (8.2):
   ```sql
   SELECT 'bt', `entry` FROM `broadcast_text` WHERE `entry` BETWEEN 5502101 AND 5502199
   UNION ALL SELECT 'cond', `condition_entry` FROM `conditions` WHERE `condition_entry` BETWEEN 5502101 AND 5502199
   UNION ALL SELECT 'cae', `id` FROM `creature_ai_events` WHERE `id` BETWEEN 5502101 AND 5502199
   UNION ALL SELECT 'cas', `id` FROM `creature_ai_scripts` WHERE `id` BETWEEN 5502101 AND 5502199
   UNION ALL SELECT 'gs', `id` FROM `generic_scripts` WHERE `id` BETWEEN 5502101 AND 5502199;
   ```
   Expected: empty on every world.
6. The spells as each world has them (1.1, F3-F5, K1):
   ```sql
   SELECT `entry`, `name`, `castingTimeIndex`, `rangeIndex`, `effectRadiusIndex1`, `effectRadiusIndex2`, `durationIndex`, `startRecoveryCategory`, `startRecoveryTime`, `effectBasePoints1`, `effectBasePoints2` FROM `spell_template` WHERE `entry` IN (16044, 8078, 23858, 20696, 21054);
   ```
   Expected: 20696 cast time index 16; 8078 radius 13, category 133 / 1500; 23858 radius 18; 21054 no global cooldown.
7. The world log at start (W1): which of `ldr:17` / `ldr:21` each world printed, and whether a "Script not found" line names
   `boss_avatar_of_pompa` on a rows world; the conf's `mod-wboss-pompa.Enable` per world.

## 7. Notes for the first runs, lab questions

1. **benilla texts are unverified**: the two yells (a monster yell in the chat frame), "Avatar of Pompa dies.", the `.npc info`
   lines 539 / 541 / 582 and "Mode GOD : [OFF]". The first run records them; the generator's quotes follow the record.
2. **`.gm off` visibility takes about 2 s**: the Setup waits 2 s after it; no quest, so no `.quest status`.
3. **The heal read (K1)**: whether `UnitHealth('target')` stays readable while One is dead, and how soon the evade's walk home
   restores the boss's health (if it does). h1 is read at d+0.5; if the evade has already healed the boss, the FALLBACK is
   `.npc info` "(current):" at d+0.3 against h0 read the same way (69000..71000 more, or about 105000 for a crit).
4. **The backpack**: the Lua read of `GetContainerItemLink(0, 1..16)`, whether `.additem` puts a new Worn Shortsword into the
   backpack before the bags (the C++ counts only the backpack), and whether `.additem 25 -n` removes them (FALLBACK: pick each up
   by Lua and `DeleteCursorItem()`).
5. **The spot**: which side of s0 is dry open ground (the coast), the `.go xyz` z, and whether the summon wanders
   (`movement_type` 1 on a summon). A wander does not break the card (One pulls it by `AttackTarget()`).
6. **Holy Nova**: whether its heal effect heals the boss itself (F9; K1's window holds 0.4 %), and whether Zorbin at 40 yd is out
   of reach (it is by the radius; F10).
7. **Holy Smite's cast**: the bar's length (1.5 s by index 16); F5's go window 1..2.5 s holds 1.5 s and 2 s.
8. **The respawn line**: how `.npc info` prints "SpawnTime: Full:" for 3-7 days (days and hours, or seconds); K6's parser
   follows the record. Rows today print the summon's default there.
9. **A kill during a Smite bar (item 2)**: the boss neither swings nor casts during its own bar, so the kill can land there only
   from a hit already in flight. A red K1 with the "Behold" yell and no `start 21054` is that case: read the wire, then rerun.
10. **A level 60 is pulled from about 23 yd** by a level 63: the boss itself never pulls (neutral, F12); the spot keeps every
    other unit away. The run is on map 1: event 152's map-0 console errors (02:00-03:00) do not touch it, but `forbid_err`
    still starts at the Setup.

## 8. Coverage check (Opus)

Independent inventory of the module (1 name, 1 struct, 6 hooks: the constructor, `Reset`, `Aggro`, `KilledUnit`, `JustDied`,
`UpdateAI`; 205 + 22 lines of C++, the README and the conf) against the world rows on fork/1181dev 168a3031d and the core AI,
spell and script code.

### 8.1 Every row to its card

Read by a card: W2, F1, F2, F3, F4, F5, F12, K1, K2, K6, K9 (po-avatar).

No card: M: W1 (log read, 6.7); E: W4, F6, F7, F8, F11, F13, K5, K7, K8, K10, B1, S1, S2, S3, S4, S5, G1; U: W3, F9, F10, K3,
K4.

### 8.2 Module defects and rows defects

The module defects are a fix on a branch off fork/1181dev (`fix/po-module`); none changes what the card judges on its path
(One at level 60 with 10+ backpack items and full gear, no pet, no kill inside a Smite bar).

1. **Medium.** `bp:89-97`: the 10-item gate counts the 16 backpack slots (`INVENTORY_SLOT_ITEM_START` .. `_END`, 23-38), not the
   equipment the variable `countOfEquippedItems` and the anti-exploit comment (`bp:67-70`) mean: a naked alt with a full backpack
   heals the boss, a geared player with an empty backpack does not. Fix: count `EQUIPMENT_SLOT_START` .. `EQUIPMENT_SLOT_END`
   (0-18). R1 cannot copy either (D6).
2. **Low.** `bp:124-126`: the "Behold" yell does not read the cast's result: a kill while the boss is mid-Smite yells with no
   heal. Fix: yell only on `CAST_OK` (or cast 21054 triggered, which also cannot fail on "casting").
3. **Low.** `bp:151-157`: Holy Nova by `DoCast` is dropped while a Smite bar runs and its timer re-rolled anyway, so a Nova gap
   can double (16-28 s). Fix: `DoCastSpellIfCan` and re-roll only on `CAST_OK`, as for the other three.
4. **Low (design).** No spawn, no summoner, no event (S2, S3, G1): the boss is GM-only, and `JustDied`'s respawn code
   (`bp:129-142`) never acts on a summon (`SaveRespawnTime` returns, `Cr:2740`; a dead-despawn summon never respawns, `TS:92`).
   Fix: if the boss is meant to be live content, a spawn row or a summoner; otherwise drop the respawn code (DECISIONS 7).
5. **Trivial.** `bp:46`, `bp:50`, `bp:59-62`: `first_aggro` is written and never read. Fix: drop it.
6. **Trivial.** `bp:134-137`: the DRRS `if` has no braces and its body is indented as if outside it; the behaviour is right.
   Fix: braces.
7. **Trivial.** `bp:64`, `bp:126`: the yells are hard-coded literals (`PMonsterYell`), not `broadcast_text` rows. Fix: text rows
   (R1 adds them, 5502101 and 5502102).
8. **Doc.** `bp:22`, `bp:67-70`: the comments are copied: "Cleave ... 1000-2000 damage", "75K heal" (21054 heals 70000), "the
   shadow bolt volley to heal Kazzak" (the boss has no volley; Kazzak's script). Fix: say what the code does.
9. **Doc.** `readme`: a task token in parentheses (no task names in code or docs of the module). Fix: drop it.

**No stored pointer, no dangling-pointer risk:** the AI holds four `uint32` timers and a `bool`; `KilledUnit` reads `victim`,
`affectedPlayer` and `creature` only inside the call. R1 keeps nothing either: the KILL event's invoker is the victim for the
event's own script, and no step remembers a unit.

- **R1 (high): the rows package `po-rows`** (ids **5502101-5502199**, checked free: `git grep` of `55021[0-9][0-9]` in `sql/`,
  `modules/` and `src/` on fork/1181dev 168a3031d: no hit (the `5502xxx` there end at 5502030, the Nerubian Overseer's landed
  rows; the next number is 5505024, a spell attribute value); the `test-cases/*/SHEET.md` on fork/tc/cards-new-way 0c95ec65a
  name no id in the block (the Nerubian Overseer's block 5502001-5502099 is below it); no `Claude outputs/d6-wip/` package names
  one (their highest `550xxxx` is 5501738); all below 16777215). What it writes:
  - `creature_template` 50055: `ai_name` 'EventAI' (`script_name` kept; inert on a C++ world, 1.8).
  - `broadcast_text` 5502101 "Who dares challenge the powerful Pompa!?" and 5502102 "Behold the power of Pompa!", chat type
    yell, language universal (as `PMonsterYell`).
  - `conditions`: 5502111 LEVEL 15 value1 50 value2 1 (50 or more); 5502112 IS_PLAYER 28 value1 0 with
    `CONDITION_FLAG_REVERSE_RESULT` (not a player); 5502113 IS_PLAYER 28 value1 1 (a player or player-owned); 5502114 AND -1 of
    5502111, 5502112 and 5502113.
  - `creature_ai_events` (creature 50055, all `EFLAG_PRECISE`):
    - 5502121 AGGRO 4, repeatable -> script 5502121: TALK 5502101 (F1);
    - 5502122 KILL 5 (players) under 5502111 -> 5502122: CAST_SPELL 21054 on self with `CF_AI_CAST_PATH`, then TALK 5502102
      (K1, K2; the TALK runs after a failed CAST, D9);
    - 5502123 KILL 5 with `EFLAG_KILL_ANY_VICTIM` under 5502114 -> 5502122 (K4, D7; DECISIONS 3);
    - 5502124 TIMER_IN_COMBAT 0, 8000/12000/8000/14000, repeatable, **no** `EFLAG_CHECK_RESULT` -> 5502124: CAST_SPELL 23858 on
      self with `CF_AI_CAST_PATH` (F4, F6, D8);
    - 5502125 TIMER_IN_COMBAT 3000/3000/6000/12000, repeatable, `EFLAG_CHECK_RESULT` -> 5502125: CAST_SPELL 16044 on the victim
      (target type 1) with `CF_AI_CAST_PATH` (F2, F7);
    - 5502126 TIMER_IN_COMBAT 4000/8000/7500/12000, repeatable, `EFLAG_CHECK_RESULT` -> 5502126: CAST_SPELL 8078 on the victim
      with `CF_AI_CAST_PATH` (F3, F7);
    - 5502127 TIMER_IN_COMBAT 10000/10000/9000/12000, repeatable, `EFLAG_CHECK_RESULT` -> 5502127: CAST_SPELL 20696 on the
      victim with `CF_AI_CAST_PATH` (F5, F7);
    - 5502128 DEATH 6, `EFLAG_RANDOM_ACTION`: action1 5502128, action2 5502129, action3 5502130 (K6).
  - `creature_ai_scripts` 5502121, 5502122, 5502124-5502127 as above; 5502128 / 5502129 / 5502130: SET_RESPAWN_DELAY with
    `datalong` 302400 / 432000 / 561600 (3.5 / 5 / 6.5 days) and `datalong2` 1 (D5).
  - Quest scripts: none (the module has no quest).
  - Every id checked free again by the package's own gate (`scripts/package_gate.py`) before its hand-off; the exact layout of
    each step (whether a failed CAST step lets the next step run, the condition's target for a KILL event) is the builder's,
    against `SC` and `EAI:185`.
  - **What rows cannot express here** and the exact core requests (none blocks R1):
    - the 10-item gate (D6): "a condition: the target player has at least `value1` items in the inventory slots of `value2`
      (0 = the backpack 23-38, 1 = the equipment 0-18)";
    - the pet branch (D7): "a condition: the target is a pet of type `value1` (0 = a summoned or hunter pet, 1 = a totem; a
      guardian never)";
    - the continuous respawn spread (D5): "SET_RESPAWN_DELAY `datalong3` = a maximum: the delay `urand(datalong, datalong3)`".
  - Post-check: on a rows world the boss yells, cleaves, claps, novas and smites on the C++ times, heals 70000 and yells at One's
    death, and sets its 3-7 day delay; po-avatar turns green on i3 / w1 and its R1 `expect_fail`s are lifted.

No other rows defect: the template's data is the C++'s (S1), the "Pompa" and 50055 hits elsewhere are other things (S5).

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | F1, K2 on no yell or a second one in a window; F2-F5 on no start line, one too early or a gap outside its window; F3 also on no 8078 aura; F12 on the boss attacking first; K1 on no 21054 start or a heal outside 12-22 %; K6 on a delay outside 3-7 days; K9 on zero or two "dies" lines |
| 2. GM-set vs played | (the character: 4.1) played: both pulls, the fight, One's death to the boss; GM-set: the hops, the summon (no player way, 1.2), god mode, the health pools, the backpack filler, the reads, `.damage`, `.die`, the Restore |
| 3. places a player cannot reach | the boss itself (no spawn): the GM summon stands in for the GM-run event (S2, S3) |
| 4. which world | W2: `.npc aiinfo` names the script on a C++ world and not on a rows world (a premise per world) |
| 5. shortcut kills | `.die` on the boss (512000 hp; `JustDied` runs as at a real kill); One's death is real (the boss's hits) |
| 6. anchored windows | the fight's windows hang on `a` (the boss's own attack line), the Soul's on `d` (One's death), the Kill's on `k`; clock windows only, no `wait_for` but the two attack lines |
| 7. scaled | none (the real timers; the health pools are One's, the boss's `.damage` only moves h0) |
| 8. what the card does not see | the E and U rows (section 3); the backpack-versus-equipment gate (item 1); the pet branch; the failed-cast yell; the Nova skip |
| 9. console errors | `forbid_err` from Setup; none expected on C++; on rows today "Script not found" is the start's, before the run |
| 10. staleness | `depends` = `core:modules/mod-wboss-pompa/`, the rows update of po-rows, `trt:crates/trt/` |
| 11. Setup does only its subject | two hops, the summon, the premises, `.god on`, the health pool, the backpack filler; no clear (nothing near), no event start |
| 12. the lead's faction | One (Alliance): the boss is neutral to all, no faction's content (4.1) |

## DECISIONS (for the reviewer; the default first)

1. One card or two.
   - Default: **one card** `po-avatar` (Fight, Soul and Kill in one run, about 2.5 min).
   - Alternative: `po-avatar-fight` and `po-avatar-soul` (each summons and pulls; the soul card judges K1, K2, K6, K9).
2. The 10-item gate (D6, K3, item 1).
   - Default: fix the module to count the equipment (0-18); R1 ships without the gate and files the item-count core request;
     the card gives One 10+ backpack items so it is green before and after the fix.
   - Alternative: keep the backpack count as the C++ has it and file the same core request for the backpack slots.
3. The pet branch (D7, K4).
   - Default: R1 includes 5502123 (player-owned, not a player, level 50+): pets and totems heal the boss as in the C++, and a
     guardian or a charmed creature does too until the pet-type core request lands.
   - Alternative: players only in R1 (no pet or totem heal) until the request lands.
4. The respawn spread (D5).
   - Default: accepted: three values (3.5, 5, 6.5 days) by `EFLAG_RANDOM_ACTION`; K6's window holds both; it never acts on a
     summon.
   - Alternative: the core request (SET_RESPAWN_DELAY `datalong3` maximum) and R1 uses `urand`.
5. The Nova skip (F6, item 3).
   - Default: keep the C++ as it is; R1 copies it (no `EFLAG_CHECK_RESULT`).
   - Alternative: fix the module (`DoCastSpellIfCan`, re-roll on `CAST_OK`) and R1 adds `EFLAG_CHECK_RESULT` in the same package.
6. The yell on a failed Capture Soul (K5, item 2).
   - Default: keep the C++ as it is; R1 copies it (TALK after the CAST step).
   - Alternative: fix the module (yell on `CAST_OK`) and R1 gates the TALK on the cast in the same package.
7. The boss's place in the world (item 4).
   - Default: leave it GM-only (a GM-run event boss), the card summons it; the respawn code stays as dead weight.
   - Alternative: give it a spawn or a summoner (a decision for the owner, through the reviewer), and the card moves to
     `.go creature`.
8. The rows timers.
   - Default: precise EventAI timers (equal to the C++ within one update).
   - Alternative: a spell list for the four abilities (ticks of 1.25-1.35 s; the windows hold it; the Nova skip and the
     wait-behind-a-bar then follow the list's own rules and need a lab look).
9. Module defects 1-9.
   - Default: items 1, 5, 6, 8 and 9 fixed on `fix/po-module` (no behaviour on the card's path changes); items 2, 3 and 4 notes
     (DECISIONS 5-7).
   - Alternative: fix all; each behaviour change copied into R1 in the same package.
10. The summon spot.
    - Default: the Forgotten Coast, 40 yd from Zorbin Fandazzle (guid 50014), if 6.4 finds nothing hostile there.
    - Alternative: a lab point 231 picks on open ground with no unit within 40 yd.

## Counts

34 mechanic rows: M 12, E 17, U 5. 11 of the 12 M are read by the card; W1 has none (a log read).

| Class | Rows |
|---|---|
| M (12) | W1, W2, F1, F2, F3, F4, F5, F12, K1, K2, K6, K9 |
| E (17) | W4, F6, F7, F8, F11, F13, K5, K7, K8, K10, B1, S1, S2, S3, S4, S5, G1 |
| U (5) | W3, F9, F10, K3, K4 |

D: 13:

| Class | Count | D |
|---|---|---|
| rows wrong | 4 | D1, D2, D3, D4 |
| open | 0 | none (D6, D7 closed by update 20261118880000) |
| accepted | 1 | D5 |
| equal on both | 6 | D8, D9, D10, D11, D12, D13 |

Module defects: 9 items: medium 1 (item 1, the backpack count), low 3 (items 2-4), trivial 3 (items 5-7), doc 2 (items 8, 9). No
stored pointer. Rows defects: 1 (R1 high). Rows wip: **needed** (R1, one package `po-rows`, ids 5502101-5502199, no quest
scripts; three optional core requests: an item-count condition, a pet-type condition, a respawn range).

Old cards: none of the module's; 14 cards with a name hit keep (other Avatars, Patchwerk's text, a camera phrase), one with an overlap note
(wh-lords, Cleave 16044) (section 2).

Open checks: 7 (6.1-6.7).

New cards: 1, led by One (Alliance):

| Folder | Cards |
|---|---|
| `Avatar` | po-avatar |
