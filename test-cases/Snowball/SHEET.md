# Snowball (map 813, Winter Veil Vale, the world boss 50112): the audit sheet

Opus 5.5 (the coverage check of the event module). Same structure as `test-cases/Nerubian-Overseer/SHEET.md` (the boss-fight
event sheet) and `test-cases/Bloody-Coins/SHEET.md`, with the corrections of `test-cases/Nerubian-Overseer/REVIEW-cards.md`
baked in. the owner’s rule: an event is done like a dungeon, by its module and not by the flat cards; measure the C++ first,
then make the rows identical (rows that differ from the C++ are a rows defect unless the C++ is proven wrong). Row ids (F7,
K1 ...) are cited in the quotes of the cards to be generated; D-numbers are the parity differences of section 1.7.

It covers the whole module `modules/mod-wboss-snowball`: **one struct and one registered name**, `boss_xmas_wolf` (`bsb:288-300`,
a `GetAI`), the AI of the world boss **Snowball 50112** ("Greatfather Winter's Little Pet", level 63 elite boss, 817056 hp,
faction 7), spawned once as guid **2573642** in Winter Veil Vale (map 813). No struct is left without a name: **no dead code**
but one unused enum value (`SPELL_SUMMON_ICE_BLOCK` 28535, its cast commented out, `bsb:272`). In a fight it times seven things
(`bsb:134-284`):
- **the ice lock**: at 15 s, then every 20-35 s of unfrozen fight, Ice Lock 22856 on itself (a stun) and the emote "Snowball
  starts to rest in his cozy ice block."; while frozen **every timer stops** and it heals **1 % of its maximum a second**; it
  unlocks when its health passes 99 % (then **Mass Frostbolt** 28479) or after **6 fire hits** (then **Frost Reflector**
  23131; the next lock needs `urand(6, 18)` fire hits);
- **the frost counter**: 30 landed frost spells from anyone but itself, while it has no Berserk, give the emote "Snowball doesn't
  like others throwing ice at him." and **Berserk** 28498 by `AddAura` (+500 % damage, a Frostbolt 28479 every 2 s);
- **Frost Breath** 22479 on the victim at 3 s, then every 6-16 s;
- **the snowball knock** 25677 on a random threat-list **caster** (`Unit::IsCaster`) at 2 s, then every 1.5 s;
- **Blizzard** 26607 on a random threat-list caster at 4 s, then every 8 s;
- **the mana check** every 3 s: a threat-list caster within 8 yd gives the emote "Snowball becomes irritated with mana." once,
  then **Crowd Pummel** 10887 and "Snowball senses magicians reek of mana." at every later check;
- **the block event** at 22 s, then every 24-42 s: Frost Nova 30094 around it, and every living non-GM player within 50 yd who
  is not its victim and stands more than 6 yd off gets the root of Frost Nova 865 by `AddAura`, a sound only he hears, and an
  **Ice Block 181247** 4 yd in front of him that lasts until the next block event is due.

At death it sets its respawn to a random **5-6 hours** (`bsb:84-97`, the same range as the spawn row's). **The module is an
event in name only.** It hooks no `game_event`: no `game_event_creature`, pool or linking row names guid 2573642 or entry
50112, the Feast of Winter Veil (event 2) and its Gifts (event 21) tie nothing in map 813, and no `GameEventScript` exists for
it. No card needs `.event start` (1.6). **No stored pointer:** the player list of the block event lives inside one update and the
ice blocks are owned by the core's object list, so no dangling-pointer risk (8.2).

**Count:** 44 mechanic rows: M 18, E 20, U 6 (17 M read by the cards; W1 is a log read for the lab). **Cards: 2** new, prefix
**`sb-`** (`sn-` is taken: `test-cases/Stonetalon-Mountains/sn_cards.py` and its `sn-piznik-*` cards; `sb-` and `sb_cards.py`
are free in `test-cases/` and in the flat cards; DECISIONS 1): **sb-lock** (One and the bystander Two) and **sb-caster** (One
alone, a caster). No old card covers the module (section 2). **Rows today** (fork/1181dev **00a25cb4a**, the base world and every
dated update up to 20261118770000): 50112 has `ai_name` '', `spell_list_id` 0 and `script_name` 'boss_xmas_wolf', no
`creature_ai_events`; on a rows world the boss is a plain melee mob: no lock, no heal, no emotes, no breath, no knock, no
Blizzard, no Pummel, no Frost Nova, no ice block, no Berserk. **A rows wip package is needed** (R1, section 8.2; free ids
**5502301-5502399**; no quest script). **D: 14** (rows wrong 1, module wrong 1, open 6, equal on both 6). **Module defects: 9
items** (low 4, trivial 4, doc 1). **Rows defects: 3** (R1 high; R2 and R3 low, not the module's). **Lead faction (4.1):** One,
the level 60 Human Paladin (Alliance): the boss is faction 7 (neutral to both sides) and its quest giver faction 35, neutral
content.

Research only: no run, no MySQL, no lab, no trt.exe. Live-only facts are open checks in section 6; lab questions in section 7.
Sources:

- **C++** = `modules/mod-wboss-snowball/` on fork/1181dev **00a25cb4a** (the module's last commit **bfc12d0a1**), read by
  `git show`. This worktree is tc/sn-sheet off fork tc/cards-new-way 0c95ec65a. 302 + 22 lines of C++, the README and the conf:
  - `bsb` = `src/boss_snowball.cpp` (302):
    - `bsb:7-24` the enum: `SPELL_ICE_LOCK` 22856, `SPELL_FROST_REFLECTOR` 23131, `SPELL_MASS_FROSTBOLT` 28479,
      `SPELL_FROST_BREATH` 22479, `SPELL_SUMMON_ICE_BLOCK` 28535 (unused), `SPELL_FROST_NOVA` 865, `SPELL_FROST_BERSERK` 28498,
      `SPELL_CROWD_PUMMEL` 10887, `SPELL_KNOCK_SNOWBALL` 25677, `SPELL_BLIZZARD` 26607, `SPELL_FROST_NOVA_DMG` 30094,
      `SOUND_FROST_WARD_TARGET` 3075, `GAMEOBJECT_ICE_BLOCK` 181247.
    - `bsb:26` `struct boss_xmas_wolfAI : public ScriptedAI`; the constructor calls `Reset()`; `bsb:33-46` seven timers, the
      fire and frost counters, `isFrozen`, `castersNearAnnouncedTimes`.
    - `SetDefaults` `bsb:48-63`: IceBlock 15000, Heal 1000, Frost_Breath 3000, Block_Event 22000, Kick 3000, Knock 2000,
      Blizzard 4000; `requiredFireHits` 6, `requiredFrostBerserkHits` 30, every counter 0, `isFrozen` false.
    - `Aggro` `bsb:65-67` and `KilledUnit` `bsb:80-82`: empty. `Reset` `bsb:69-73`: `SetDefaults()` and `RemoveIceLock()`.
      `JustRespawned` `bsb:75-78`: `SetDefaults()`.
    - `JustDied` `bsb:84-97`: `urand(5 * HOUR, 6 * HOUR)` (`bsb:86`); the DRRS `if` `bsb:89-90` **without braces, its body
      commented out** (`bsb:92`), so the `if` now guards `SetRespawnDelay` (`bsb:94`); `SetRespawnTime` and `SaveRespawnTime`
      (`bsb:95-96`) always run (item 1).
    - `RemoveIceLock` `bsb:99-106`: `RemoveAura(22856)` on effect indexes 0, 1 and 2 (22856 has effect 0 only), `isFrozen` false.
    - `SpellHit` `bsb:108-132`: while frozen, a spell of school fire counts; at the requirement `RemoveIceLock`, the next
      requirement `urand(6, 18)`, `DoCast(self, 23131)` (`bsb:110-120`); a spell of school frost from a caster that is not the
      boss, while it has no 28498, counts; at 30 the emote, the counter to 0, `AddAura(28498)` (`bsb:122-131`).
    - `UpdateAI` `bsb:134-284`: the frozen branch `bsb:136-156` (every 1000 ms: health percent <= 99 -> `SetHealthPercent(+1)`,
      else `RemoveIceLock` and `DoCast(self, 28479)`; then **return**: no target pick, no other timer, no melee); no victim ->
      return `bsb:159-160`; the lock `bsb:162-177` (`currentFireHits` 0, `DoCast(self, 22856)`, `urand(20000, 35000)`,
      `isFrozen` true, the emote); the knock `bsb:179-197` (`SelectAttackingTarget(RANDOM, 0)`; a caster -> `DoCastSpellIfCan`
      and 1500, else 200); Frost Breath `bsb:199-207` (`DoCast(victim)`, `urand(6000, 16000)`); the mana check `bsb:209-230`
      (`GetHostileCasterInRange(0, 8)`; the first time the "irritated" emote, later `DoCastAOE(10887)` and the "senses" emote;
      3000 either way); Blizzard `bsb:232-250` (a random caster -> `DoCast` and 8000, else 150); the block event `bsb:252-281`
      (`DoCastAOE(30094)`, `GetPlayersWithinRange(players, 50)`, the next interval `urand(24000, 42000)` drawn **before** the
      loop, the filter `bsb:263`, `AddAura(865)`, the spot `GetSafePosition` + 4 yd along the **player's** facing `bsb:267-271`,
      `PlayDirectSound(3075, player)`, `SummonGameObject(181247, ..., Block_Event_Timer / 1000, true)` `bsb:274`);
      `DoMeleeAttackIfReady` `bsb:283`.
    - `bsb:288-300` the registration: `newscript->Name = "boss_xmas_wolf"`, `GetAI`.
  - `ldr` = `src/mod_wboss_snowball_loader.cpp` (22): `ldr:15` reads `mod-wboss-snowball.Enable` (default true); `ldr:17`
    "[mod-wboss-snowball] disabled by mod-wboss-snowball.Enable -- no script registered"; `ldr:20`
    `AddSC_boss_xmas_wolf()`; `ldr:21` "[mod-wboss-snowball] Snowball's scripts registered from the module".
  - `conf` = `conf/mod-wboss-snowball.conf.dist`: `Enable = 1`.
  - `readme` = `README.md`: taken from `src/scripts/events/boss_snowball.cpp`; "unloaded ... the core gives the creatures their
    `ai_name`"; it carries a task token in parentheses (item 9).
- **Core** (fork/1181dev 00a25cb4a, `src/game/`):
  - `Cr` = `Objects/Creature.cpp`: `m_respawnDelay = data->GetRandomRespawnTime()` at load `Cr:1909` (one draw per load),
    `SetDeathState` `Cr:2143` (the respawn time from that delay), `IsImmuneToSpell` `Cr:2376` (a self cast skips the mechanic
    mask: the self-stun lands on a stun-immune boss), `GetHostileCasterInRange` `Cr:3677` (the first threat-list unit that
    `IsCaster` and is in range).
  - `U` = `Objects/Unit.cpp`: `Kill` `U:1086` (`SetDeathState(JUST_DIED)` before `AI()->JustDied`, so the C++ respawn time
    overrides the spawn's), `IsCaster` `U:11305` (casting a non-melee spell; else by class: Mage, Priest, Hunter, Warlock
    always; Warrior, Rogue never; Shaman without 17364; **Paladin only with spell 20216**; Druid with 24858 or 18562),
    `AddAura` `U:11382` (the aura effects only: no cast, no spell packet, no damage effect), the owned game objects removed when
    the unit leaves the world `U:8968`.
  - `Sp` = `Spells/Spell.cpp:1673`: `AI()->SpellHit(m_caster, m_spellInfo)` runs only for a unit hit with `SPELL_MISS_NONE`:
    a full resist, a miss, an immune or a reflected spell does not count.
  - `Obj` = `Objects/Object.cpp`: `SummonGameObject` `Obj:2274` (attached to the summoner: owned, not spawned by default, gone
    after its respawn time), `PlayDirectSound` `Obj:2568` (to that player only), `MonsterTextEmote` `Obj:3214` (a
    `CHAT_MSG_MONSTER_EMOTE` from the boss at the text-emote listen range: 25 yd by default, 40 in the shipped conf).
  - `SAI` = `AI/ScriptedAI.cpp:258` `GetPlayersWithinRange` (every player in range, GMs too: the module filters GMs itself).
  - `SS` = `src/scripts/spells/spell_special.cpp`: `spell_snowball_knockback` on 25677 (bound by update 20260721013813): the
    knockback runs only when the caster is not a player (the boss's knock does throw).
  - `Cmd` = `Commands/Commands.cpp`: `.aoedamage` `Cmd:2954` (every attackable unit in range, the neutral boss too: not used),
    `.damage` `Cmd:2986` (the selected unit, the AI's `DamageTaken` first, flat damage), `.cast` `Cmd:5097` (`.cast <id>
    [triggered]` at the selection), `.die`, `.npc info` (the respawn line, string 582), `.respawn`, `.god`.
  - `SMh` = `ScriptMgr.h`: the commands (TALK 0, REMOVE_AURA 14, CAST_SPELL 15, PLAY_SOUND 16 with `SF_PLAYSOUND_ONLY_TO_TARGET`,
    START_SCRIPT 39, SET_PHASE 44, START_SCRIPT_FOR_ALL 68, ADD_AURA 74, SUMMON_OBJECT 76, SET_HEALTH 94 with
    `SET_HEALTH_RAISE_PERCENT` 3, COMBAT_HOLD 106 with `COMBAT_HOLD_PAUSE_TIMERS` 0x1 and `COMBAT_HOLD_NO_SELF_EVADE` 0x4,
    REMEMBER_UNIT 107, SET_OBJECT_DATA 114, SET_EVENT_TIMER 115), the target types (4 random hostile, 31 remembered, 36
    `TARGET_T_UNIT_PASSING_CONDITION` with `UPC_THREAT_LIST`, `UPC_RANDOM`), the positions (6 `SCRIPT_POSITION_POLAR_TARGET`).
  - `Cnd` = `Conditions.h`: AURA 1, IS_PLAYER 28, DISTANCE 38 (Value3 0x1 on the ground plane), HEALTH_PERCENT 41, IS_ALIVE 46,
    SOURCE_SELECTS_TARGET 67, OBJECT_DATA 71, UNITS_PASSING_CONDITION 80, PLAYER_STATE 90 (0 = GM), IS_CASTER 105 (the very
    `Unit::IsCaster`), CHANCE_FRACTION 108 (Value1 in Value2, exact).
  - `EAI` = `AI/CreatureEventAI.cpp`: `SpellHit` `EAI:1678` (HIT_BY_SPELL 8: spell id 0 = any, `GetSchoolMask(School) &
    mask`), the hold pause `EAI:1896` (`COMBAT_HOLD_PAUSE_TIMERS` stops the timer pass only; `SpellHit` events still run).
- **Rows** (fork/1181dev, read as files):
  - `ctb` = `sql/base/tw_world_creature_template.sql` and `w0510` = `sql/database_updates/world/20260510092659_world.sql:11665`
    (REPLACE): 50112 'Snowball', subname "Greatfather Winter's Little Pet", level 63, rank 3, health 817056, mana 128821, armor
    5200, faction 7, scale 3.2, damage 1920-2456, `base_attack_time` 2200, holy, nature, shadow and arcane resistance 30,
    **frost 100, fire 0**, `auras` '26000' (Snowball Cloud, a dummy aura), `mechanic_immune_mask` 2798337883 (root, snare,
    stun, interrupt and more), `movement_type` 1, `loot_id` 50112, `spell_list_id` 0, `ai_name` '', `script_name`
    'boss_xmas_wolf'. No `creature_ai_events`, `creature_addon` or `creature_spells` row.
  - `cre` = `sql/base/tw_world_creature.sql`: guid **2573642**, id 50112, map 813, (-3236.91, 958.555, 84.3803), o 6.24726,
    `spawntimesecs` 18000-21600 (5-6 h), wander 5, `movement_type` 1, `spawn_flags` 0. 24 Abominable Snow Yetis 61135 (level
    58-60, faction 24, hostile, 3198-3296 hp, detection 18, respawn 300 s, wander 8) stand around it: guid 2573778 at 20.3 yd
    (bearing -74 degrees), 2573948 at 37.8 yd (38), 2573779 at 40.8 yd (-177), 2573947 at 41.4 yd (-130), 2573946 at 49.1 yd,
    2573787 at 52.2 yd, the rest beyond 60 yd.
  - `ft` = `faction_template` 7: no friend or enemy masks (neutral to every player; it must be attacked first); 35 friendly to
    all.
  - `lt` = `creature_loot_template` 50112 (base): reference 150112 (100 %, group 0), reference 30171 (100 %, group 1, two
    picks), item **51249** 'Snowball' (60 %, group 2: a riding item, spell 46499). `w0813` = `20260813194016_world.sql:22-24`
    inserts the same three keys again with a plain INSERT (R3).
  - `qt` = quest **50330** 'Peace Comes at a Price' (`u0507` = `20260507165648_world.sql:6726`, REPLACE): raid quest, level 60
    (min 40), "Defeat Snowball" (50112 x1), reward item 93080 'Sack of Winter Veil Presents' (its loot holds 51249 at 16.67 %),
    6667 XP, 40002 copper; texts in `20260511154529_world.sql:31784-31787`. Giver and ender **Gremm Tuskteeth** 50649 (guid
    2573559, map 813 (-2723.8, 1162.67, 45.33), faction 35). No `game_event_quest` row; no quest start or end script.
  - `gt` = `game_tele` 865 'winterveilvale' (map 813, (-2653.06, 1117.36, 54.91)). No `areatrigger_teleport` or
    `spell_target_position` leads to map 813. The only player way in is **Frosty 50661** (`npc_frosty`,
    `modules/mod-miscellaneous/src/random_scripts_1.cpp:1453-1467`, a gossip teleport to (-2568.90, 1193.84, 62.63)), and
    50661 has **no spawn** on fork/1181dev (R2).
  - `gob` = `gameobject_template` 181247 'Ice Block' (type 5, display 6752, no data, no script; also Sapphiron's in
    mod-naxxramas).
  - `st` = `sql/base/tw_world_spell_template.sql` (no dated update touches these but the script name on 25677): 22856 Ice Lock
    (frost, a stun aura on self, infinite), 23131 Frost Reflector (frost, reflect frost spells 100 %, self, about 5 s), 28479
    Frostbolt (frost, 2550-3450 and -50 % speed, an area around the caster, about 4 s), 22479 Frost Breath (frost, a cone, 657-843
    and slows), 28535 Summon Ice Block (summons 181247; unused), 865 Frost Nova rank 1 (frost, a root, about 8 s), 28498
    Berserk (physical, +500 % damage, a periodic trigger of 28479 every 2 s, +25 % scale), 10887 Crowd Pummel (physical, weapon
    damage, an interrupt, a knockback, around the caster), 25677 Snowball (physical, knockback, single target), 26607 Blizzard
    (frost, a persistent area at the target, 1388-1612 every 2 s, about 10 s), 30094 Frost Nova (frost, 694-806 and a root
    around the caster), 26000 Snowball Cloud (dummy). The lab spells: 2136 Fire Blast rank 1 (fire, instant), 116 Frostbolt
    rank 1 (frost), 1020 Divine Shield (holy, an immunity), 20216 "[Deprecated] Divine Favor". The radii and durations read
    from the 1.12 index tables are from memory: unverified (open check 6.3).
  - `bt` = `broadcast_text` (base and every update): none of the four emote texts exists; R1 adds four.
  - Base tables cited by name: `game_event`, `game_event_creature`, `game_event_gameobject`, `game_event_quest`,
    `pool_creature`, `conditions`, `generic_scripts`, `gossip_menu`, `npc_vendor` (none names 50112, 2573642, 181247 or 50330).
- **Old cards:** trt `Claude outputs/karty/test/*.toml` and every `test-cases/**` card on fork/tc/cards-new-way (section 2).

## 1. Inventory

### 1.1 Units, spells, texts (map 813)

| Unit / object | Id | Where | Role |
|---|---|---|---|
| Snowball | 50112, guid 2573642 | (-3236.91, 958.56, 84.38), wanders 5 yd (`cre`) | the boss, `script_name` 'boss_xmas_wolf' |
| Abominable Snow Yeti | 61135, 24 spawns | around the boss, the nearest at 20.3 yd | hostile trash, not the module's |
| Gremm Tuskteeth | 50649, guid 2573559 | (-2723.8, 1162.67, 45.33) | the quest 50330's giver and ender |
| Frosty | 50661 | nowhere | the teleporter into the vale (mod-miscellaneous), unspawned (R2) |
| Ice Block | 181247 | 4 yd in front of each blocked player | the block event's object |
| Ice Lock | 22856 | self | the lock (a stun) |
| Frost Reflector | 23131 | self | after a fire unlock |
| Frostbolt ("mass") | 28479 | self, area | after a heal unlock, and every 2 s under Berserk |
| Frost Breath | 22479 | the victim | a cone |
| Snowball | 25677 | a random caster | a knockback |
| Blizzard | 26607 | a random caster | a persistent area |
| Crowd Pummel | 10887 | self, area | interrupt and knockback |
| Frost Nova | 30094 | self, area | the block event's damage |
| Frost Nova | 865 | `AddAura` on each blocked player | the root |
| Berserk | 28498 | `AddAura` on self | after 30 frost hits |
| the four emotes | (no row) | `CHAT_MSG_MONSTER_EMOTE` from the boss | the module's literals (`bsb:127`, `bsb:171`, `bsb:216`, `bsb:221`) |

### 1.2 The way in

No player way into map 813 exists on fork/1181dev: the teleporter Frosty 50661 is not spawned (R2) and no area trigger or
spell leads there (`gt`). A GM hop (`.go creature 2573642`, or `.tele winterveilvale` and a walk) is therefore the shortest legal
way in, and the cards use it (5.1). The boss is neutral (faction 7): it never pulls; One attacks it. The yetis are hostile and
pull a level 60 from about 23 yd; the nearest (2573778) stands 20.3 yd south of the spawn and three more within 42 yd, so the
Setup kills those four (GM on) and the fight is held on the open east side (bearing 0 degrees, the nearest remaining yeti more
than 45 yd away). They respawn after 300 s, longer than either card's fight.

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the module's startup line | `ldr:17` / `ldr:21` | none (not loaded) or `ldr:17` (Enable 0); a "Script not found" line for `boss_xmas_wolf` | the world log at start: a log read for the lab (6.7) | M | n/a | none |
| W2 | the AI class tells the worlds apart | the script's AI (`bsb:288-300`) | rows today: the default melee AI (`ai_name` ''); after R1: EventAI | Setup: `.npc aiinfo` on the boss, recorded, and a premise per world: the script name on i1 / i2 / w2, not it on i3 / w1 | M | D9 | sb-lock, sb-caster |
| W3 | the module unloaded while running | the AI stays on the live boss until it is reloaded | the rows from the next load | none: `module unload` is a console command | U | D10 | none |
| W4 | one struct, one registered name; `SPELL_SUMMON_ICE_BLOCK` 28535 is an unused enum value, not code | `bsb:26`, `bsb:288-300`, `bsb:272` | n/a | none: reading | E | n/a | none |

### 1.4 The fight, "F"

Times are from the boss's first update with a victim (mark `a`, 5.1). A C++ timer `T` fires on the first update after `T` ms of
updates with a victim **and not frozen** (the frozen branch returns before every timer, `bsb:136-156`). R1 copies each with an
`EFLAG_PRECISE` EventAI timer and pauses the timer pass for the lock with COMBAT_HOLD 0x1 (`EAI:1896`), so the same updates
count.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| F1 | Frost Breath 22479 on the victim at 3 s, then every 6-16 s | `bsb:199-207`, `st` | none (R1: TIMER_IN_COMBAT 3000/3000/6000/16000, precise, CAST_SPELL on target 1) | sb-lock Fight: wire `spell 22479 by 50112` first in a+2..a+4.5; the next one 6..17.5 s of unfrozen time later (the gap minus the frozen span between them) | M | D1 | sb-lock |
| F2 | the lock at 15 s: Ice Lock 22856 on itself and the emote "Snowball starts to rest in his cozy ice block." | `bsb:162-172`, `Cr:2376` | none (R1: TIMER_IN_COMBAT 15000 first, CAST_SPELL 22856 self, TALK 5502301) | both cards: the recorder holds the `CHAT_MSG_MONSTER_EMOTE` (benilla, unverified) and the wire `spell 22856 by 50112` in a+14..a+16.5; `.list auras` on the boss at a+17 "id: 22856 " | M | D1 | sb-lock, sb-caster |
| F3 | the next lock 20-35 s of unfrozen fight after the last | `bsb:168` | none (R1: the same event's repeat 20000/35000) | both cards: a second lock emote 19..36.5 s of unfrozen time after the first (from the unlock line on) | M | D1 | sb-lock, sb-caster |
| F4 | while frozen every timer stops, no target is picked, no melee | `bsb:136-156` | none (R1: COMBAT_HOLD with 0x1 and 0x4) | sb-lock: no `spell 22479 by 50112` and no "Snowball hits you" / "Snowball misses you" line in a+16.5..a+21 (a forbid ending on a `gps_probe`) | M | D1, D14 | sb-lock |
| F5 | the heal: every 1000 ms while frozen, health percent <= 99 -> +1 % of the maximum | `bsb:138-149` | none (R1: a 1 s generic script chain, SET_HEALTH raise percent 1 under HEALTH_PERCENT <= 99) | sb-lock: `UnitHealth('target')` (a percent) read at a+17 and a+21: 3 to 5 points higher | M | D1, D8 | sb-lock |
| F6 | the heal unlock: health above 99 % -> the lock removed and Mass Frostbolt 28479 on itself | `bsb:142-146` | none (R1: the chain's else branch: REMOVE_AURA 22856, COMBAT_HOLD off, CAST_SPELL 28479) | sb-caster: the boss undamaged, wire `spell 28479 by 50112` in a+15..a+17.5; sb-lock: at the second lock, one 28479 within 25 s of the lock emote, `UnitHealth('target')` >= 99 just after | M | D1 | sb-caster, sb-lock |
| F7 | the fire unlock: 6 fire hits while frozen -> the lock removed, Frost Reflector 23131 on itself | `bsb:110-120`, `Sp:1673` | none (R1: HIT_BY_SPELL mask 4 under AURA 22856, an object-data countdown, then REMOVE_AURA, COMBAT_HOLD off, CAST_SPELL 23131) | sb-lock: `.cast 2136 triggered` at the frozen boss; exactly 6 "Your Fire Blast hits/crits Snowball" lines before the wire `spell 23131 by 50112`, which comes within 1.5 s of the 6th; `.list auras` on the boss 2 s later: no "id: 22856 ", "id: 23131 " | M | D1 | sb-lock |
| F8 | the next fire requirement `urand(6, 18)` | `bsb:116` | none (R1: an exact uniform draw into object data, 8.2) | none: needs a second fire unlock in one fight (DECISIONS 4) | U | D1 | none |
| F9 | fire outside a lock counts nothing; the fire count is zeroed at each lock | `bsb:110`, `bsb:166` | R1: the AURA 22856 gate; the countdown set at each lock | none: reading | E | equal | none |
| F10 | the frost counter: 30 landed frost spells from a caster other than the boss, while it has no 28498 -> the emote "Snowball doesn't like others throwing ice at him.", the count to 0, `AddAura(28498)` | `bsb:122-131`, `U:11382` | none (R1: HIT_BY_SPELL mask 16 under NOT AURA 28498 and IS_PLAYER on the invoker, an object-data count, TALK 5502302, ADD_AURA 28498) | sb-caster: `.cast 116 triggered` at the boss; the emote comes within 1.5 s after the 30th "Your Frostbolt hits/crits Snowball" line, never before it; the boss's own Ice Lock (frost, self) in the same span does not count | M | D1, D3 | sb-caster |
| F11 | Berserk: +500 % damage, +25 % scale, Frostbolt 28479 every 2 s | `bsb:129`, `st` | R1: the same aura by ADD_AURA, its periodic trigger is the core's | sb-caster: `.list auras` on the boss 2 s after the emote "id: 28498 "; 3 to 5 wire `spell 28479 by 50112` lines in emote+1..emote+9.5 | M | D1 | sb-caster |
| F12 | under Berserk frost counts nothing; one emote per Berserk | `bsb:122` | R1: the NOT AURA 28498 gate | sb-caster: no second frost emote in emote..the end (E by reading besides) | E | equal | none |
| F13 | a full resist, miss, immune or reflect counts nothing (`SPELL_MISS_NONE` only) | `Sp:1673` | R1: the same call site feeds HIT_BY_SPELL | none: reading; the cards count landed lines only | E | equal | none |
| F14 | the knock 25677 on a random threat-list unit that is a caster, at 2 s, then every 1.5 s; a non-caster pick retries in 200 ms | `bsb:179-197`, `U:11305` | none (R1: a 200 ms precise timer, REMEMBER_UNIT target 4, the cast under IS_CASTER, SET_EVENT_TIMER 1500) | sb-caster: wire `spell 25677 by 50112` first in a+1..a+3.5, then 1.3..2 s apart, 7 to 10 lines in a+1..a+14.5; sb-lock (no caster): none in a..the end | M | D1 | sb-caster, sb-lock |
| F15 | the knock throws (`spell_snowball_knockback`: a non-player caster) | `SS` | the same core script | none: One is immune under Divine Shield in sb-caster (5.1); E by reading | U | D11 | none |
| F16 | Blizzard 26607 on a random threat-list caster at 4 s, then every 8 s; a non-caster pick retries in 150 ms | `bsb:232-250` | none (R1: as F14 with 150 and 8000) | sb-caster: wire `spell 26607 by 50112` in a+3..a+5.5 and a+11..a+13.5; sb-lock: none | M | D1 | sb-caster, sb-lock |
| F17 | the mana check every 3 s: a threat-list caster within 8 yd -> the first time "Snowball becomes irritated with mana." only, every later time Crowd Pummel 10887 and "Snowball senses magicians reek of mana." | `bsb:209-230`, `Cr:3677` | none (R1: two phase-gated events on a 3000 precise timer, UNITS_PASSING_CONDITION over IS_CASTER and DISTANCE 8, TALK 5502303 / CAST 10887 and TALK 5502304, SET_PHASE) | sb-caster: "irritated" once in a+2..a+4.5 and never again; "senses" with a wire `spell 10887 by 50112` in a+5..a+7.5, a+8..a+10.5, a+11..a+13.5; sb-lock: neither | M | D1 | sb-caster, sb-lock |
| F18 | the "irritated" count is reset only by `SetDefaults` (evade, respawn) | `bsb:61`, `bsb:220` | R1: the EventAI phase, reset with the AI | none: reading | E | equal | none |
| F19 | the block event at 22 s, then every 24-42 s: Frost Nova 30094 around the boss | `bsb:252-259` | none (R1: TIMER_IN_COMBAT 22000 first, CAST_SPELL 30094, the next time by SET_EVENT_TIMER) | sb-caster: wire `spell 30094 by 50112` in a+22..a+24.5 (one frozen second at a+15); sb-lock: 6..8.5 s after the unlock line | M | D1, D4 | sb-caster, sb-lock |
| F20 | every player within 50 yd, alive, not the victim, not a GM, more than 6 yd off on the ground plane, gets the root aura of 865 by `AddAura` | `bsb:256-264`, `SAI` | none (R1: START_SCRIPT_FOR_ALL players 50 yd under IS_ALIVE, NOT PLAYER_STATE 0, NOT SOURCE_SELECTS_TARGET, DISTANCE > 6 on the ground plane; ADD_AURA 865) | sb-lock: `.list auras` on Two at the block event + 2 s "id: 865 "; sb-caster (One alone, the victim): no `go+ 181247` in the block window | M | D1, D6, D7 | sb-lock, sb-caster |
| F21 | an Ice Block 181247, 4 yd in front of the player along his own facing, owned by the boss, lasting the next interval in whole seconds (24-42) | `bsb:266-274`, `Obj:2274` | none (R1: SUMMON_OBJECT 181247, position type 6, 4 yd, the lifetime from the same draw as the next interval) | sb-lock: exactly one wire `go+ 181247` in the block window (Two's, not One's); its `go- 181247` 23..43.5 s later | M | D1, D4, D5 | sb-lock |
| F22 | the sound 3075 to that player only | `bsb:273`, `Obj:2568` | none (R1: PLAY_SOUND with `SF_PLAYSOUND_ONLY_TO_TARGET`) | none: only Two's client gets it, and Two is a headless bot | U | D1 | none |
| F23 | a GM player in range is skipped | `bsb:263` | R1: NOT PLAYER_STATE 0 | none: not played (a GM bystander; DECISIONS 11) | U | equal | none |
| F24 | melee | `bsb:283` | the default AI melee | Pull: wire `attack start by 50112 on player` (mark `a`); melee itself is not on the wire | E | equal | none |
| F25 | the Frost Reflector's reflection itself | spell data | the same | none: data | E | equal | none |
| F26 | Snowball Cloud 26000 from the template | not the module's | `ctb` `auras` | Setup premise: `.list auras` on the boss "id: 26000 " | E | equal | none |

### 1.5 The death and the life, "K", "B"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| K1 | the respawn: a random 5-6 h (18000-21600 s) for this death, saved; the stored delay stays the spawn's (item 1) | `bsb:86-96`, `U:1086` | the spawn's 18000-21600 (`cre`), drawn at load (`Cr:1909`) | sb-lock Kill: `.npc info` on the corpse at d+3: the respawn delay and the time left both between 5 and 6 h (equal on both modes; the format a lab point, 7.3); exactly one "Snowball dies." line in d..d+3 | M | D2, D12 | sb-lock |
| K2 | the DRRS scaling | `bsb:88-94` | none | none: `spawn_flags` 0 on 2573642 (`cre`), so it never applies | E | D12 | none |
| K3 | `Aggro` and `KilledUnit` do nothing | `bsb:65-67`, `bsb:80-82` | n/a | none: reading | E | equal | none |
| K4 | an evade restarts every timer and counter and removes the lock | `bsb:69-73` | R1: an EVADE event (REMOVE_AURA 22856, COMBAT_HOLD off, the object data to 0); the EventAI reset re-arms the timers and the phase | none: reading; the cards end by `.die` and `.respawn` | E | equal | none |
| K5 | a respawn restarts every timer and counter | `bsb:75-78` | R1: the EventAI reset; the object data of a respawned creature (open check 6.4) | none: reading | E | equal | none |
| K6 | a frozen boss never picks a target and never evades until it unlocks (up to about 100 s from 1 %) | `bsb:136-156` | R1: COMBAT_HOLD 0x4 (no self evade under the hold) | none: not played (everyone leaving during a lock) | U | D14 | none |
| K7 | the ice blocks outlive the boss's death; they go only by their lifetime, or when the boss leaves the world | `Obj:2274`, `U:8968` | R1: SUMMON_OBJECT's owner (D5) | none: reading; sb-lock's Restore waits out every seen block | E | D5 | none |

### 1.6 The spawn, the data and the event, "S", "G"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| S1 | the spawn 2573642 | not the module's | `cre` | Setup premises: alive, `.npc info` "Entry: 50112", "Faction: 7" | E | equal | none |
| S2 | the template: 817056 hp, level 63, faction 7, frost 100, immunities, Snowball Cloud | not the module's | `ctb`, `w0510` | none: data | E | equal | none |
| S3 | the loot (two references, 51249 at 60 %) | not the module's | `lt` | none: `.die` clears the loot recipient | E | equal | none |
| S4 | the quest 50330 and its giver 50649: a kill credit for 50112 | not the module's (the core's kill credit) | `qt` | none: not played (DECISIONS 5) | E | equal | none |
| S5 | the way into map 813 | not the module's | `gt`; Frosty 50661 unspawned (R2) | none: the cards hop in by GM | E | equal | none |
| S6 | the Ice Block template 181247 (shared with Sapphiron) | not the module's | `gob` | none: data | E | equal | none |
| G1 | no `game_event` hangs on the boss, the vale or the quest | none | `game_event*`, `pool_creature` (none for 2573642, 50112, 50649 or 50330) | none: reading | E | equal | none |

**The event in the lab** (the brief's questions): nothing starts or stops this "event": it is a spawned world boss with no
`game_event` tie, so no card starts or stops one, and no time window (the Winter Veil feast, event 2, 2020-12-11 + 525600 min,
length 44640 min) can switch it during a run: the feast spawns nothing in map 813. If it is "running" it is the boss alive at
its spot; the cards' premise is "alive and not in combat" (a dead boss is respawned by `.respawn` in the Setup, FALLBACK). What a
card leaves running: a killed boss stays dead 5-6 h, an ice block lasts up to 42 s, a Berserk lasts its aura's time, the four
yetis killed in the Setup come back after 300 s by themselves. The Restore kills the boss if it lives (`.die`, which ends a
Berserk and a lock), respawns it (`.respawn`), waits until every seen ice block is gone, and takes off what it gave One (and
Two), so the world is left as it was.

### 1.7 Parity differences (D)

| D | What differs | C++ | Rows | Kind | Seen by |
|---|---|---|---|---|---|
| D1 | the whole fight | the lock, heal, two unlocks, reflector, mass frostbolt, frost berserk, breath, knock, Blizzard, the mana check, the block event | a plain melee boss | **rows wrong** (R1) | F1-F7, F10, F11, F14, F16, F17, F19-F21 |
| D2 | the respawn's draw | a new `urand(5 h, 6 h)` at every death | the spawn's 18000-21600, drawn once at load (`Cr:1909`); whether a respawn draws again is open check 6.2 | **open** (DECISIONS 8): both lie in 5-6 h, so K1 holds on both; equal if the core draws again at each respawn | K1 |
| D3 | who may not feed the frost count | any caster but the boss (`pCaster != m_creature`) | R1: IS_PLAYER on the invoker (a player or a player's pet) | **open** (DECISIONS 6): differs only for a frost spell from another creature or object, none at the spot; the exact core request: "a condition true when the target is the source" | F10 |
| D4 | the block's next interval and lifetime | one draw: the interval in ms, the lifetime its whole seconds | R1: 19 whole-second values 24-42 by an exact uniform draw; the interval loses its 0-999 ms | **open** (DECISIONS 7): inside every window; the exact core request: "SET_OBJECT_DATA a random value in a range; SET_EVENT_TIMER and SUMMON_OBJECT's lifetime from an object-data index" | F19, F21 |
| D5 | the block's owner | attached to the boss (`Obj:2274`): gone when the boss leaves the world | R1: SUMMON_OBJECT run from the boss (the builder confirms it attaches; not from the player as the script's source) | **open** (the builder's reading of `SC`) | F21, K7 |
| D6 | "not the victim" | `player != GetVictim()` | R1: NOT SOURCE_SELECTS_TARGET (the boss's selection) | **open**: equal while the boss fights its victim (the event never fires while frozen, when the hold clears the selection) | F20 |
| D7 | the 50 yd search | every player within 50 yd in 3D (`SAI`) | R1: START_SCRIPT_FOR_ALL players, radius 50 (the builder confirms 2D or 3D) | **open**: equal on flat ground | F20 |
| D8 | the first heal tick of a later lock | 0-1 s after the lock (the heal timer is not reset, item 2) | R1: 1 s after each lock (the fixed behaviour) | **module wrong** (item 2; DECISIONS 9) | F5 (first lock equal) |
| D9 | the rows on a C++ world | the script's AI | R1's EventAI rows inert (1.8) | **equal on both** by design | W2, 1.8 |
| D10 | the module unloaded at run time | the live AI until a reload | the rows from the next load | **equal on both** by design | W3 (U) |
| D11 | the knock's throw | `spell_snowball_knockback` | the same core script | **equal on both** | F15 (U) |
| D12 | DRRS | never (`spawn_flags` 0) | none | **equal on both** | K1, K2 |
| D13 | the emotes' source | literals by `MonsterTextEmote` | R1: TALK of four `broadcast_text` rows, monster emote, the same listen range | **equal on both** after R1 | F2, F10, F17 |
| D14 | the frozen boss's evade | none until it unlocks | R1: COMBAT_HOLD 0x4 | **equal on both** after R1 | F4, K6 (U) |

### 1.8 Under the loaded module (what the rows do on a C++ world)

| Rows (R1) | Acts on a C++ world? | Why |
|---|---|---|
| `creature_template.ai_name` 'EventAI' on 50112 | no | the registered script wins in the AI selector; `ai_name` is read only without one |
| R1's `creature_ai_events` and `creature_ai_scripts` | no | read only by the EventAI, which the boss does not get |
| R1's `generic_scripts`, `conditions` and `broadcast_text` | no | started only by R1's EventAI scripts |

Verdict: nothing doubles; R1 needs no "the C++ runs" gate. Unloading the module (or `Enable = 0`) hands the boss to R1's
EventAI at its next load.

## 2. Existing cards (read)

Searched trt `Claude outputs/karty/test/*.toml` (the flat cards) and every `test-cases/**` card on fork/tc/cards-new-way for
Snowball, xmas, Winter Veil, Winterveil, boss_xmas_wolf, and the ids 50112, 2573642, 181247, 22856, 23131, 28479, 28498, 25677,
26607, 10887, 30094.

| Card | What it is | Verdict | Why |
|---|---|---|---|
| `a30p6yg`, `a30p6ygc`, `a30p6yw`, `a30p6ywc` (flat, and their copies in `test-cases/Naxxramas/Sapphiron`), `b295p5-frostwyrm`, `b295pc5-frostwyrm` | Sapphiron, Naxxramas | keep (overlap note) | they read the same Ice Block 181247 (`go+` / `go-`), Sapphiron's own; nothing of this module |
| `a30p6jg`, `a30p6jgc`, `a30p6k`, `a30p6kc`, `a30p6kc1` (flat and `test-cases/Naxxramas/KelThuzad`) | Kel'Thuzad | keep (overlap note) | they share 28479 and 28498; nothing of this module |
| `dim-trap` (`test-cases/Dire-Maul/_events`) | the Dire Maul Ice Lock trap | keep (overlap note) | it shares 22856 |
| `sv-arctiras` (`test-cases/Stormwind-Vaults/Arctiras`) | Arctiras | keep (overlap note) | it shares 30094 |

Every other hit is a sheet line: the Winter Veil looks of Rend (Blackrock-Spire), Scholomance and Thunder Bluff sheets, which
never name the boss. **No flat card names Snowball, 50112 or 2573642** (confirmed). Nothing to rewrite or delete.

## 3. Gap classes (every E and U line)

- **E** (20): W4 (reading), F9, F12, F13, F18 (reading), F24, F25, F26 (data and melee), K2-K5, K7 (reading), S1-S6 (data), G1
  (the event machinery, reading).
- **U** (6):
  - W3: `module unload` is a console command.
  - F8: the second fire requirement needs a second fire unlock (DECISIONS 4).
  - F15: the knock's throw: One is immune in sb-caster so the mana check can be measured.
  - F22: the sound reaches only Two's headless client.
  - F23: a GM bystander is not played.
  - K6: a frozen boss left by everyone is not played.
- **M without a card** (1): W1, a log read for the lab (6.7).

## 4. Party

- **sb-lock: One and Two** (`party = ["One", "Two"]`, `group = false`, `companion = "Two"`): One the level 60 Human Paladin
  (Alliance), the victim; Two the bot (a Warrior), the bystander the block event needs (F20, F21: a player within 50 yd who is
  not the victim and stands more than 6 yd off). Two is logged in by `.bot add Two` and brought by `.bot summon Two` (as
  `test-cases/Molten-Core/Shazzrah/q3-probe`), left ungrouped so he stays where he lands (lab point 7.8).
- **sb-caster: One alone** (`party = ["One"]`, `group = false`), made a caster by `.learn 20216` (`U:11305`: a Paladin counts
  only with 20216; FALLBACK, GM-set: the lab has no Mage or Priest slot; DECISIONS 3) and kept in melee by Divine Shield
  (`.aura 1020`, re-given every 11 s; FALLBACK: One's own Divine Shield brings Forbearance and a cooldown), so the knock cannot
  throw him out of the mana check's 8 yd.
- **Survival:** `.god on` in the Setup for One and for Two (the invincibility threshold: every hit stops at 1 hp) and
  `.modify hp 500000` on One before the pull (it sets health and max). Mass Frostbolt (2550-3450 on everyone around the boss) and
  Berserk's bolt every 2 s cannot kill a god-mode character.
- **Fire and frost at the boss:** `.cast 2136 triggered` (Fire Blast rank 1, fire, instant) and `.cast 116 triggered`
  (Frostbolt rank 1, frost) with the boss selected (`Cmd:5097`). A triggered cast has no cast time, so it never makes One a
  caster by casting (`U:11305`): in sb-lock the knock, Blizzard and the mana check stay silent (F14, F16, F17). The SpellHit
  reactions read the school and the hit result only (`bsb:110`, `bsb:122`, `Sp:1673`), so a Paladin's GM cast feeds them as a
  Mage's would; the hits are counted from One's combat log ("Your Fire Blast hits Snowball ...", benilla, unverified).
- GM only for the setup and the reads: `.gm on/off`, `.god on`, `.modify hp`, `.go creature`, `.go xyz`, `.npc info`,
  `.npc aiinfo`, `.list auras`, `.gps`, `.damage` (sb-lock: the boss to 80 % before the lock, so the lock lasts long enough to be
  read), `.cast ... triggered`, `.learn` / `.unlearn`, `.aura` / `.unaura`, `.die` (the kill: 817056 hp, FALLBACK), `.respawn`,
  the `.bot` commands. The walk in, the pull and the fight are a player's, GM off.

### 4.1 Character and faction

| Unit | Role | Faction | For One (Alliance) | For a Horde lead |
|---|---|---|---|---|
| Snowball 50112 | the boss | 7 | neutral (attackable) | neutral (attackable) |
| Abominable Snow Yeti 61135 | trash | 24 | hostile | hostile |
| Gremm Tuskteeth 50649 | the quest | 35 | friendly | friendly |

Lead faction: **One** (Alliance). The boss is neutral to both factions and the quest giver friendly to both: neutral content, so
One by default; no faction branch exists in the module, so no Horde card.

## 5. Card plan (2 cards)

| Card | Folder | Lead | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|---|
| sb-lock | `Lock` | One (Two the bystander) | i1 / i2 / w2 | i3 / w1 | Setup; Pull; Fight; Kill; Restore | W2, F1-F7, F14, F16, F17 (none at a non-caster), F19-F21, K1 | about 4 min |
| sb-caster | `Caster` | One | i1 / i2 / w2 | i3 / w1 | Setup; Pull; Fight; Frost; Restore | W2, F2, F3, F6, F10, F11, F14, F16, F17, F19, F20 (no block at the victim) | about 3.5 min |

One card per subject for both modes: no `-cpp` twin. The world proof is W2 (`.npc aiinfo`). Every clause expects the C++ value;
the checks the rows do not meet today carry a per-world `expect_fail` on i3 / w1 naming R1 (lifted when R1 is applied and its
run is green). No check reads a module defect of 8.2: those are recorded, not expect-failed.

Expected:
- C++: green.
- Rows today: the Pull, the "no knock / Blizzard / Pummel at a non-caster" forbids of sb-lock and K1 are green (the default AI
  and the spawn row do the same); every lock, heal, unlock, breath, caster, block and frost check is red, expect-failed on
  i3 / w1 by R1. After R1: green.

**Split across worlds:** yes. Each card is one file run on a C++ world and on a rows world; the runs share nothing. **Within one
world:** the boss is unique: the two cards are "not with" each other (both fight 2573642; no other card touches it). **No cut
into sub-cards** (memory "Split cards for the lab"): sb-lock's Kill could stand alone, but it needs a living fight only for its one
"dies" line and the respawn read, and a cut adds a walk and a pull for under a minute; sb-caster's frost part could be its own
card (`sb-berserk`), but it would pull again and see the same first lock; the default is two cards (DECISIONS 2).

### 5.1 Card spec

Build them with a generator `test-cases/Snowball/sb_cards.py` that copies, as they stand, the `.list auras` reads `self_auras` /
`ult_has` / `ult_not` of `test-cases/Stratholme/st_cards.py`, the chat recorder of `test-cases/Arathi-Highlands/ah_cards.py`
(with `CHAT_MSG_MONSTER_EMOTE`, `CHAT_MSG_SPELL_SELF_DAMAGE` and `CHAT_MSG_COMBAT_CREATURE_VS_SELF_HITS` /
`_MISSES` in its event list), the `gps_probe` of `test-cases/Blackrock-Spire/bs_cards.py` (`TargetUnit('player')` first, then
`.gps`, then a plain wait), the bot steps of `test-cases/Molten-Core/Shazzrah/q3-probe`, the Divine Favor spellbook check of the
Black Morass generator, and the wire reads (`attack start by`, `spell ... by`, `go+`, `go-`) of the newer generators.

Each card's `[card]`:
- `dungeon = "Snowball"`, `family = "sb"`, `suites = ["Snowball"]`, `covers = ["modules/mod-wboss-snowball/"]`;
- `depends` = `core:modules/mod-wboss-snowball/`, the rows update `rows:<stamp of sb-rows>` (once R1 has its dated update), and
  `trt:crates/trt/`;
- a header comment naming the C++ run (i1 / i2 / w2), the rows run (i3 / w1), the world proof (W2), the `expect_fail`s (R1 on
  i3 / w1) and the line `Lead faction: One (Alliance): the boss is neutral to both factions`;
- `trash` = the four yetis the Setup kills (2573778, 2573948, 2573779, 2573947; open check 6.6 gives their live spots).

Quotes cite the row ids. English text. No task ids in code comments.

Rules the cards keep:
- **Setup = the shortest legal way to the subject**: no player way into map 813 exists (1.2), so `.gm on`, `.god on`, one
  `.go creature 2573642`, wait 8 s (a map load); the boss targeted by name (a frame late, then re-read); premises by `.npc info`;
  the four yetis by `TargetByName('Abominable Snow Yeti')` and `.die`, each checked dead, at most 6 tries (FALLBACK);
  `ClearTarget()`; `.gm off`, then **2 s before any `go+` / `go-` check** (a GM is sent objects a player is not; they leave the
  client only at the next visibility pass).
- **No `.event start`**: nothing hangs on a game event (G1).
- **benilla is the client**: the four emotes, the combat-log lines, "Snowball dies." and the `.npc info` respawn line as the client
  shows them are assumptions until a first run records them; every quote of a text says "benilla, unverified" until then (7.1).
- **A chat forbid needs a chat line in its window**: every step with a chat forbid ends with a `gps_probe` before its last mark.
  Windows close on the end mark.
- **No `wait_for` on a line one mode may never produce**: the emotes, the spells and the blocks never come on a rows world today.
  The only `wait_for` is the Pull's `attack start by 50112 on player`, which both modes produce. Later windows hang on the clock
  from `a`, or on an **anchor** line (the unlock's `spell 23131`, the frost emote) that is read, never waited for: on a rows world
  the anchor never comes and its checks are red, expect-failed.
- **The pull's forbid** on `attack start by` any other entry on player spares "attack start by player" (One's own swing) and
  Two.
- **Timer windows:** each C++ time `T` (from `bsb`) is judged in `a+T-1 .. a+T+1.5`: the C++ fires on the first update past `T`;
  R1's precise EventAI timers fire on the same update; the 1.5 s upper edge also holds a rows spell-list tick of 1.25-1.35 s if the
  R1 builder chooses a spell list for any ability (DECISIONS 10). Random gaps are judged as `min - 1 .. max + 1.5`. A timer that
  runs over a lock is judged on unfrozen time: the gap minus the frozen span (the lock emote to the unlock line).
- **Played where a player can**: the walk in, the pull (`AttackTarget()`), the fight; GM only for god mode, the health pool, the
  reads, `.damage`, the casts, the caster grant, the kill (`.die`, FALLBACK: 817056 hp) and the Restore.
- **Death is `UnitHealth <= 0`**; the "dies" count is its own step outside the `expect_fail`s; every GM read selects first.
- **Every window hangs on a mark set by the act and ends inside its step.**

The cards (played by One, 4.1):
- **sb-lock** (guid 2573642; One the victim, Two the bystander). Lead faction: One (Alliance), because the boss is neutral to both
  factions.
  - Setup: `.gm on`, `.god on`; `.go creature 2573642`, wait 8 s; `TargetByName('Snowball')`: if dead, `.respawn` and wait 3 s
    (FALLBACK); premises: alive, not in combat (`UnitAffectingCombat('target')` nil), `.npc info` "Entry: 50112" and "Faction: 7";
    `.npc aiinfo` recorded and its class as the world's premise (W2); `.list auras` on the boss "id: 26000 " and without 22856,
    23131, 28498; the four yetis killed; a `gps_probe` (s0) for the boss's spot; Two: `.tele name Two Stormwind`, `.bot add Two`,
    wait 8 s, `.revive Two`; One `.go xyz` 15 yd east of s0 (Lua-built), `.bot summon Two`, wait 10 s; `TargetByName('Two',
    true)`, `.god on`; One `.go xyz` 3 yd east of s0; the premise "Divine Favor" not in One's spellbook (One is no caster);
    `.list auras` on One without 865, 22479, 28479, 30094 (`.unaura` each first, FALLBACK); `TargetUnit('player')`,
    `.modify hp 500000` (One's own max read first); the chat recorder armed; `ClearTarget()`; `.gm off`; wait 2 s. `forbid_err`
    from Setup.
  - Pull (F24, mark `a`): `TargetByName('Snowball')`, `AttackTarget()` until `wait_for` wire `attack start by 50112 on player`
    (10 s); its time is mark `a`. A forbid wire `attack start by` any other entry on player in a..the Kill, ending on a
    `gps_probe` (a yeti back early).
  - Fight (every check but the forbids of the caster abilities `expect_fail` i3 / w1: R1):
    - F1: wire `spell 22479 by 50112` first in a+2..a+4.5; the second one later, its gap minus the frozen span 5..17.5 s.
    - At a+9: `.damage 163411` on the boss (20 % of 817056; `TargetByName('Snowball')` first); `UnitHealth('target')` 78..80 at
      a+10 (a premise on both modes).
    - F2: the recorder holds `CHAT_MSG_MONSTER_EMOTE` "Snowball starts to rest in his cozy ice block." (benilla, unverified)
      once in a+14..a+16.5; wire `spell 22856 by 50112` in the same window; `.list auras` on the boss at a+17 "id: 22856 ".
    - F4: no `spell 22479 by 50112` and no "Snowball hits you" / "Snowball misses you" line in a+16.5..a+21 (a forbid ending on
      a `gps_probe`).
    - F5: `UnitHealth('target')` at a+17 (h1) and at a+21 (h2): h2 - h1 in 3..5.
    - F7: from a+21.5, `.cast 2136 triggered` at the boss every 1.2 s, 12 times (to a+34.7). The wire `spell 23131 by 50112`
      (anchor `u`, read, not waited) comes after exactly 6 "Your Fire Blast hits/crits Snowball" lines (a resist line does not
      count) and within 1.5 s of the 6th; `.list auras` on the boss at u+2: no "id: 22856 ", "id: 23131 ".
    - F19, F20, F21 (the block event at 22 s of unfrozen fight: 15 s before the lock, 7 s after `u`): wire `spell 30094 by
      50112` in u+6..u+8.5; exactly one wire `go+ 181247` in u+6..u+9 (Two's block; none for One, the victim); at u+10.5
      `TargetByName('Two', true)`, `.list auras` "id: 865 ", then `TargetByName('Snowball')`, `AttackTarget()`; the
      `go- 181247` of that block 23..43.5 s after its `go+`.
    - F3, F6: the second lock emote 19..36.5 s after `u` (anchor `l2`); one wire `spell 28479 by 50112` in l2+1..l2+25 and
      `UnitHealth('target')` >= 99 in the 1.5 s after it; `.list auras` on the boss 2 s after it without "id: 22856 ".
    - F14, F16, F17 at a non-caster (both modes, no `expect_fail`): no wire `spell 25677`, `spell 26607` or `spell 10887 by
      50112`, and no "irritated" / "senses" emote, in a..the Kill (the chat forbid ends on a `gps_probe`).
    - Every `.list auras` read is a target read (the boss or Two) or a self read (`TargetUnit('player')` first), then
      `TargetByName('Snowball')` and `AttackTarget()` again; the reads sit 1 s or more off every judged window edge.
  - Kill (K1; mark `d`): when the block's `go-` is seen or at u+60 at the latest, `TargetUnit('player')`, `.modify hp 500000`;
    `TargetByName('Snowball')`; `.die` (mark `d`; FALLBACK: 817056 hp). Checks: exactly one "Snowball dies." line in d..d+3
    (count the "dies" lines, not "You have slain"); `.npc info` on the corpse at d+3: the respawn delay and the time left both
    between 5 and 6 h (both modes; the format a lab point, 7.3).
  - Restore: `.gm on`; `TargetByName('Snowball')`, `.respawn`, wait 3 s; premise alive (`UnitIsDead('target')` nil); wait until
    every `go+ 181247` seen has its `go-` (at most 43 s); `.unaura` 865, 22479, 28479, 30094 on One and on Two; `.modify hp` back
    to One's own max; `.bot remove Two`. Nothing else to undo (no event, no item, no quest; the yetis return by themselves).
- **sb-caster** (guid 2573642; One alone, a caster). Lead faction: One (Alliance), because the boss is neutral to both factions.
  - Setup: as sb-lock's without Two: `.gm on`, `.god on`, `.go creature 2573642`, the boss premises, `.npc aiinfo` (W2), the
    yetis killed; `.learn 20216` on One (`TargetUnit('player')` first) and the premise "Divine Favor" in One's spellbook (the
    Lua spellbook check; if a deprecated spell shows no entry, the premise is the server's: lab point 7.6); `.modify hp 500000`;
    One `.go xyz` 3 yd east of s0; `.aura 1020` on One; the recorder armed; `ClearTarget()`; `.gm off`; wait 2 s.
  - Pull (mark `a`): `TargetByName('Snowball')`, `AttackTarget()` until `wait_for` wire `attack start by 50112 on player`; then
    `StopAttack()` at the first "You hit Snowball" line or a+2 (One's swings must keep the boss above 99 %, F6). `.aura 1020`
    again at a+11, a+22, a+33 ... until the Restore (a self read first). Forbid as sb-lock's.
  - Fight (every check `expect_fail` i3 / w1: R1):
    - F14: wire `spell 25677 by 50112` first in a+1..a+3.5; each later line 1.3..2 s after the one before; 7 to 10 lines in
      a+1..a+14.5.
    - F17: the "irritated" emote once in a+2..a+4.5 (and never again in the card); the "senses magicians" emote with a wire
      `spell 10887 by 50112` in a+5..a+7.5, a+8..a+10.5 and a+11..a+13.5.
    - F16: wire `spell 26607 by 50112` in a+3..a+5.5 and a+11..a+13.5.
    - F2, F6: the lock emote in a+14..a+16.5; `UnitHealth('target')` >= 99 at a+14; one wire `spell 28479 by 50112` in
      a+15..a+17.5 (the first heal tick finds it above 99 %).
    - F19, F20: wire `spell 30094 by 50112` in a+22..a+24.5 (22 s of unfrozen fight plus the frozen second); no wire
      `go+ 181247` in a+22..a+26 (One alone is the victim).
  - Frost (F10, F11, F3; every check `expect_fail` i3 / w1: R1): from a+25, `.cast 116 triggered` at the boss every 1 s, up to
    75 times or until the frost emote. The emote "Snowball doesn't like others throwing ice at him." (anchor `e`) comes within
    1.5 s after the 30th "Your Frostbolt hits/crits Snowball" line and never before it (the second lock, 20-35 s after the first,
    falls inside the loop: its self-cast Ice Lock must not count); `.list auras` on the boss at e+2 "id: 28498 "; 3 to 5 wire
    `spell 28479 by 50112` lines in e+1..e+9.5; the second lock emote 19..36.5 s after the first unlock (F3); no second frost
    emote in e..the end.
  - Restore: `.gm on`; `TargetByName('Snowball')`: alive -> `.die`; `.respawn`, wait 3 s; premise alive; `.unaura` 1020 on One;
    `.unlearn 20216`; `.modify hp` back to One's own max. The kill is not judged here (sb-lock's K1).

## 6. Open checks (the lab, read-only)

Nine points (seven SELECT groups and two file reads). Answer per world in the port notes,
then a section 9.x here. Points 1, 2, 5 and 9 decide whether a world can run the cards.

1. The templates as each world has them (1.1, 4.1, S2):
   ```sql
   SELECT `entry`, `name`, `level_min`, `rank`, `health_min`, `faction`, `resistance_frost`, `resistance_fire`, `auras`, `loot_id`, `spell_list_id`, `ai_name`, `script_name` FROM `creature_template` WHERE `entry` IN (50112, 61135, 50649, 50661);
   SELECT `entry`, `type`, `displayId`, `name`, `script_name` FROM `gameobject_template` WHERE `entry` = 181247;
   ```
   Expected: as `ctb` / `w0510`: 50112 faction 7, frost 100, fire 0, '26000', `ai_name` '', 'boss_xmas_wolf'.
2. The spawn, its respawn state and any event tie (S1, G1, D2, the Setup):
   ```sql
   SELECT `guid`, `id`, `map`, `position_x`, `position_y`, `position_z`, `spawntimesecsmin`, `spawntimesecsmax`, `movement_type`, `spawn_flags` FROM `creature` WHERE `id` IN (50112, 50649, 50661);
   SELECT * FROM `game_event_creature` WHERE `guid` IN (SELECT `guid` FROM `creature` WHERE `map` = 813);
   SELECT * FROM `pool_creature` WHERE `guid` = 2573642;
   SELECT * FROM `creature_respawn` WHERE `guid` = 2573642;   -- the DB that holds it
   ```
   Expected: one spawn 2573642, 18000 / 21600, `spawn_flags` 0; Gremm 2573559; no Frosty (R2); no event or pool row; no pending
   respawn on a world that runs the cards. Also, from the core source of that world (a read): whether `Creature::Respawn` draws
   `GetRandomRespawnTime()` again (D2).
3. The spells' radii, durations and cast times (1.1, `st`):
   ```sql
   SELECT `entry`, `name`, `school`, `castingTimeIndex`, `durationIndex`, `rangeIndex`, `effectRadiusIndex1`, `effectImplicitTargetA1`, `effectBasePoints1`, `effectMiscValue1` FROM `spell_template` WHERE `entry` IN (22856, 23131, 28479, 22479, 865, 28498, 10887, 25677, 26607, 30094, 2136, 116, 1020, 20216);
   ```
   Expected: as `st`; the yards and seconds of each index confirmed from the DBC tables (the sheet's are from memory).
4. The EventAI and R1's block (R1, K5):
   ```sql
   SELECT `id`, `creature_id`, `event_type` FROM `creature_ai_events` WHERE `creature_id` = 50112 OR `id` BETWEEN 5502301 AND 5502399;
   SELECT `id` FROM `creature_ai_scripts` WHERE `id` BETWEEN 5502301 AND 5502399;
   SELECT `condition_entry` FROM `conditions` WHERE `condition_entry` BETWEEN 5502301 AND 5502399;
   SELECT `entry` FROM `broadcast_text` WHERE `entry` BETWEEN 5502301 AND 5502399;
   SELECT `id` FROM `generic_scripts` WHERE `id` BETWEEN 5502301 AND 5502399;
   ```
   Expected today: none in any table.
5. The configuration of each world (W1, the emote range): `mod-wboss-snowball.Enable` in its module conf (1 on i1 / i2 / w2;
   the module not installed or 0 on i3 / w1) and `ListenRange.TextEmote` in `mangosd.conf` (25 by default, 40 shipped). A read
   of the files, no change.
6. The yetis near the boss (1.2, the Setup's kills, the Pull's forbid):
   ```sql
   SELECT c.`guid`, c.`id`, c.`position_x`, c.`position_y`, c.`position_z`, c.`spawntimesecsmin` FROM `creature` c WHERE c.`map` = 813 AND c.`position_x` BETWEEN -3310 AND -3160 AND c.`position_y` BETWEEN 880 AND 1040;
   ```
   Expected: the boss and 61135 spawns as `cre`; the four within 42 yd are the Setup's kills.
7. The startup line per world (W1): the world log after start, `[mod-wboss-snowball]` "registered" on i1 / i2 / w2; on i3 / w1
   no such line, and "Script not found ... boss_xmas_wolf" or none.
8. The loot rows (R3):
   ```sql
   SELECT `entry`, `item`, `ChanceOrQuestChance`, `groupid`, `mincountOrRef`, `maxcount` FROM `creature_loot_template` WHERE `entry` = 50112;
   ```
   Expected: three rows (150112, 30171, 51249); and the world's update log for 20260813194016 (applied, or a duplicate-key error).
9. The lab characters (4, the caster premise):
   ```sql
   SELECT `guid`, `name`, `class`, `race`, `level` FROM `characters` WHERE `name` IN ('One', 'Two');
   SELECT `guid`, `spell` FROM `character_spell` WHERE `spell` IN (20216, 1020) AND `guid` IN (SELECT `guid` FROM `characters` WHERE `name` = 'One');
   ```
   Expected: One a level 60 Paladin with 1020 and without 20216; Two a Warrior bot.

## 7. Notes for the first runs, lab questions

1. benilla texts: the four monster emotes, "Your Fire Blast hits Snowball ..." / "... was resisted by Snowball.", "Your Frostbolt
   hits / crits Snowball ...", "Snowball hits you ...", "Snowball dies." and the `.npc info` lines are recorded on the first C++
   run; the cards' quotes follow the record.
2. `UnitHealth('target')` of a non-party unit is a percent (0-100) in 1.12: the heal (F5) and the "above 99 %" reads assume it.
3. Self and triggered casts (22856, 23131, 28479, the Berserk's periodic 28479) send no spell start: the wire `spell X by 50112`
   line must come from the spell go (the Nerubian Overseer sheet's note 2); if the tag reads only the start, the cards read
   the server trace `spell_go` for those ids, and the `.list auras` reads carry F2, F7, F11 alone.
4. The ice block: the `go+ 181247` spot near Two (4 yd along his facing) and its `go-` after the lifetime; a summoned object
   that despawns by its timer may reach the client as `go-` or as a state change: the first run records which.
5. `.cast 2136 triggered` / `.cast 116 triggered` from a Paladin at a level 63 target: each cast gives one combat-log line, and a
   triggered cast skips range and line-of-sight checks or not (One stands in melee, so either way).
6. `.learn 20216` ("[Deprecated] Divine Favor"): whether the client's spellbook lists it; if not, the premise becomes "the first
   knock comes" (the C++ run only) and the rows run reads the same premise as an `expect_fail`.
7. Divine Shield `.aura 1020`: the knock (physical) and the Pummel hit an immune target (no throw), the boss keeps One as its
   victim, and the mana check still finds One in 8 yd; the knock's `DoCastSpellIfCan` at an immune target still casts.
8. The ungrouped bot Two stays where `.bot summon` put him and does not fight back after Mass Frostbolt hits him; if he moves
   within 6 yd of the boss, the block check (F20, F21) falls: FALLBACK `.bot` hold command, or Two 25 yd off (still in 50 yd).
9. The yetis: the four nearest killed in the Setup; a yeti that wandered in from farther shows in the Pull's forbid.
10. sb-caster's `StopAttack()`: One's swings before it must leave the boss above 99 % (817056 hp: 8170 hp is 1 %); the a+14 read
    is a premise.
11. `.damage 163411` in sb-lock: flat damage (the AI's `DamageTaken` runs, the module has none); `UnitHealth('target')` 78..80.
12. Berserk's duration (index 5) and that `.die` ends it with its periodic bolts.

## 8. Coverage check (Opus)

Independent inventory of the module (1 name, 1 struct, 7 hooks, 302 + 22 lines of C++, the README and the conf) against the world
rows on fork/1181dev 00a25cb4a and the core AI, spell and script code.

### 8.1 Every row to its card

Read by a card: W2, F1, F2, F3, F4, F5, F6, F7, F10, F11, F14, F16, F17, F19, F20, F21, K1 (sb-lock, sb-caster).

No card: M: W1 (log read, 6.7); E: W4, F9, F12, F13, F18, F24, F25, F26, K2, K3, K4, K5, K7, S1, S2, S3, S4, S5, S6, G1; U: W3,
F8, F15, F22, F23, K6.

### 8.2 Module defects and rows defects

The module defects are a fix on a branch off fork/1181dev (`fix/snowball-module`); none changes what the cards judge on their
path.

1. **Low.** `bsb:88-96`: the DRRS `if` has no braces and its body is commented out, so the `if` now guards `SetRespawnDelay`:
   the stored respawn delay is never set (the spawn's stays), while `SetRespawnTime` and `SaveRespawnTime` always run. The
   outcome is right for this death (5-6 h either way, `spawn_flags` 0). Fix: braces around the scaling line (or drop the DRRS
   block) and `SetRespawnDelay` outside the `if`.
2. **Low.** `bsb:138-153`, `bsb:162-172`: `Heal_Timer` is not reset at a lock, so a later lock's first heal tick comes 0-1 s after
   it (the remainder of the last tick), and an undamaged boss can unlock at once. Fix: `Heal_Timer = 1000` at the lock. R1 copies
   the fixed 1 s (D8; DECISIONS 9).
3. **Low (design).** `bsb:136-156`: the frozen branch returns before `SelectHostileTarget`: a frozen boss left by everyone stays in
   combat, healing, until it passes 99 % (up to about 100 s), then evades. Fix (if wanted): pick the target before the frozen
   branch and evade from it. R1 copies the C++ (COMBAT_HOLD 0x4).
4. **Low.** `bsb:179-197`, `bsb:232-250`: with no caster on the threat list the knock and Blizzard draw a random target 5-7 times
   a second for the whole fight. Fix: a random pick among casters only (`Unit::IsCaster` as the filter) and a longer retry. R1
   copies the retry.
5. **Trivial.** `bsb:185-186`, `bsb:213-217`: the knock's timer is set to 1500 and the "senses magicians" emote is sent whether
   the cast succeeded or not. Fix: test the cast result.
6. **Trivial.** `bsb:101-103`: `RemoveAura(22856)` on effect indexes 1 and 2, which 22856 does not have. Fix: one
   `RemoveAurasDueToSpell(22856)`.
7. **Trivial.** `bsb:13`, `bsb:266-272`: `SPELL_SUMMON_ICE_BLOCK` 28535 is unused (its cast commented out), and the comment
   "facing to the boss" is wrong: the block stands 4 yd along the player's own facing, which need not face the boss. Fix: drop
   the enum value and the dead line; correct the comment (or face the block to the boss).
8. **Trivial.** `bsb:127`, `bsb:171`, `bsb:216`, `bsb:221`: the emotes are hard-coded strings, not `broadcast_text`. Fix: text
   rows (R1 adds four).
9. **Doc.** `readme`: a task token in parentheses (no task names in code or docs of the module). Fix: drop it.

**No dangling-pointer risk:** no unit or object pointer outlives an update. The block event's `std::list<Player*>`
(`bsb:256-276`) is filled and used in the same update; the ice blocks are owned by the core (`Obj:2274`, removed with the boss,
`U:8968`); the timers and counters are plain integers. The rows hold nothing either: the per-player script runs at once on each
found player, and the block's lifetime is the object's own.

- **R1 (high): the rows package `sb-rows`** (ids **5502301-5502399**, checked free: `git grep` of `55023[0-9][0-9]` in `sql/`,
  `modules/` and `src/` on fork/1181dev 00a25cb4a finds only digits inside three float coordinates
  (`20260605181338_world.sql:6084`, `20260618114919_world.sql:11952-11953`), no id; the `test-cases/*/SHEET.md` on
  fork/tc/cards-new-way b0f4a2f45 name no id in the block; no `Claude outputs/d6-wip/` package names one (the nearest: Pompa
  5502101-5502199, Nerubian Overseer 5502001-5502099; 5502201-5502299 is skipped, 5502238 being on the line); all below
  16777215). Ids are per table, each table taking its own run of the block. What it writes:
  - `creature_template` 50112: `ai_name` 'EventAI' (`script_name` kept; inert on a C++ world, 1.8).
  - `broadcast_text` 5502301 "Snowball starts to rest in his cozy ice block.", 5502302 "Snowball doesn't like others throwing ice
    at him.", 5502303 "Snowball becomes irritated with mana.", 5502304 "Snowball senses magicians reek of mana." (monster emote,
    no `%s`, from the boss).
  - The boss's four object-data numbers (`SMh` SET_OBJECT_DATA, `Cnd` OBJECT_DATA): 0 = the fire requirement minus 6 (0-12, so a
    new or reset boss holds 6), 1 = the fire hits still needed in this lock, 2 = the frost count, 3 = the drawn block lifetime
    (24-42). The "irritated" flag is the EventAI phase (SET_PHASE 1), which the AI's reset clears.
  - `creature_ai_events` and their `creature_ai_scripts` 5502311-5502320 (creature 50112, every timer `EFLAG_PRECISE`):
    - 5502311 the lock: TIMER_IN_COMBAT 15000/15000/20000/35000 -> CAST_SPELL 22856 self, TALK 5502301, the countdown 1 set from
      0 (13 steps under OBJECT_DATA 0 == j: set 1 to j + 6), COMBAT_HOLD on with `datalong2` 0x5, START_SCRIPT the heal chain
      (F2-F4);
    - 5502312 Frost Breath: 3000/3000/6000/16000 -> CAST_SPELL 22479 on target 1 (F1);
    - 5502313 the knock: 2000/2000/200/200 -> REMEMBER_UNIT target 4; under IS_CASTER on the remembered unit: CAST_SPELL 25677 on
      it, SET_EVENT_TIMER 5502313 to 1500 (F14);
    - 5502314 Blizzard: 4000/4000/150/150 -> the same with 26607 and 8000 (F16);
    - 5502315 / 5502316 the mana check: 3000/3000/3000/3000, phase 0 / phase 1, under UNITS_PASSING_CONDITION (at least one
      threat-list unit with IS_CASTER and DISTANCE <= 8) -> TALK 5502303 and SET_PHASE 1 / CAST_SPELL 10887 self and TALK
      5502304 (F17);
    - 5502317 the block event: 22000/22000 once (later times by SET_EVENT_TIMER) -> CAST_SPELL 30094 self; the lifetime drawn into
      3 (19 steps, step k setting 24 + k under CHANCE_FRACTION 1 in k + 1: an exact uniform draw that overwrites); then under
      OBJECT_DATA 3 == L (19 branches): SET_EVENT_TIMER 5502317 to L s and START_SCRIPT_FOR_ALL players within 50 yd under the
      block filter (IS_ALIVE, NOT PLAYER_STATE 0, NOT SOURCE_SELECTS_TARGET, DISTANCE > 6 on the ground plane) -> the per-player
      script of lifetime L (F19-F22);
    - 5502318 the fire hit: HIT_BY_SPELL spell 0, mask 4 (fire), under AURA 22856 on the boss (the swap flag: EventAI tests the
      invoker by default) -> SET_OBJECT_DATA 1 add -1; under OBJECT_DATA 1 <= 0: REMOVE_AURA 22856, COMBAT_HOLD off, CAST_SPELL
      23131 self, the next requirement drawn into 0 (13 steps, the same overwriting draw) (F7, F8);
    - 5502319 the frost hit: HIT_BY_SPELL spell 0, mask 16 (frost), under NOT AURA 28498 on the boss and IS_PLAYER on the invoker
      -> SET_OBJECT_DATA 2 add 1; under OBJECT_DATA 2 >= 30: TALK 5502302, SET_OBJECT_DATA 2 to 0, ADD_AURA 28498 on self (F10);
    - 5502320 EVADE: REMOVE_AURA 22856, COMBAT_HOLD off, SET_OBJECT_DATA 0-3 to 0 (K4).
  - `generic_scripts` 5502321 the heal chain (a 1 s step on the boss, outside the paused timer pass, `EAI:1896`): under AURA 22856
    and HEALTH_PERCENT <= 99: SET_HEALTH `SET_HEALTH_RAISE_PERCENT` 1 and START_SCRIPT 5502321 again; under AURA 22856 and not
    <= 99: REMOVE_AURA 22856, COMBAT_HOLD off, CAST_SPELL 28479 self; without the aura (a fire unlock) it ends (F5, F6).
    5502322-5502340 the per-player block scripts, one per lifetime L = 24..42 s: ADD_AURA 865 on the player, PLAY_SOUND 3075 with
    `SF_PLAYSOUND_ONLY_TO_TARGET`, SUMMON_OBJECT 181247 from the boss at position type 6 (4 yd, angle 0 from the player's
    facing), lifetime L.
  - `conditions` 5502301-5502368 (their own table): the 18 fractions 1 in 2 .. 1 in 19 (shared by both draws), OBJECT_DATA 0 == j
    (13), OBJECT_DATA 3 == L (19), and the 18 gates named above (AURA 22856, NOT AURA 28498, IS_PLAYER, HEALTH_PERCENT <= 99,
    IS_CASTER, DISTANCE <= 8, UNITS_PASSING_CONDITION, IS_ALIVE, NOT PLAYER_STATE 0, NOT SOURCE_SELECTS_TARGET, DISTANCE > 6
    ground plane, OBJECT_DATA 1 <= 0, OBJECT_DATA 2 >= 30, and their ANDs).
  - Quest scripts: none (the quest 50330 is plain data; its kill credit is the core's).
  - Every id checked free again by the package's own gate (`scripts/package_gate.py`) before its hand-off; the exact layout of each
    step (the swap flags, a condition's target, START_SCRIPT_FOR_ALL's source for SUMMON_OBJECT, D5) is the builder's, against
    `SMh`.
  - **What rows cannot say exactly** and the exact core requests (none blocks R1):
    - the frost count's "not the boss itself" (D3): "a condition true when the target is the source";
    - the block's interval in ms with the lifetime its whole seconds (D4): "SET_OBJECT_DATA a random value in [a, b]; SET_EVENT_TIMER
      and SUMMON_OBJECT's lifetime from an object-data index" (it would also shrink R1 by about 40 conditions and 18 scripts);
    - the respawn drawn per death (D2), only if open check 6.2 shows the core draws once per load: "SET_RESPAWN_DELAY `datalong3` =
      a maximum, the delay `urand(datalong, datalong3)`" (the request the Nerubian Overseer sheet names too).
  - Post-check: on a rows world the boss locks, heals, unlocks both ways, breathes, knocks and blizzards casters, pummels, blocks
    and berserks on the C++ times; sb-lock and sb-caster turn green on i3 / w1 and their R1 `expect_fail`s are lifted.
- **R2 (low, not the module's): no way into the vale.** Frosty 50661 (`npc_frosty` in mod-miscellaneous, the gossip teleport to
  map 813) has no spawn on fork/1181dev, and no area trigger or spell leads there: players cannot reach Snowball or the quest.
  A spawn (or an event spawn for Winter Veil) belongs to mod-miscellaneous's data, outside this package (DECISIONS 12).
- **R3 (low, not the module's): the loot rows of 50112 inserted twice.** `20260813194016_world.sql:22-24` inserts the three base
  keys of `creature_loot_template` 50112 with a plain INSERT (a duplicate key on a world built from the base). A data clean-up
  outside this package; open check 6.8 shows what each world holds.

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | F1 on no breath or a gap outside 5-17.5 s; F2 on no lock emote / aura in the window; F3 on a second lock outside 19-36.5 s; F4 on a breath or a swing while frozen; F5 on a heal other than 3-5 points in 4 s; F6 on no bolt, or one before 99 %; F7 on the reflector before the 6th fire hit or none; F10 on the emote before the 30th frost hit (a counted self Ice Lock) or none; F11 on no aura or bolts; F14, F16, F17 on a count or a window off, or any of them at a non-caster in sb-lock; F19-F21 on no nova, no block, a block at the victim, or a lifetime outside 23-43.5 s; K1 on a delay outside 5-6 h or a second "dies" line |
| 2. GM-set vs played | (the characters: 4) played: the walk in, the pull, the attack and the fight; GM-set: the hops, god mode, the health pool, the boss's 20 % damage, the fire and frost casts, the caster grant, Divine Shield, the reads, the kill (`.die`, FALLBACK: 817056 hp), the Restore |
| 3. places a player cannot reach | the vale itself today (R2): the GM hop is the only way in |
| 4. which world | W2: `.npc aiinfo` names the script on a C++ world and not on a rows world (a premise per world) |
| 5. shortcut kills | `.die` on the boss (FALLBACK: 817056 hp; `JustDied` runs as at a real kill); `.die` on four yetis in the Setup only |
| 6. anchored windows | every fight window hangs on `a` (the boss's own attack line) or on a read anchor (the unlock's 23131, the second lock emote, the frost emote), never a `wait_for` but the pull's |
| 7. scaled | none (the real timers; the boss's health cut by `.damage` only so the lock lasts) |
| 8. what the cards do not see | the E and U rows (section 3); the second fire requirement; the knock's throw; the sound; a GM bystander; a deserted lock (items 1-9) |
| 9. console errors | `forbid_err` from Setup; none expected on C++; on rows today "Script not found" is the start's, before the run |
| 10. staleness | `depends` = `core:modules/mod-wboss-snowball/`, `rows:<stamp of sb-rows>`, `trt:crates/trt/` |
| 11. Setup does only its subject | one hop to the boss, the premises, four yeti kills on the fight's side, god mode, the health pool, Two's summon (sb-lock) or the caster grant (sb-caster); no event start |
| 12. the lead's faction | One (Alliance): the boss is neutral to both factions (4.1) |

## DECISIONS (for the reviewer; the default first)

1. The card prefix.
   - Default: **`sb-`** with `sb_cards.py` (`sn-` and `sn_cards.py` belong to Stonetalon Mountains).
   - Alternative: `sn-snowball-*` ids (unique) and a second `sn_cards.py` in `test-cases/Snowball/`.
2. How many cards.
   - Default: **two**, sb-lock and sb-caster.
   - Alternative: three (the frost part as `sb-berserk`, its own pull), or sb-lock's Kill as its own card.
3. The caster for the knock, Blizzard and the mana check.
   - Default: One with `.learn 20216` and Divine Shield by `.aura 1020` (GM-set, FALLBACK).
   - Alternative: a lab Mage or Priest slot (none today; a new pdump), played without the grant.
4. The second fire requirement (F8).
   - Default: U (one fire unlock per run; the draw is read in R1's rows).
   - Alternative: a third lock in sb-lock unlocked by fire again, the hit count read (about 40 s more).
5. The quest 50330 (S4).
   - Default: no card (data and the core's kill credit, equal on both).
   - Alternative: `sb-quest` (accept at Gremm, the boss killed by `.damage` so the credit is One's, `.quest status 50330`, turn
     in, the sack in the bags).
6. The frost count's self test (D3).
   - Default: IS_PLAYER on the invoker (equal at the spot).
   - Alternative: the core request "a condition true when the target is the source".
7. The block's lifetime and interval (D4).
   - Default: rows only, 19 whole-second values by the exact draw (the interval's 0-999 ms lost, inside every window).
   - Alternative: the core request (a random object-data value; timer and lifetime from it), a smaller R1.
8. The respawn's draw (D2).
   - Default: no rows (the spawn's 18000-21600), if open check 6.2 shows a fresh draw at each respawn.
   - Alternative: a DEATH event with SET_RESPAWN_DELAY and the core request for a range.
9. Module defects 1-9.
   - Default: item 2 (the heal timer) and item 1 (the DRRS `if`) fixed on `fix/snowball-module`; items 3-9 notes.
   - Alternative: fix all; each behaviour change copied into R1 in the same package.
10. The rows timers.
    - Default: precise EventAI timers (equal to the C++ within one update).
    - Alternative: a spell list for the breath (ticks of 1.25-1.35 s; the windows hold it).
11. A GM bystander (F23).
    - Default: U (not played).
    - Alternative: Two in GM mode at a second block event, no block for him.
12. R2 and R3 (the unspawned Frosty, the double loot insert).
    - Default: leave them (not the module's); noted here only.
    - Alternative: a data fix in mod-miscellaneous's rows (a Frosty spawn) and a loot clean-up, outside this package.

## Counts

44 mechanic rows: M 18, E 20, U 6. 17 of the 18 M are read by the cards; W1 has none (a log read).

| Class | Rows |
|---|---|
| M (18) | W1, W2, F1, F2, F3, F4, F5, F6, F7, F10, F11, F14, F16, F17, F19, F20, F21, K1 |
| E (20) | W4, F9, F12, F13, F18, F24, F25, F26, K2, K3, K4, K5, K7, S1, S2, S3, S4, S5, S6, G1 |
| U (6) | W3, F8, F15, F22, F23, K6 |

D: 14:

| Class | Count | D |
|---|---|---|
| rows wrong | 1 | D1 |
| module wrong | 1 | D8 |
| open | 6 | D2, D3, D4, D5, D6, D7 |
| equal on both | 6 | D9, D10, D11, D12, D13, D14 |

Module defects: 9 items: low 4 (items 1-4), trivial 4 (items 5-8), doc 1 (item 9); no dangling pointer. Rows defects: 3 (R1 high;
R2, R3 low and not the module's). Rows wip: **needed** (R1, one package `sb-rows`, ids 5502301-5502399, no quest scripts; three
optional core requests: a "target is the source" condition, a random object-data value feeding a timer and a lifetime, a respawn
range).

Old cards: none of the module's; 16 cards keep with an overlap note (Sapphiron's ice block, Kel'Thuzad's 28479 / 28498, the Dire
Maul trap's 22856, Arctiras's 30094; section 2).

Open checks: 9 (6.1-6.9).

New cards: 2, led by One (Alliance):

| Folder | Cards |
|---|---|
| `Lock` | sb-lock |
| `Caster` | sb-caster |
