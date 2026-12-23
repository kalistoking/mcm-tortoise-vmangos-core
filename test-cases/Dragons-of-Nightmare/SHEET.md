# Dragons of Nightmare (maps 0 and 1, four spots, the world bosses 14887-14890): the audit sheet

Opus 5.5 (the coverage check of the world boss module). Same structure as `test-cases/Dark-Reaver/SHEET.md` and
`test-cases/Lord-Kazzak/SHEET.md`. A world boss is done like a dungeon, by its module and not by flat cards: measure the C++
first, then make the rows identical (rows that differ from the fixed C++ are a rows defect; where rows cannot say it, a
core request, not a divergence). Row ids (C4, TA6 ...) are cited in the quotes of the cards to be generated; D-numbers are the
parity differences of section 1.11.

It covers the whole module `modules/mod-wboss-dragons-of-nightmare`: **ten structs and six registered names** (`ed:263-296`):
`boss_dragon_of_nightmare` (one name for the four dragons, the factory `ed:240-261` picks the struct by entry),
`npc_dream_fog`, `npc_spirit_shade`, `npc_shade_of_taerar`, `npc_demented_druid` and the gameobject `go_putrid_shroom`. The base
struct `boss_dragon_of_nightmareAI` is used only through its four children: **no dead code**. The four dragons are **Ysondre
14887, Lethon 14888, Emeriss 14889, Taerar 14890** (level 63, rank 3, 832750 hp, faction 50), one spawn each:

| Spawn guid | Spawn id | Map, zone, spot | Holds on a C++ world (base variables) | Holds on a rows world today |
|---|---|---|---|---|
| 52350 | 14887 Ysondre | 0, The Hinterlands, Seradane (869.667, -3974.87, 145.827) | **Lethon 14888** | Ysondre 14887 |
| 52359 | 14888 Lethon | 1, Feralas, Dream Bough (-2872.66, 1884.25, 52.7336) | **Taerar 14890** | Lethon 14888 |
| 52364 | 14889 Emeriss | 0, Duskwood, Twilight Grove (-10428.8, -392.176, 43.7411), a 17-point path | **Ysondre 14887** | Emeriss 14889 |
| 52357 | 14890 Taerar | 1, Ashenvale, Bough Shadow (3301.05, -3732.57, 173.544) | **Emeriss 14889** | Taerar 14890 |

**The permutation is the module's** (`ed:14-23`, `ed:240-246`): at every AI start (the load, and every respawn by
`SetAInitializeOnRespawn`, `ed:31`, `Cr:801-806`) the spawn's own id names a saved variable 30004-30007 and the dragon becomes the
entry that variable holds. **The rotation is the core's** (`HE:252-308`, `HE:400-410`): the hard-coded world event 66 starts when
the saved respawn time 30002 has passed and, once all four are dead and 300 event updates have counted down, sets a respawn 4-7
days on, shuffles the four entries into 30004-30007 and stops. Off the module the rotation still runs (it is core C++ on both
modes), but nothing reads 30004-30007: each spawn stays its own dragon.

Every dragon in a fight (`ed:63-126`): Mark of Nature 25041 on itself at the pull; Aura of Nature 25044 every 3-5 s; Seeping Fog
(two Dream Fogs 15224) at 20 s, then every 120.3 s; Noxious Breath 24818 at 7-10 s, then 9-11 s; Tail Sweep 15847 at 10 s, then
6-8 s; Summon Player 24776 on a victim out of reach or sight for 6 s; an evade outside its home area; **a special ability below
75, 50 and 25 %**. Each dragon's own (`ys`, `le`, `em`, `ta`):
- **Ysondre**: Lightning Wave 24819; the special summons Demented Druid Spirits 15260 (0.75 per player, at least 3, at most 15),
  each with Moonfire, Curse of Thorns and Silence.
- **Lethon**: Shadow Bolt Whirl 24834 from the pull; the special is Draw Spirit 24811 (a stun on every player near): each player
  hit leaves a Spirit Shade 15261 that walks to Lethon and heals him 15000 (Dark Offering 24804).
- **Emeriss**: Emeriss Aura 24906 every 10 s (a player who dies under it grows a Putrid Mushroom 180517, deleted after 121 s);
  Volatile Infection 24928; the special is Corruption of the Earth 24910.
- **Taerar**: Arcane Blast 24857, Bellowing Roar 22686; the special banishes him (Self Stun 24883, not selectable) and summons
  three Shades of Taerar 15302 (Acid Breath, Poison Cloud) until the three die or 120 s pass.

**Count:** 87 mechanic rows: M 53, E 28, U 6. Every M row is read by a card. **Cards: 5** new (`dn-` prefix, free in `test-cases/`
and in the flat cards): **dn-spots, dn-ysondre, dn-lethon, dn-emeriss, dn-taerar**. No old card covers the module (section 2).
**Rows today** (fork/1181dev **f60763ae0**, the base world and every dated update): the four dragons and the four adds have
`ai_name` '' and their script names, `spell_list_id` 0; no EventAI row names any of them. On a rows world each dragon is a plain
melee elite at its own spot: no aura, no fog, no breath, no sweep, no special, no add, no yell, no permutation. **A rows wip
package is needed** (R1, section 8.2; free ids **5503501-5503599**, do not build now). **D: 17** (rows wrong 4, module wrong 3,
open 4, accepted 1, rows equal 5). **Module defects: 10 items** (medium 1, low 3, trivial 5, doc 1). **Rows defects: 2** (R1
high; R2 low, not the module's). **Lead faction (4.1):** One, the level 60 Human Paladin (Alliance, alone): the dragons are
hostile to both factions and three of the four spots lie in contested zones (neutral content).

Research only: no run, no MySQL, no lab, no live client. Live-only facts are open checks in section 6; lab questions in section 7.
Sources:

- **C++** = `modules/mod-wboss-dragons-of-nightmare/` on fork/1181dev **f60763ae0** (the module's last commit **bfc12d0a1**). This
  worktree is dn-sheet off fork tc/cards-new-way 2c5456eaa; its module differs from fork/1181dev only in the README's and the
  loader comment's wording. 1016 + 22 lines of C++, the README and the conf:
  - `ed` = `src/event_dragons_of_nightmare.cpp` (298):
    - `ed:14-23` `GetDrakeVar`: Ysondre -> `VAR_PERM_1` 30004, Lethon -> 30005, Emeriss -> 30006, any other (Taerar) -> 30007.
    - `ed:25-32` the base constructor: `Reset()`, `SetAInitializeOnRespawn(true)`.
    - `ed:34-43` `Reset`: Aura of Nature 0, Seeping Fog 20000, Noxious Breath `urand(7000, 10000)`, Tail Sweep 10000, Summon
      Player 0, the special counter 1.
    - `ed:45-48` `Aggro`: `DoCastSpellIfCan(self, 25041, CF_TRIGGERED | CF_AURA_NOT_PRESENT)`.
    - `ed:50-56` `EnterEvadeMode`: `RemoveGuardians()`, 25041 removed, `ScriptedAI::EnterEvadeMode`. `ed:58-61` `JustDied`: the
      base only.
    - `ed:63-126` `UpdateAI`: the victim gate `ed:65`; Aura of Nature 25044 on itself, re-armed `urand(3000, 5000)` only on
      `CAST_OK` `ed:68-74`; `EnterEvadeIfOutOfHomeArea()` `ed:76` (no `return` after it); the special `ed:78-79` (`health % <
      100 - counter * 25` and `DoSpecialAbility()` -> `++counter`); `if (!UpdateDragonAI(diff)) return;` `ed:81-82`; Summon
      Player 24776 triggered on the victim after more than 6000 ms out of melee reach or out of sight `ed:84-97`; Seeping Fog
      24813 and 24814, both triggered, then `2 * MINUTE + 300` ms `ed:99-107`; Noxious Breath 24818 on the victim, `urand(9000,
      11000)` on `CAST_OK` `ed:109-115`; Tail Sweep 15847 on itself, `urand(6000, 8000)` on `CAST_OK` `ed:117-123`; melee `ed:125`.
    - `ed:132-196` `npc_dream_fogAI` (a `ScriptedPetAI`, aggressive): `ResetCreature` casts 24777 triggered, aura not present
      `ed:150-153`; `AttackedBy` empty; `GetNextTarget` `ed:157-172` (the owner's `SelectAttackingTarget(RANDOM, 0,
      PLAYER_NOT_GM)`); `ChangeTarget` `ed:174-184` (the old victim's threat -100 %, `AttackStart`, `urand(6000, 10000)`);
      `UpdatePetAI` `ed:186-195` (at contact distance the timer is reset to `urand(4000, 8000)`).
    - `ed:202-213` `go_putrid_shroomAI`: `2 * MINUTE + 1000` ms, then `me->Delete()`.
    - `ed:215-238` the `GetAI` factories; `ed:240-261` `GetAI_boss_dragon_of_nightmare`: `GetSavedVariable(var, 0)`; non-zero and
      not the entry -> `UpdateEntry`; the struct by entry; any other entry -> `nullptr`.
    - `ed:263-296` the registration of the six names.
  - `eh` = `src/event_dragons_of_nightmare.h` (157): the spells 24813, 24814, 24818, 15847, 25041, 25044, 24776; 15224, 24777; the
    structs (`eh:30`, `eh:51`, `eh:64`, `eh:75`, `eh:94`, `eh:107`, `eh:123`, `eh:134`, `eh:146`); the Spirit Shade's empty
    `EnterCombat`, `AttackedBy`, `AttackStart`, `EnterEvadeMode`.
  - `ys` = `src/boss_ysondre.cpp` (160): texts -1000360 (aggro), -1000361 (druids); Lightning Wave 24819; 24795 (unused); Curse
    of Thorns 16247, Moonfire 24957, Silence 6726; 15260. `ys:38-43` `Reset` (Lightning Wave `urand(10000, 13000)`); `ys:45-50`
    the aggro yell; `ys:52-59` `JustSummoned` (a druid attacks a random non-GM player); `ys:61-84` `DoSpecialAbility` (live
    non-GM players on the threat list `ys:63-71`, `uint8 amount = count < 20 ? count * 0.75f : 15` `ys:73`, at least 3 `ys:74`,
    `DoSpawnCreature(15260, 0, 0, 0, 0, TEMPSUMMON_TIMED_DESPAWN_OUT_OF_COMBAT, 30)` `ys:78`, the yell, always `true`);
    `ys:86-100` Lightning Wave on a random non-GM player, `urand(8000, 12000)`; `ys:106-158` `npc_demented_druidAI` (Curse of
    Thorns 4-10 s on a random player without it, then 13-16 s; Moonfire 1-5 s on the victim, then 3-6 s; Silence 5-12 s on a
    random mana player, then 10-14 s; melee).
  - `le` = `src/boss_lethon.cpp` (136): texts -1000590 (aggro), -1000591 (shades); 24834, 24811, 24804, 15261. `le:31-36` `Reset`
    (24834 removed); `le:38-44` `Aggro` (24834 triggered, aura not present; the yell); `le:46-69` `SpellHitTarget` (24811 on a
    player: `SummonCreature(15261, the player's spot, TEMPSUMMON_TIMED_OR_DEAD_DESPAWN, 60000)`, the player's `UNIT_FIELD_BYTES_0`
    and display copied, Lethon's guid kept); `le:71-75` `SummonedMovementInform` (a shade at the end of a follow casts 24804 on
    Lethon, triggered); `le:77-87` `DoSpecialAbility` (24811 and the yell on `CAST_OK`); `le:93-134` `npc_spirit_shadeAI`
    (`Reset`: 2500 ms, `VISIBILITY_OFF`; 24804 hit -> `ForcedDespawn(300)`; after the delay, once: visible; Lethon within 5 yd ->
    24804 triggered on him, else `MoveFollow(Lethon)`; no Lethon -> `ForcedDespawn()`).
  - `em` = `src/boss_emeriss.cpp` (83): texts -1000401 (aggro), -1000402 (corruption); 24906, 24928, 24910. `em:32-38` `Reset`
    (Emeriss Aura 0, Volatile Infection `urand(11000, 13000)`); `em:40-45` the aggro yell; `em:47-57` `DoSpecialAbility` (24910,
    on `CAST_OK` the yell and `true`); `em:59-81` Emeriss Aura 24906 every 10000 on `CAST_OK`, Volatile Infection on a random
    non-GM player without it, `urand(10000, 16000)` on `CAST_OK`.
  - `ta` = `src/boss_taerar.cpp` (182): texts -1000399 (aggro), -1000400 (shades); 24857, 22686, 24841-24843, 24883, 24839, 24840,
    15302. `ta:41-50` `Reset` (Arcane Blast `urand(11000, 13000)`, Bellowing Roar `urand(27000, 30000)`, the banish 0, the dead
    count 0); `ta:52-57` the aggro yell; `ta:59-64` `EnterEvadeMode` (`DoUnbanish`, the base); `ta:66-84` `DoSpecialAbility`
    (24883 on `CAST_OK`; 24841, 24842, 24843 triggered; `UNIT_FLAG_NOT_SELECTABLE`; the yell; 120000); `ta:86-98`
    `SummonedCreatureJustDied` (15302 deaths counted; at 3 `DoUnbanish` and `RemoveGuardians`); `ta:100-107` `DoUnbanish` (24883
    removed, the flag off, the timer and the count 0); `ta:109-141` `UpdateDragonAI` (while banished:
    `UpdateLeashExtensionTime`, the count down, `return false`; Arcane Blast on a random non-GM player, `urand(10000, 16000)`;
    Bellowing Roar, `urand(25000, 28000)`); `ta:147-180` `npc_shade_of_taerarAI` (a `ScriptedPetAI`, aggressive; Acid Breath
    24839 on the victim at 10-12 s, then 10-15 s; Poison Cloud 24840 on itself at 8-15 s, then 15-20 s).
  - `ldr` = `src/mod_wboss_dragons_of_nightmare_loader.cpp` (22): `ldr:1-3` a comment with a task token; `ldr:15`
    `mod-wboss-dragons-of-nightmare.Enable` (default true); `ldr:17` the "disabled ... no script registered" line; `ldr:20`
    `AddSC_dragons_of_nightmare()`; `ldr:21` the "registered from the module" line.
  - `conf` = `conf/mod-wboss-dragons-of-nightmare.conf.dist`: `Enable = 1`.
  - `readme` = `README.md`: taken from `src/scripts/events/`; unloaded, the core gives the units their `ai_name`; it carries a
    task token and a tool reference (item 10).
- **Core** (this worktree; the same files on fork/1181dev):
  - `HE` = `src/game/HardcodedEvents.cpp`: `HE:252-308` `DragonsOfNightmare::Update` (the four found by entry, else the error
    "Only %u nightmare dragons exist"; active: dead dragons get the maximum respawn time; all dead: 30001 counted down from 300,
    then the respawn 4-7 days on saved in 30002, `PermutateDragons`, the stop; inactive: 30002 in the past -> the start);
    `HE:310` `Enable` (empty); `HE:315` `Disable`; `HE:341-377` the alive count; `HE:379-396` `LoadDragons`
    (`GetOneCreatureByEntry`); `HE:400-410` `PermutateDragons` (Lethon, Emeriss, Ysondre, Taerar shuffled into 30004-30007);
    `HE:1548` the registration. `HEh` = `HardcodedEvents.h:110-140`.
  - `OM` = `src/game/ObjectMgr.h:552-578`: 30000 (unused), 30001 `VAR_REQ_UPDATE`, 30002 `VAR_RESP_TIME`, 30003 (unused),
    30004-30007 `VAR_PERM_1..4`, `DEF_STOP_DELAY` 300; the entries and the guids 52350, 52359, 52364, 52357. `OMc` =
    `ObjectMgr.cpp:518-519`, `OMc:624`: **the saved variables live in the characters database's `variables`**.
  - `GEM` = `GameEventMgr.cpp:73-100` (a hard-coded event's `Enable` at its start), `GEM:620-640` (the hard-coded events updated
    every `GameEventMgr::Update`).
  - `SAI` = `AI/ScriptedAI.cpp:13-25` (the home area from the area at construction; the evade-out-of-home flag from
    `spawn_flags` 0x20, `Object.h:213`), `SAI:88-106` `EnterEvadeMode` (`RemoveAurasAtReset`, threat, combat, home, `Reset`),
    `SAI:345-353` `EnterEvadeIfOutOfHomeArea`.
  - `Cr` = `Objects/Creature.cpp:770-782` (a respawn goes back to the spawn's id first), `Cr:801-806` (`AIM_Initialize` at a
    respawn under `CSTATE_INIT_AI_ON_RESPAWN`).
  - `U` = `Objects/Unit.cpp:1420-1437` (a dying temporary summon tells its summoner, a dying guardian its owner:
    `SummonedCreatureJustDied`), `U:5601` `RemoveGuardians`, `U:11133-11143` `CanReachWithMeleeAutoAttack` (a null victim is
    false).
  - `SA` = `Spells/SpellAuras.cpp:1270-1274` (24834 ticks one of 24820-24823 / 24835-24838), `SA:1844-1849` (24906 removed by a
    death -> the player casts 24904), `SA:1851-1855` (25042 removed by a death -> 25040 Mark of Nature).
  - `SE` = `Spells/SpellEffects.cpp:1084-1090` (25044 on a target with 25040 -> 25043, the stun), `SE:5199-5202` (a knockback
    removes Sleep 24778).
  - `TMG` = `Movement/TargetedMovementGenerator.cpp:650`, `TMG:747-762` (a follow that arrives informs the unit and its
    summoner: `SummonedMovementInform(FOLLOW_MOTION_TYPE)`).
  - `Cmd` = `Chat/Commands.cpp:9142` `.go creature` (by guid, `id <entry>` or name, all through the spawn data: it finds a
    dragon by its spawn's id, not by its live entry).
  - `Cond` = `Conditions.cpp:649-658` `CONDITION_SAVED_VARIABLE` 70 (a saved variable against a value; the reverse flag for
    below).
  - `SMh` = fork/1181dev `ScriptMgr.h` (`UPDATE_ENTRY` 27 `:196`, `TEMP_SUMMON_CREATURE` 10 `:124`, `REMOVE_GUARDIANS` 56 `:285`,
    `SUMMON_OBJECT` 76 `:380`, `SET_VISIBILITY` 103 `:484`, `EXTEND_LEASH` 157 `:695`); `EAI` = fork/1181dev
    `CreatureEventAI.h` (events 0-41: `SPAWNED` 11, `SUMMONED_JUST_DIED` 25, `MOVEMENT_INFORM` 29, `SPELL_HIT_TARGET` 36).
- **Rows** (the base world, every dated update to fork/1181dev f60763ae0):
  - `ctb` = `sql/base/tw_world_creature_template.sql:118`, and `w0510` = `sql/database_updates/world/20260510092659_world.sql`
    (REPLACE) `:10418-10421` (14887-14890), `:10602` (15224), `:10614-10615` (15260, 15261), `:10630` (15302): the four dragons
    level 63, rank 3, 832750 hp, faction 50, `unit_flags` 32832, `flags_extra` 2129920, `spell_list_id` 0, `ai_name` '',
    'boss_dragon_of_nightmare'; displays 15364 (Ysondre), 15365 (Lethon), 15366 (Emeriss), 15363 (Taerar); Taerar `speed_run`
    1.71429. 15224 Dream Fog (63, rank 1, 1000 hp, faction 50, `unit_flags` 33554434, 'npc_dream_fog'); 15260 Demented Druid
    Spirit (60, 2686 hp, equipment 15260, 'npc_demented_druid'); 15261 Spirit Shade (60, 1 hp, faction 16, 'npc_spirit_shade');
    15302 Shade of Taerar (63, rank 1, 96100 hp, 'npc_shade_of_taerar'). Every one `ai_name` ''.
  - `w0511` = `20260511053220_world.sql:515000-515003` (`loot_id` 2000146-2000149), `:516315-516318` (the copies' loot);
    `w1019` = `20261019150918_world.sql:5` (`dmg_multiplier` 1.0 for 14887). `w0510:2109-2112`: the copies 63109 Lethon, 63110
    Emeriss, 63111 Taerar, 63112 Ysondre (`ai_name` 'EventAI', no script, no EventAI row, no spawn; R2).
  - `cre` = `tw_world_creature.sql:60-61`: the four spawns of the table above, `spawntimesecs` 999999999, `spawn_flags` 33
    (active, evade out of the home area); 52364 `wander` 5, `movement_type` 2. `cm` = `tw_world_creature_movement.sql:47`: 52364's
    17 points (x -10432 .. -10510, y -397 .. -497). No dated update touches the spawns.
  - `gev` = `tw_world_game_event.sql:47`: event 66 'Dragons of Nightmare Spawn', length 999999999, `hardcoded` 1. `gec` =
    `tw_world_game_event_creature.sql:39`: the four guids in event 66. No pool, addon, linking or event-gameobject row.
  - `var` = `tw_world_variables.sql:39`: 30001 = 300, 30002 = 1697135773 (2023, in the past), 30004 = 14888, 30005 = 14890,
    30006 = 14887, 30007 = 14889. The core reads `variables` from the characters database (`OMc:624`): what a lab world holds
    there is open check 6.3.
  - `stx` = `tw_world_script_texts.sql:52` (type 6, a zone yell): -1000360 "The strands of LIFE have been severed! The Dreamers
    must be avenged!", -1000361 "Come forth, ye Dreamers - and claim your vengeance!", -1000399 "Peace is but a fleeting dream!
    Let the NIGHTMARE reign!", -1000400 "Children of Madness - I release you upon this world!", -1000401 "Hope is a DISEASE of
    the soul! This land shall wither and die!", -1000402 "Taste your world's corruption!", -1000590 "I can sense the SHADOW on
    your hearts. There can be no rest for the wicked!", -1000591 "Your wicked souls shall feed my power!".
  - `got` = `tw_world_gameobject_template.sql:72` (and `20260508192404_world.sql:8420`): 180517 Putrid Mushroom, type 6 (a trap),
    faction 50, level 63, radius 10, spell 24871, 'go_putrid_shroom'. No gameobject spawn.
  - `sst` = `tw_world_spell_script_target.sql:42`: 24804 -> creature 14888.
  - `st` = `tw_world_spell_template.sql`: 24776 `:19404` (teleport to the caster), 24777 `:19405` (24778 every 1 s), 24778
    `:19406` (a stun), 24795 `:19422`, 24804 `:19430` (heal 15000), 24811 `:19436` (an area stun and a dummy), 24813 / 24814
    `:19437-19438` (a guardian 15224), 24818 `:19440`, 24819 `:19441`, 24834 `:19452` (a trigger every 5 s), 24839 `:19457`,
    24840 `:19458` (a persistent area), 24841-24843 `:19459-19461` (a guardian 15302), 24857 `:19476` (a knockback), 24883
    `:19495` (a stun), 24904 `:19516` (the gameobject 180517), 24906 `:19518` (an area dummy aura), 24910 `:19522` (20 % of
    health every 2 s, an area), 24928 / 24929 `:19540-19541` (875 every 5 s, an area), 25040-25044 `:19650-19654`, 15847
    `:12195` (600 and a knockback, a cone behind), 22686 `:17520` (an area fear), 16247 `:12544`, 6726 `:5715`, 24957 `:19569`.
  - No `creature_ai_events`, `creature_ai_scripts`, `creature_spells` link (14890's list is an unrelated 'Zanzil Hunter', not
    linked), `*_as_rows.sql` or restore pair names any of these units. The id block **5503501-5503599** has no hit in the
    worktree's `sql/`, `modules/`, `src/`, on fork/1181dev, in `Claude outputs/d6-wip/` or in `test-cases/`.
- **Old cards**: trt `Claude outputs/karty/test/*.toml` and every `test-cases/**` on fork/tc/cards-new-way (section 2).

## 1. Inventory

### 1.1 Units, spells, texts

| Unit | Entry | Script | Spawned by | Despawn |
|---|---|---|---|---|
| Ysondre / Lethon / Emeriss / Taerar | 14887-14890 | boss_dragon_of_nightmare | `cre`, event 66 | the event's respawn (`HE`) |
| Dream Fog | 15224 | npc_dream_fog | Seeping Fog 24813 / 24814, a guardian | the evade's `RemoveGuardians`; the spell's own duration |
| Demented Druid Spirit | 15260 | npc_demented_druid | `DoSpawnCreature` (`ys:78`) | 30 ms out of combat |
| Spirit Shade | 15261 | npc_spirit_shade | `SummonCreature` (`le:59`) | 0.3 s after its offering; 60 s; no Lethon |
| Shade of Taerar | 15302 | npc_shade_of_taerar | 24841-24843, a guardian | the third death's `RemoveGuardians`; the evade |
| Putrid Mushroom (gameobject) | 180517 | go_putrid_shroom | 24904 from a dying player (`SA:1844-1849`) | `Delete` after 121 s |

Texts: the eight of `stx`, each a zone yell (`DoScriptText`). The spells: `st` (Sources).

### 1.2 The way in

A dragon is found by its **live entry**, which the permutation decides at run time: `.go creature <guid>` lands a GM at a spot,
`.go creature id <entry>` finds the spawn whose own id is that entry (`Cmd:9142`), which on a C++ world holds another dragon. So
each card's Setup hops to the spot the base variables give its dragon (the table above), reads `.npc info` (Entry), and on a
miss tries the other three spots in a fixed order, stopping at the match: up to four hops (a `setup_reason`, "the spot is
decided at run time by the saved variables, `ed:240-246`, `HE:400-410`; `.go creature id` reads the spawn's id"). All four
stand on open ground in their groves; the Duskwood dragon walks the 17-point path (`cm`), so its spot is read live (`gps_probe`)
before the stand 35 yd off is built. A level 60 is pulled from about 20 yd by a level 63 (detection 20): the Setup stands One
35 yd off, GM on, and One walks in GM off. What else is hostile at each spot is open check 6.8: the runs found the Dreamstalker 12498
(guid 34181, faction 50, respawn 600 s) below Taerar's ledge at 52357, where a knockback or Summon Player lands One, and round 5 found
the slope's foot, where the knockbacks carry the fight: the Phantim 5314 (guid 33284, a waypoint path, respawn 5400 s) and the Emeraldon
camp (guids 33212, 33213, 33244 within 3 yd, a random entry of 12474 Boughguard, 12475 Tree Warder, 12476 Oracle; respawn 1800 s), whose
Oracle heals Taerar (20664). A knockback or the Roar's fear throws One farther down the slope (north to 3239 -3660, west to 3170 -3767),
so three more Emeraldon camps of the same kind count: 33211 (33227, 33242), 33214 (33215, 33246) and 33230 (33231, 33245), each within
45 yd of a point One stood on in the fight in the runs to 2026-11-23. The Setup kills the six camps when the dragon stands there (one hop
each; `tw_world_creature.sql`).

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the module's startup line | `ldr:17` / `ldr:21` | none, or `ldr:17` (Enable 0); a "Script not found" line per script name | none: the world log at start, open check 6.7 | E | n/a | none |
| W2 | the AI class tells the worlds apart | the dragon's struct (`ed:248-257`) | EventAI (R1, applied: `ai_name` 'EventAI', class CreatureEventAI) | Setup: `.npc aiinfo` on the dragon, recorded; step Mode C++ wants its struct (boss_ysondreAI, boss_lethonAI, boss_emerissAI, boss_taerarAI), step Mode rows wants CreatureEventAI and not the struct; each expect-failed on the other mode's worlds | M | D15 | dn-ysondre, dn-lethon, dn-emeriss, dn-taerar |
| W3 | the module unloaded while running | the AI stays on the live dragons until a reload | the rows from the next load | none: `module unload` is a console command | U | D16 | none |
| W4 | ten structs, six names: no dead code | `ed:263-296`, `eh:30-146`, `ed:132` | n/a | none: reading | E | n/a | none |
| W5 | the knob `Enable` (default 1) | `ldr:15`, `conf` | n/a | none: W2 proves the world; the conf value is open check 6.7 | E | n/a | none |

### 1.4 The spots, "P"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| P1 | at its AI start each spawn becomes the entry its variable holds (Ysondre's spot 30004, Lethon's 30005, Emeriss's 30006, Taerar's 30007) | `ed:14-23`, `ed:240-246` | none (R1: SPAWNED, UPDATE_ENTRY 27 under `CONDITION_SAVED_VARIABLE` 70, one row per entry) | dn-spots: at each of 52350, 52359, 52364, 52357 the live `.npc info` Entry equals the map of open check 6.3 (the base map: 14888, 14890, 14887, 14889) | M | D4 | dn-spots |
| P2 | the four spots hold four different dragons | `ed:240-246`, `HE:400-410` | today: each spot its own id (also four different) | dn-spots: four distinct entries, each in 14887-14890 | M | D4 | dn-spots |
| P3 | a respawn goes back to the spawn's id, then the AI start applies the variable again | `ed:31`, `Cr:770-782`, `Cr:801-806` | none (R1: the SPAWNED row runs at each respawn) | dn-spots: the dragon at 52350 `.die`, `.respawn`: `.npc info` Entry as before the kill, `.npc aiinfo` the same struct | M | D4 | dn-spots |
| P4 | a variable of 0 (a characters database without the rows) or an unknown entry: no change, or no AI | `ed:244`, `ed:258-259` | n/a | none: reading (item 8) | E | n/a | none |

### 1.5 Every dragon, "C"

Times are from the dragon's first update with a victim (mark `a`, 5.1). A C++ timer `T` fires on the first update after `T` ms of
updates with a victim; R1 copies each with an `EFLAG_PRECISE` EventAI timer. The C rows are read on each of the four dragon cards
(the same windows), so every dragon's common block is proven on its own entry.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| C1 | Mark of Nature 25041 on itself at the pull, triggered, aura not present | `ed:45-48` | none (R1: AGGRO, CAST 25041 triggered) | Pull: `.list auras` on the dragon at a+2 "id: 25041 " | M | D1 | the four dragon cards |
| C2 | 25041's pulse puts 25042 on the players near every 10 s | `ed:45-48`, `st:19651-19652` | none (follows C1) | Fight: `.list auras` on One at a+12 "id: 25042 " | M | D1 | the four dragon cards |
| C3 | Aura of Nature 25044 on itself every 3-5 s from the first update, re-armed only on `CAST_OK` | `ed:68-74` | none (R1: TIMER_IN_COMBAT 0/0/3000/5000, `EFLAG_CHECK_RESULT`) | Fight: wire `spell 25044 by <entry>` first in a-0.5..a+1.5; at least 8 lines in a..a+40, no two less than 2.5 s apart | M | D1 | the four dragon cards |
| C4 | Seeping Fog 24813 and 24814, triggered, at 20 s: two Dream Fogs 15224 | `ed:99-107`, `st:19437-19438` | none (R1: a 20000 timer, CAST 24813 and 24814 triggered) | Fight: `seen 15224` two new guids in a+19..a+21.5; no `seen 15224` in a..a+19 (24813 and 24814 are triggered with no visual, so the core sends no spell packet for them, `Spell.cpp:7896-7900` `IsNeedSendToClient`; the fogs are the cast's only wire trace) | M | D1 | the four dragon cards |
| C5 | Seeping Fog again every 120.3 s | `ed:105` | none (R1: repeat 120300) | Fight (long): `seen 15224` two new guids in a+139.3..a+141.8, none in a+22..a+139.3 | M | D1 | dn-ysondre |
| C6 | a Dream Fog wears Dream Fog 24777 (Sleep 24778 every 1 s around it) | `ed:150-153`, `st:19405` | none (R1: 15224 SPAWNED, CAST 24777 triggered) | Fight: wire `spell 24778 by 15224` from each of the two fogs in a+20..a+24 (the aura's every-1 s cast; the fog is NOT_SELECTABLE, so `TargetByName('Dream Fog')` finds none and `.list auras` cannot be read on it) | M | D1 | the four dragon cards |
| C7 | a Dream Fog goes for a random attacker of its owner (alone: One) | `ed:157-184` | none (R1: 15224's own target rows, D9) | Fight: `target 15224 -> player` or `attack start by 15224 on player` for each fog guid in a+19..a+23 | M | D1 | the four dragon cards |
| C8 | the fog's switch to another attacker every 6-10 s (4-8 s after contact), the old victim's threat dropped | `ed:174-195` | D9 | none: needs a second player on the dragon (DECISIONS 2) | U | D9 | none |
| C9 | the fog's Sleep 24778 on a player it reaches | `st:19405-19406` | follows C6 | Fight: at least one wire `spell 24778 by 15224 hit on player` in a+20..a+40; dn-taerar in Banish 1 over the fogs' whole life, a+20..k3, read as the last such line at or before k3 (`latest`; Arcane Blast moves One through the Fight and the slow fogs re-path: the first hit fell at a+106 on i2, in the Fight on w1, and none came in Banish 1 when the knockback left One a 67 s path away; 7.9) | M | D1 | the four dragon cards |
| C10 | a knockback (Tail Sweep, Arcane Blast) wakes a sleeper | `SE:5199-5202` | the same core | none: core, both modes | E | D13 | none |
| C11 | Noxious Breath 24818 on the victim at 7-10 s, then 9-11 s on `CAST_OK` | `ed:109-115` | none (R1: 7000/10000/9000/11000, check result) | Fight: wire `spell 24818 by <entry>` first in a+6..a+11.5, each later 8..12.5 s after the one before (dn-taerar 8..23.5 s: a breath due while the knocked-back One is outside its cone is lost, 7.9); `.list auras` on One at a+12 "id: 24818 " | M | D1 | the four dragon cards |
| C12 | Tail Sweep 15847 at 10 s, then 6-8 s on `CAST_OK` | `ed:117-123` | none (R1: 10000/10000/6000/8000, check result) | Fight: wire `spell 15847 by <entry>` first in a+9..a+11.5, each later 5..9.5 s after the one before | M | D1 | the four dragon cards |
| C13 | Summon Player 24776 on a victim out of melee reach or sight for more than 6 s | `ed:84-97` | none (R1 would need a reach test: core request candidate) | none: One alone is chased; the dragon never loses reach for 6 s (DECISIONS 3) | U | D1 | none |
| C14 | the evade outside the home area | `ed:76`, `SAI:13-25`, `SAI:345-353`, `cre` `spawn_flags` 0x20 | R1: an area test is not a row (core request candidate) | none: the area borders around each grove are unknown (DECISIONS 4) | U | D6 | none |
| C15 | the special below 75, 50 and 25 % (strictly below), one per update | `ed:78-79` | none (R1: HP events 74/49/24 max, integer percent: the same edges) | HP pushes: none at 624563 (75.00006 %), one at 624562; none at 416375 (50.0 %), one at 416374; none at 208188, one at 208187: the dragon's own special line (YS3, LE5, EM5, TA4) | M | D1, D12 | the four dragon cards |
| C16 | a hit across two marks gives the second special one update later | `ed:78-79` | R1: both HP events in the same update | none: reading | E | D12 | none |
| C17 | the evade removes the guardians (the fogs, Taerar's shades) and 25041 | `ed:50-56`, `U:5601` | none (R1: EVADE, REMOVE_GUARDIANS 56, REMOVE_AURA 25041) | Evade: wire `gone` for each 15224 guid still seen, in e..e+2.5; `.list auras` on the dragon at e+4 without "id: 25041 " | M | D1 | the four dragon cards |
| C18 | after an evade the next pull starts over (the aggro yell, 25041, the timers, the special counter) | `ed:34-43`, `SAI:88-106` | none (R1 rows re-arm at the next AGGRO) | Re-pull: the aggro yell in p-1..p+2, `.list auras` on the dragon at p+2 "id: 25041 ", `spell 25044 by <entry>` in p-0.5..p+1.5; the attack within 21 s of the mark `pp`, set before the GM off (w1: the walking Emeriss took One up at the GM off itself) | M | D1 | dn-emeriss |
| C19 | melee | `ed:125` | the core's melee | none | E | equal | none |
| C20 | the random picks skip GMs and the dead | `ed:163`, `ys:91`, `em:73`, `ta:125` | R1: target type random player | none: reading | E | n/a | none |
| C21 | a player who dies with 25042 gets Mark of Nature 25040 | `SA:1851-1855` | the same core, once R1 casts 25041 | Death: `.list auras` on One (dead) at d+2 "id: 25040 " | M | D13 | dn-emeriss |
| C22 | Aura of Nature stuns a marked player (25043) | `SE:1084-1090`, `ed:68-74` | the same core, once R1 casts 25044 | Re-pull: wire `spell 25043` on player, or `.list auras` on One "id: 25043 ", in p..p+7 | M | D13 | dn-emeriss |
| C23 | the dragon's death (the base hook only; the event's count and respawn are the core's) | `ed:58-61`, `HE:341-377` | the same core | none: G3 | E | D14 | none |

### 1.6 Ysondre, "YS"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| YS1 | the aggro yell -1000360 | `ys:45-50`, `stx` | none (R1: AGGRO, TALK) | Pull: `CHAT_MSG_MONSTER_YELL` "The strands of LIFE have been severed! The Dreamers must be avenged!" from Ysondre in a-1..a+2 (benilla, unverified) | M | D3 | dn-ysondre |
| YS2 | Lightning Wave 24819 on a random player at 10-13 s, then 8-12 s | `ys:38-43`, `ys:86-100` | none (R1: 10000/13000/8000/12000) | Fight: wire `spell 24819 by 14887` first in a+9..a+14.5, each later 7..13.5 s after the one before | M | D2 | dn-ysondre |
| YS3 | the special: Demented Druid Spirits 15260 at Ysondre (alone: 3) and the yell -1000361 | `ys:61-84` | none (R1: HP events, 3 x TEMP_SUMMON, TALK) | HP pushes: in x1..x1+2.5 (and y1, z1) `seen 15260` exactly three new guids and the yell "Come forth, ye Dreamers - and claim your vengeance!" (the dash as benilla shows it, 7.1); none in x0..x1 | M | D2, D3 | dn-ysondre |
| YS4 | the druid count from the live non-GM players: 0.75 each, at least 3, 15 from 20 on | `ys:63-74` | R1: a fixed 3 (D11) | none: needs 4 or more players | U | D11 | none |
| YS5 | each druid attacks a random non-GM player | `ys:52-59` | none (R1: 15260 SPAWNED, ATTACK random player) | HP pushes: `target 15260 -> player` or `attack start by 15260 on player` for each new druid in x1..x1+3 | M | D2 | dn-ysondre |
| YS6 | the druid's Moonfire 24957 on its victim at 1-5 s, then 3-6 s | `ys:106-158` | none (R1: 15260 timers) | HP pushes: wire `spell 24957 by 15260` at least once in x1..x1+6.5 | M | D2 | dn-ysondre |
| YS7 | the druid's Curse of Thorns 16247 on a random player without it, at 4-10 s, then 13-16 s | `ys:106-158` | none (R1) | HP pushes: wire `spell 16247 by 15260` in x1+3..x1+11.5; `.list auras` on One at x1+12 "id: 16247 " | M | D2 | dn-ysondre |
| YS8 | the druid's Silence 6726 on a random mana player at 5-12 s, then 10-14 s | `ys:106-158` | none (R1) | HP pushes: wire `spell 6726 by 15260` in x1+4..x1+13.5 (the card's lead is Pali, the Paladin, who has mana; One, a Warrior, is never chosen) | M | D2 | dn-ysondre |
| YS9 | the druids despawn 30 ms after they leave combat | `ys:78` | none (R1 copies the fixed value, item 2) | Evade: wire `gone` for every 15260 guid in e..e+3 | M | D7 | dn-ysondre |
| YS10 | 24795 (the summon spell) declared, not used | `ys:19` | n/a | none: reading (item 6) | E | n/a | none |

### 1.7 Lethon, "LE"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| LE1 | the aggro yell -1000590 | `le:38-44`, `stx` | none (R1) | Pull: "I can sense the SHADOW on your hearts. There can be no rest for the wicked!" in a-1..a+2 (benilla, unverified) | M | D3 | dn-lethon |
| LE2 | Shadow Bolt Whirl 24834 on itself at the pull | `le:38-44` | none (R1: AGGRO, CAST 24834 triggered) | Pull: `.list auras` on Lethon at a+2 "id: 24834 " | M | D2 | dn-lethon |
| LE3 | the whirl's volley every 5 s, one of 24820-24823 / 24835-24838 | `SA:1270-1274`, `st:19452` | the same core, once R1 casts 24834 | Fight: wire `spell 248xx by 14888` (any of the eight) at least 6 lines in a..a+40 | M | D13 | dn-lethon |
| LE4 | 24834 removed at the reset | `le:31-36` | none (R1: EVADE, REMOVE_AURA 24834) | Evade: `.list auras` on Lethon at e+4 without "id: 24834 " | M | D2 | dn-lethon |
| LE5 | the special: Draw Spirit 24811 (a stun on the players near) and the yell -1000591 | `le:77-87`, `st:19436` | none (R1: HP events, CAST 24811, TALK) | HP pushes: wire `spell 24811 by 14888` and "Your wicked souls shall feed my power!" in x1..x1+2.5 (and y1, z1); `.list auras` on One at x1+1 "id: 24811 " | M | D2, D3 | dn-lethon |
| LE6 | a Spirit Shade 15261 at each player hit (alone: one), 60 s or dead | `le:46-69` | none (R1: SPELL_HIT_TARGET 36, TEMP_SUMMON at the target) | HP pushes: `seen 15261` exactly one new guid in x1+2..x1+4 (it appears visible, LE8) | M | D2 | dn-lethon |
| LE7 | the shade wears its player's look (bytes 0, display) | `le:61-63` | R1: none (core request candidate, D10) | none: an NPC's display has no Lua read | U | D10 | none |
| LE8 | the shade hidden 2.5 s, then visible | `le:100-102`, `le:117` | none (R1: SPAWNED, SET_VISIBILITY 103 off, a 2500 timer on) | HP pushes: no `seen 15261` in x1..x1+2, the new guid in x1+2..x1+4 | M | D2 | dn-lethon |
| LE9 | within 5 yd the shade offers Dark Offering 24804 (heal 15000) at once, else it follows and offers on arrival | `le:71-75`, `le:111-131`, `TMG:747-762` | none (R1: the shade's rows, MOVEMENT_INFORM 29) | HP pushes: wire `spell 24804 by 15261` in x1+2..x1+8; `.npc info` on Lethon at x1+1 and at x1+9: the second health 15000 above the first (One's swing off, 5.1) | M | D2, D18 | dn-lethon |
| LE10 | the shade despawns 0.3 s after its offering | `le:105-109` | none (R1: SPELL_HIT 24804, DESPAWN 300) | HP pushes: wire `gone` for the shade's guid within 3.5 s of its `spell 24804` (the client's destroy reached the wire 2.28-2.34 s after the offering on the three i2 shades) | M | D2, D19 | dn-lethon |
| LE11 | no Lethon: the shade despawns at once | `le:126-127` | R1 | none: reading | E | n/a | none |
| LE12 | the shade takes no part in a fight (the empty hooks) | `eh:107-121` | R1: a passive template | none: reading | E | n/a | none |
| LE13 | 24804 may hit only 14888 | `sst` | the same row | none: data | E | D17 | none |

### 1.8 Emeriss, "EM"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| EM1 | the aggro yell -1000401 | `em:40-45`, `stx` | none (R1) | Pull: "Hope is a DISEASE of the soul! This land shall wither and die!" in a-1..a+2 (benilla, unverified) | M | D3 | dn-emeriss |
| EM2 | Emeriss Aura 24906 every 10 s from the first update, on `CAST_OK` | `em:59-81` | none (R1: 0/0/10000/10000, check result) | Fight: wire `spell 24906 by 14889` first in a-0.5..a+1.5, then 9..11.5 s apart, 4 lines in a..a+40; `.list auras` on One at a+2 "id: 24906 " | M | D2 | dn-emeriss |
| EM3 | Volatile Infection 24928 on a random player without it, at 11-13 s, then 10-16 s | `em:59-81`, `st:19540` | none (R1) | Fight: wire `spell 24928 by 14889` first in a+10..a+14.5; `.list auras` on One at a+15 "id: 24928 " | M | D2 | dn-emeriss |
| EM4 | 24928's pulse 24929 (875 around the player every 5 s) | `st:19540-19541` | the same core | none: spell data | E | D13 | none |
| EM5 | the special: Corruption of the Earth 24910 and the yell -1000402 | `em:47-57`, `st:19522` | none (R1: HP events, CAST 24910, TALK) | HP pushes: wire `spell 24910 by 14889` and "Taste your world's corruption!" in x1..x1+2.5 (and y1, z1); `.list auras` on One at x1+2 "id: 24910 " | M | D2, D3 | dn-emeriss |
| EM6 | a player who dies with 24906 casts 24904: a Putrid Mushroom 180517 at his body | `SA:1844-1849`, `st:19516` | the same core, once R1 casts 24906 | Death: wire `go+ 180517` within 10 yd of One in d..d+2.5 (or `spell 24904` by player, 7.2) | M | D13 | dn-emeriss |
| EM7 | the mushroom deletes itself after 121 s | `ed:202-213` | open (D5) | Death: the mushroom's guid still there at d+115; gone (`go-`, 7.2) in d+119..d+131.5 (i2: the `go-` at d+126.1) | M | D5 | dn-emeriss |
| EM8 | the mushroom's trap 24871 on players in 10 yd | `got` | the same row | none: gameobject data | E | D17 | none |

### 1.9 Taerar, "TA"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| TA1 | the aggro yell -1000399 | `ta:52-57`, `stx` | none (R1) | Pull: "Peace is but a fleeting dream! Let the NIGHTMARE reign!" in a-1..a+2 (benilla, unverified) | M | D3 | dn-taerar |
| TA2 | Arcane Blast 24857 on a random player at 11-13 s, then 10-16 s | `ta:41-50`, `ta:109-141` | none (R1) | Fight: wire `spell 24857 by 14890` first in a+10..a+14.5, each later 9..17.5 s after the one before | M | D2 | dn-taerar |
| TA3 | Bellowing Roar 22686 at 27-30 s, then 25-28 s | `ta:41-50`, `ta:109-141` | none (R1) | Fight: wire `spell 22686 by 14890` first in a+26..a+31.5 | M | D2 | dn-taerar |
| TA4 | the special: Self Stun 24883, three Shades of Taerar 15302, not selectable, the yell -1000400 | `ta:66-84` | none (R1: HP events, CAST 24883, 24841-24843, MODIFY_FLAGS, TALK) | HP pushes: in x1..x1+2.5 (and y1, z1): wire `spell 24883 by 14890`, `seen 15302` exactly three new guids, "Children of Madness - I release you upon this world!"; `.list auras` on Taerar at x1+2 "id: 24883 "; `.npc info` flags with `UNIT_FLAG_NOT_SELECTABLE` (0x2000000, 7.4) | M | D2, D3 | dn-taerar |
| TA5 | while banished: no breath, sweep, fog, blast, roar, summon or melee | `ta:109-120`, `ed:81-82` | none (R1: the banish as an EventAI phase) | Banish 1: no `spell 24818 / 15847 / 24857 / 22686 / 24813 by 14890` in x1+1..k3 | M | D2 | dn-taerar |
| TA6 | the third shade death ends the banish and removes every guardian | `ta:86-98`, `U:1420-1437` | none (R1: SUMMONED_JUST_DIED 25 with a counter, REMOVE_AURA, REMOVE_GUARDIANS) | Banish 1: the shades `.die` one at a time (k1, k2, k3); 24883 still on Taerar after k2; gone (`.list auras`) at k3+1.5; wire `gone` for every 15224 still seen in k3..k3+2.5 (item 3, the C++ as it is) | M | D2, D8 | dn-taerar |
| TA7 | the banish ends after 120 s with shades alive | `ta:78`, `ta:111-118` | none (R1: a 120000 timer in the phase) | Banish 2: 24883 on Taerar at y1+115; gone at y1+122 (`.list auras` at y1+118 and y1+122) | M | D2 | dn-taerar |
| TA8 | the leash kept alive while banished | `ta:113` | R1: EXTEND_LEASH 157 on a timer | none: reading (no chase out) | E | n/a | none |
| TA9 | the evade ends the banish | `ta:59-64` | none (R1: EVADE, REMOVE_AURA 24883, flag off) | Banish 3 and Evade: `.list auras` on Taerar at e+4 without "id: 24883 "; wire `gone` for every 15302 in e..e+2.5 | M | D2 | dn-taerar |
| TA10 | the shade's Acid Breath 24839 on its victim at 10-12 s, then 10-15 s | `ta:147-180` | none (R1: 15302 timers) | Banish 1: wire `spell 24839 by 15302` at least once in x1+9..x1+13.5 | M | D2 | dn-taerar |
| TA11 | the shade's Poison Cloud 24840 at 8-15 s, then 15-20 s | `ta:147-180`, `st:19458` | none (R1) | Banish 1: wire `spell 24840 by 15302` at least once in x1+7..x1+16.5 | M | D2 | dn-taerar |
| TA12 | the shades go for the players (aggressive pets) | `ta:147-155` | none (R1: 15302 SPAWNED, ATTACK) | Banish 1: `target 15302 -> player` or `attack start by 15302 on player` for each new shade in x1..x1+3 | M | D2 | dn-taerar |

### 1.10 The event and the data, "G", "S"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| G1 | event 66 starts when 30002 has passed (the base 2023: at the first update) | `HE:296-307`, `GEM:620-640`, `gev`, `gec` | the same core | none: open check 6.2 / 6.3 | E | D14 | none |
| G2 | all four dead: 300 event updates, then a respawn 4-7 days on, the shuffle, the stop | `HE:262-292`, `HE:400-410` | the same core | none: core on both modes, a week's state (6.3 reads it) | E | D14 | none |
| G3 | a dead dragon's respawn time held at the maximum while the event runs | `HE:341-377` | the same core | none: core | E | D14 | none |
| S1 | the four spawns, `spawn_flags` 33, the Duskwood path | `cre`, `cm` | the same rows | none: data (6.2) | E | D17 | none |
| S2 | the dragon templates (832750 hp, faction 50, displays, immunities) | `ctb`, `w0510` | the same rows | the Setup's `.npc info` premise | E | D17 | none |
| S3 | the add templates 15224, 15260, 15261, 15302 | `w0510` | the same rows | none: data (6.1) | E | D17 | none |
| S4 | the loot 2000146-2000149 | `w0511` | the same rows | none: data | E | D17 | none |
| S5 | the eight texts | `stx` | the same rows | the yells' quotes | E | D17 | none |
| S6 | the gameobject 180517 | `got` | the same rows | none: data | E | D17 | none |
| S7 | 24804's target row | `sst` | the same row | none: data | E | D17 | none |
| S8 | Ysondre's `dmg_multiplier` 1.0 | `w1019` | the same row | none: data | E | D17 | none |
| S9 | the copies 63109-63112 (EventAI, no rows, no spawn) | `w0510:2109-2112` | the same rows | none: R2 | E | D17 | none |

### 1.11 Parity differences (D)

| D | What differs | C++ | Rows | Kind | Seen by |
|---|---|---|---|---|---|
| D1 | every dragon's fight: 25041, 25044, the fogs, the breath, the sweep, the special's marks, the evade's clean-up | `ed` | a plain melee elite | **rows wrong** (R1) | C1-C7, C9, C11, C12, C15, C17, C18 |
| D2 | each dragon's own fight and adds: Lightning Wave and the druids; the whirl, Draw Spirit and the shades; Emeriss Aura, Volatile Infection, Corruption; Arcane Blast, the roar, the banish and the shades | `ys`, `le`, `em`, `ta` | none | **rows wrong** (R1) | YS2-YS8, LE2, LE4-LE6, LE8-LE10, EM2, EM3, EM5, TA2-TA7, TA9-TA12 |
| D3 | the eight yells | `stx` by `DoScriptText` | none | **rows wrong** (R1) | YS1, YS3, LE1, LE5, EM1, EM5, TA1, TA4 |
| D4 | the permutation | each spawn the entry its variable holds, also after a respawn | each spawn its own id | **rows wrong** (R1: SPAWNED, UPDATE_ENTRY under condition 70, `SMh:196`, `Cond`) | P1-P3 |
| D5 | the mushroom's 121 s delete | `ed:202-213` | no gameobject script in rows: the gameobject lives as long as 24904's summon gives it | **open**: if 24904's duration is not about 121 s (open check 6.5, 7.6), a core request ("a despawn time in `gameobject_template` data, or a generic script started at a summoned gameobject") | EM7 |
| D6 | the special fired at an evade outside the home area | no `return` after the evade (item 1) | R1: an evade ends the update | **module wrong** (item 1) | C14 (U) |
| D7 | the druids' despawn | 30 ms out of combat (item 2) | R1: the fixed value | **module wrong** (item 2) | YS9 |
| D8 | the third shade death | removes every guardian, the fogs too (item 3) | R1: REMOVE_GUARDIANS 56 takes a creature id (`SMh:285`): 15302 only after the fix | **module wrong** (item 3); the card judges the C++ as it is until the fix | TA6 |
| D9 | the fog's target switch among its owner's attackers | `ed:157-184` | R1 has no target type "a random attacker of my owner" known to this sheet | **open**: the builder checks `EAI` / `SMh` target types; else a core request | C7, C8 (U) |
| D10 | the Spirit Shade wears its player's look | `le:61-63` | R1: none | **open**: a core request ("copy the step's target player's display and bytes 0") | LE7 (U) |
| D11 | Ysondre's druid count | 0.75 per live non-GM player on the threat list, at least 3, at most 15 | R1: a fixed 3 | **open**: equal alone; a core request ("a summon count from the threat list's players") or accepted for groups | YS3, YS4 (U) |
| D12 | the specials' order | one per update (`ed:78-79`) | each HP event on its own | **accepted**: the edges are equal (integer percent, max 74/49/24 against the C++ strict float), only a hit across two marks differs, by one update | C15, C16 |
| D13 | the core effects the module's spells start | 25042, 25040, 25043, Sleep, the whirl's volleys, 24929, 24904 | the same core once R1 casts the same spells | **rows equal** (after R1) | C2, C9, C10, C21, C22, LE3, EM4, EM6 |
| D14 | the event, the rotation, the respawn | `HE` | the same core | **rows equal** (core on both modes; the module-off run cannot catch them) | G1-G3, C23 |
| D15 | the rows on a C++ world | the scripts' AIs | R1's rows inert (1.12) | **rows equal** by design | W2 |
| D16 | the module unloaded at run time | the live AI until a reload | the rows from the next load | **rows equal** by design | W3 (U) |
| D17 | the spawns, templates, loot, texts, gameobject, target row | not the module's | the same rows | **rows equal** | S1-S9, LE13, EM8 |
| D18 | the shade's Dark Offering count | `le:111-131` `SummonedMovementInform(FOLLOW)` casts 24804 at every inform, and the core informs a finished follow at every update (`TargetedMovementGenerator.cpp:672-674`), so the shade offers once per update until its 300 ms despawn: i2 healed 90000 (six offerings), not 15000 | the same: the per-update inform reaches the MOVEMENT_INFORM events 5503591-5503594 too (w1: 3084 offerings while D19 kept the shade) | **module wrong**: offer once (a flag on the shade, or no cast after the first); the rows follow the fixed C++ (the four MOVEMENT_INFORM events not repeatable); the card judges 15000 and stays red until the fix. Round 3 confirms it on both modes: i2-20261123-030840 healed 90000 again (six 24804 lines in 252 ms, 03:14:04.365-.617), w1-20261123-030249 75000 (five in 233 ms) with 20261119130000 in, so the rows equal the C++ | LE9 |
| D19 | the shade's despawn after its offering | `le:105-109` `ForcedDespawn(300)`: a queued event per call, the first one fires | event 5503595 (SPELL_HIT_TARGET 24804, repeatable) runs script 5503595 (DESPAWN_CREATURE 18, 300 ms), `TemporarySummon::UnSummon(300)`, which sets the timer anew at every call; with D18's per-update offering the timer never runs out (w1: 3084 offerings, the shade gone only at the evade, Lethon healed to full) | **rows fixed** by 20261119130000 (5503595 not repeatable, event_flags 0): on w1-20261123-030249 each shade was gone 2.3 s after its first offering (03:06:29.500 to 31.834), LE10 green on both modes | LE9, LE10 |

### 1.12 Under the loaded module (what the rows do on a C++ world)

| Rows (R1) | Acts on a C++ world? | Why |
|---|---|---|
| `creature_template.ai_name` 'EventAI' on 14887-14890, 15224, 15260, 15261, 15302 | no | the registered script wins in the AI selector |
| R1's `creature_ai_events` / `creature_ai_scripts` (the permutation's UPDATE_ENTRY among them) | no | read only by the EventAI, which no unit gets |
| R1's `generic_scripts`, `conditions`, `broadcast_text` | no | started only by R1's EventAI steps |

Verdict: nothing doubles, and the permutation is not applied twice (the C++ factory runs, the SPAWNED row does not). Unloading
the module hands every unit to R1 at its next load. The gameobject 180517 keeps its script name; on a rows world the core finds
no `go_putrid_shroom` and the gameobject has no AI (D5).

## 2. Existing cards (read)

Searched trt `Claude outputs/karty/test/*.toml` (the flat cards) and every `test-cases/**` card and generator on fork/tc/cards-new-way
for Ysondre, Lethon, Emeriss, Taerar, Nightmare, Dream Fog, Demented Druid, Spirit Shade, Shade of Taerar, Putrid Mushroom, the
script names, the ids 14887-14890, 15224, 15260, 15261, 15302, 63109-63112, 180517, the guids 52350, 52357, 52359, 52364, the
spells of `st`, and every `.go xyz` within 250 yd of the four spots (1581 files).

| Hit | What it is | Verdict |
|---|---|---|
| none | no card reads this module | the 5 cards of section 5 are new |
| Felwood `fw-arei`, `fw_cards.py`, its SHEET | 14888 is spell 14888 (Arei's transform) | keep: not this module |
| Naxxramas a30p6zg / a30p6zgc / a30p6zw / a30p6zwc (and their flat copies) | "hp- 14887..." health strings | keep: a number only |
| Blackrock-Spire `bs_cards.py` | 15260 in a Dragonspawn comment | keep: a number only |
| Western-Plaguelands wp-focuser-arbington, `wp_cards.py`, its REVIEW; the Hillsbrad SHEET | `Player.cpp:14786-14890` line refs | keep: a line number only |
| Duskwood `dw-corrupter` | its `.go xyz` (-10335.9, -489.05) is 105 yd from 52364 and about 120 yd from the nearest point of the path | keep; **"not with" dn-ysondre** on a C++ world and dn-emeriss on a rows world (whichever dragon walks Twilight Grove); the dragon's 20 yd pull never reaches the spot |

Nothing to rewrite or retire.

## 3. Gap classes (every E and U line)

- **E** (28): W1 (a log, 6.7), W4 (reading), W5 (the conf, 6.7), P4 (reading), C10 (core), C16 (reading), C19 (melee), C20
  (reading), C23 (core), YS10 (reading), LE11, LE12 (reading), LE13 (data), EM4 (spell data), EM8 (gameobject data), TA8
  (reading), G1-G3 (the core's event), S1-S9 (data).
- **U** (6):
  - W3: `module unload` is a console command.
  - C8: the fog's switch needs a second player on the dragon (DECISIONS 2).
  - C13: Summon Player needs the victim out of reach for 6 s; alone One is chased (DECISIONS 3).
  - C14: the home-area evade needs a chase over an unknown area border (DECISIONS 4).
  - YS4: the druid count needs 4 or more players.
  - LE7: an NPC's display has no Lua read.
- **M without a card**: none.

## 4. Party

- **One alone** (`party = ["One"]`, `group = false`, no `companion`): the level 60 Human Paladin, Alliance (4.1). Alone, One is
  the whole threat list: the victim, every random pick, the fogs' target, the druids' and the shades' target. A Paladin has mana
  (YS8's Silence picks a mana player).
- **Survival:** `.god on` in the Setup (every hit stops at 1 hp) and `.modify hp 500000` (health and max, memory ".modify hp
  sets max") before the pull and after each push group: up to nine druids (dn-ysondre) or six shades (dn-taerar) join. The stuns
  (Sleep, Draw Spirit, Aura of Nature) and the fear (the roar) hold One; no read needs One to act during them.
- **dn-emeriss only:** One dies once: `.god off` before the `.die` on himself, `.revive` after, `.god on` again.
- GM only for the setup and the reads: `.gm on/off`, `.god on/off`, `.modify hp`, `.go creature`, `.go xyz`, `.npc info`,
  `.npc aiinfo`, `.list auras`, `.gps`, `.damage` (the HP pushes on the dragon, one unit at a time), `.die` (One in dn-emeriss;
  the Taerar shades one at a time; the dragon at 52350 in dn-spots), `.revive`, `.respawn`, `.unaura`. The walk in, the pull,
  the fight and the re-pull are a player's, GM off. The evade is `.gm on` (the dragon loses its only target).

### 4.1 Character and faction

| Unit | Role | Faction | For One (Alliance) | For a Horde lead |
|---|---|---|---|---|
| the four dragons 14887-14890 | the bosses | 50 | hostile (premise `UnitCanAttack`, 6.1) | hostile |
| Dream Fog 15224 | the fog | 50 | attacks (sent by its owner) | attacks |
| Demented Druid Spirit 15260 | Ysondre's adds | 50 | attacks | attacks |
| Spirit Shade 15261 | Lethon's healer | 16 | never fights | never fights |
| Shade of Taerar 15302 | Taerar's adds | 50 | attacks | attacks |

Lead faction: **One** (Alliance) on every card. The dragons attack either faction and stand in The Hinterlands, Feralas and
Ashenvale (contested) and Duskwood (Alliance): neutral world-boss content, so One by default; no faction branch exists in the
module, so no Horde card.

## 5. Card plan (5 cards)

| Card | Folder | Lead | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|---|
| dn-spots | `Spots` | One | i1 / i2 / w2 | i3 / w1 | Setup; Spots; Respawn; Restore | P1, P2, P3 | about 2.5 min |
| dn-ysondre | `Ysondre` | Pali | i1 / i2 / w2 | i3 / w1 | Setup; Mode C++; Mode rows; Pull and Fight; Fog 2; HP pushes; Evade; Restore | W2, C1-C7, C9, C11, C12, C15, C17, YS1-YS3, YS5-YS9 | about 4.5 min |
| dn-lethon | `Lethon` | One | i1 / i2 / w2 | i3 / w1 | Setup; Mode C++; Mode rows; Pull and Fight; HP pushes; Evade; Restore | W2, C1-C4, C6, C7, C9, C11, C12, C15, C17, LE1-LE6, LE8-LE10 | about 3 min |
| dn-emeriss | `Emeriss` | One | i1 / i2 / w2 | i3 / w1 | Setup; Mode C++; Mode rows; Pull and Fight; HP pushes; Death; Re-pull; Mushroom; Restore | W2, C1-C4, C6, C7, C9, C11, C12, C15, C17, C18, C21, C22, EM1-EM3, EM5-EM7 | about 5 min |
| dn-taerar | `Taerar` | One | i1 / i2 / w2 | i3 / w1 | Setup; Mode C++; Mode rows; Pull and Fight; Banish 1; Banish 2; Banish 3 and Evade; Restore | W2, C1-C4, C6, C7, C9, C11, C12, C15, C17, TA1-TA7, TA9-TA12 | about 5 min |

One card per dragon for both modes: no `-cpp` twin. The world proof is W2 (`.npc aiinfo`), judged by the steps Mode C++ and Mode
rows (dn-spots needs none: it judges the spots, P1-P3, which differ by mode today and are equal once R1 lands). Every other
clause expects the C++ value. **R1 is not built** (section 8.2): until it lands every clause but W2's Mode rows, P2 and the
Setup premises is red on the rows worlds; that red is D1-D4, not a card defect. KNOWN FAILS (`expect_fail`): Mode rows on the
C++ worlds i1 / i2 / w2 / local, Mode C++ on the rows worlds i3 / w1; nothing else (no rows bridge:, the rows must meet
the C++). No check reads a module defect of 8.2, except TA6's fog clause (item 3, the C++ as it stands; changed with the fix).

Expected:
- C++: green but Mode rows (expected red).
- Rows (before R1): Mode rows green, Mode C++ expected red, every other step red (D1-D4). After R1: green but Mode C++.
- A world in the wrong mode: both mode steps red, one of them undeclared (exit 1).

**Split across worlds:** yes. Each card is one file run on a C++ world and on a rows world; the runs share nothing. **Within one
world:** each dragon is unique, and on a C++ world which spot holds it is decided by the variables. dn-spots hops to all four and
kills one, so it is "not with" any other dn- card; the four dragon cards each claim one dragon and may run together (their spots
differ on every world, P2). dw-corrupter is "not with" the card of whichever dragon walks Twilight Grove (dn-ysondre on a C++
world with the base map, dn-emeriss on a rows world before R1). No global state: **no "alone on its world"** (the event is never
started, stopped or advanced: no card kills all four). **No cut into sub-cards** (memory "Split cards for the lab"): the longest
cards (dn-emeriss, dn-taerar, about 5 min) hang every step on one pull and one push series; a cut doubles the locate, the walk and
the pull (DECISIONS 1).

### 5.1 Card spec

Build them with a generator `test-cases/Dragons-of-Nightmare/dn_cards.py` that copies, as they stand, the `.list auras` reads of
`test-cases/Stratholme/st_cards.py`, the chat recorder of `test-cases/Arathi-Highlands/ah_cards.py`, the `gps_probe` of
`test-cases/Blackrock-Spire/bs_cards.py`, the wire reads (`attack start by`, `seen`, `gone`, `go+`, `spell ... by`) of the newer
generators, and the pull, evade, HP-push and swing-off steps of `test-cases/Dark-Reaver/rk_cards.py` (rk-reaver).

Each card's `[card]`:
- `dungeon = "Dragons-of-Nightmare"`, `family = "dn"`, `suites = ["Dragons-of-Nightmare"]`,
  `covers = ["modules/mod-wboss-dragons-of-nightmare/"]`;
- `depends` = `core:modules/mod-wboss-dragons-of-nightmare/`, `core:src/game/HardcodedEvents.cpp` (the rotation the spots hang
  on) and `trt:crates/trt/`; R1's dated update once it exists;
- a header comment naming the C++ run (i1 / i2 / w2), the rows run (i3 / w1), the world proof (W2), the `expect_fail`s (the mode
  steps only), the "not with" list and the line `Lead faction: One (Alliance): the dragons are hostile to both factions, their
  spots contested or Alliance ground`;
- `setup_reason` = "the dragon's spot is decided at run time by the saved variables (the module's factory and the core's
  shuffle); `.go creature id` reads the spawn's id, so the Setup tries up to four spawn guids";
- `trash` = what open check 6.8 finds at each spot: at 52357 the Dreamstalker 34181, the Phantim 33284 and the Emeraldon camps at
  33213 (33212, 33244 beside it), 33211 (33227, 33242), 33214 (33215, 33246) and 33230 (33231, 33245), killed in the Setup (`.die`)
  when the dragon stands there; elsewhere none known, with the steps'
  attack forbids on any other attacker.

Quotes cite the row ids. English text. No task ids in code comments.

Rules the cards keep:
- **Setup = the shortest legal way to the subject**: `.gm on`, `.god on`; the locate loop (1.2): `.go creature <guid>` in the
  card's order, wait 8 s, `TargetByName('<dragon>')` (a frame late, then re-read), `.npc info` "Entry: <entry>", stop at the
  first match; premises by `.npc info` ("(max): 832750. (current): 832750.", alive, not in combat) and `UnitCanAttack('player',
  'target')`; `.npc aiinfo` recorded (W2); the chat recorder armed; a `gps_probe` (s0) for the dragon's live spot; `.go xyz` 35
  yd from s0 on the open side (Lua-built, the side a lab point, 7.7); `ClearTarget()`; `.gm off`; then **2 s before any `seen` /
  `gone` check**. `forbid_err` from Setup.
- **No `.event start` / `.event stop`**: the event is the core's and must stay as the world has it (G1-G3).
- **Kills one unit at a time**: the HP pushes are `.damage` on the dragon alone; `.die` on one unit at a time; no `.aoedamage`.
- **Swing off for the pushes**: One stays in melee with his swing stopped from the HP pushes on, so the pushes are the dragon's
  only damage and every `.npc info` health is exact (rk-reaver's swing-off step).
- **Each push's amount from a fresh `.npc info`** (`health - target`), never from a sum: Lethon's offering heals 15000 (LE9).
- **benilla is the client**: every yell and `.npc info` line as the client shows it is an assumption until a first run records
  it; every text quote says "benilla, unverified" until then (7.1).
- **No eyes clause**: every check is a wire, chat, aura or `.npc info` read.
- **A chat forbid needs a chat line in its window**: every step with a forbid ends with a `gps_probe` before its last mark.
- **No `wait_for` on a line one mode may never produce**: only the pulls' `attack start by <entry> on player`, which both modes
  produce; every other window is a clock window from its mark.
- **Timer windows:** each C++ time `T` is judged in `a+T-1 .. a+T+1.5`; the random gaps one second wider each side.
- Do not run dn-ysondre or dn-emeriss on map 0 between 02:00 and 03:00 (event 152's map-0 console errors redden `forbid_err`);
  dn-spots too (it hops to two map-0 spots).

The common block (every dragon card, after its Pull; `<entry>` its dragon):
- Pull (mark `a`): One walks toward the dragon (`trt walk` to a fresh `gps_probe` of it) until `wait_for` wire `attack start
  by <entry> on player` (15 s); its time is `a`; `TargetByName`, `AttackTarget()`. C1: `.list auras` on the dragon at a+2 "id:
  25041 ". The aggro yell (the dragon's row) in a-1..a+2. A forbid wire `attack start by` any entry but `<entry>`, 15224, 15260,
  15302 on player from a to the card's last mark, ending on a `gps_probe` (trash, 6.8).
- Fight, a..a+40: C3 (25044: first in a-0.5..a+1.5, at least 8 lines, none closer than 2.5 s); C11 (24818 first in a+6..a+11.5,
  later 8..12.5 s apart; `.list auras` on One at a+12 "id: 24818 "); C12 (15847 first in a+9..a+11.5, later 5..9.5 s apart); C2
  (`.list auras` on One at a+12 "id: 25042 "); C4 (two new `seen 15224` in a+19..a+21.5, the casts send no packet, none
  before a+19); C7 (each fog's `target 15224 -> player` or `attack start by 15224 on player` in a+19..a+23); C6
  (`spell 24778 by 15224` from each fog in a+20..a+24); C9 (a `spell 24778 by 15224 hit on player` in a+20..a+40; dn-taerar's by k3, as a `latest` read in Banish 1). After every
  `.list auras` read the dragon is targeted and attacked again; every read sits 1 s or more off a judged window edge.
- HP pushes (C15, from a+40; One's swing off, the dragon selected, `TargetUnit('player')` and `.modify hp 500000` first):
  - sw: the swing off (premise), wait 3 s, `.npc info` for the exact health.
  - x0: `.damage <health - 624563>` to 75.00006 %: no special line in x0..x1. x1 (x0+5): `.damage 1` to 624562: the special
    (the dragon's row) in x1..x1+2.5.
  - y0 (x1+15, or the card's own mark): a fresh `.npc info`, `.damage <health - 416375>` to 50.0 %: no special in y0..y1. y1
    (y0+5): `.damage 1`: the special in y1..y1+2.5.
  - z0 (y1+15): `.damage <health - 208188>`: none. z1 (z0+5): `.damage 1`: the special in z1..z1+2.5.
  - The yell count (p1-0.3..p1+2.7 by the push's clock) is read at p1+2.8 or later, after the group's own reads (7.9).
- Evade (C17, mark `e`): `.gm on` (mark `e`); at e+1 `.go xyz` to the stand; at e+2 `.gm off` (a GM sees a despawned unit;
  `.gm off` refreshes One's view); at e+4 `.gm on` again. C17: `gone` for every 15224 guid still seen, in e..e+2.5;
  `TargetByName`, `.list auras` on the dragon at e+4 without "id: 25041 ". Wait until the dragon is home (its `.gps` within 5
  yd of s0, at most 45 s; the Duskwood dragon back on its path: within 5 yd of the path's segments).
- Restore: `.gm on`; any 15224, 15260, 15261, 15302 left in reach: `TargetByName`, `.die`, one at a time (a Lua loop, at most 16);
  `.unaura` on One: 25042, 25040, 24818, 24928, 16247, 24811, 25043; `.modify hp` back to One's own max (read in the Setup);
  `.god off`. The dragon is alive and at full health after the evade (premise `.npc info`); nothing else to undo (no event, no
  item, no quest).

The cards (played by One, 4.1; each line `Lead faction: One (Alliance)`, because the dragons are hostile to both factions on
contested or Alliance ground):
- **dn-spots** (the spots, P1-P3). No pull, no W2 step (P1-P3 are its subject; the dragon cards carry W2).
  - Setup: `.gm on`, `.god on`; `forbid_err` from Setup.
  - Spots (P1, P2): for each guid in 52350, 52359, 52364, 52357: `.go creature <guid>`, wait 8 s; a Lua loop over the four
    names (`TargetByName`, a frame late, `UnitName('target')`) keeps the one that targets; `.npc info` "Entry: <n>" and "GUID:
    <guid>" (the spawn's guid, 7.3), recorded. P1: each spot's entry is the one the world's map gives (open check 6.3; the base
    map 52350 -> 14888, 52359 -> 14890, 52364 -> 14887, 52357 -> 14889; a rows world before R1: each spot its own id, red, D4).
    P2: four distinct entries in 14887-14890.
  - Respawn (P3, at 52350): `.go creature 52350`, wait 8 s, the dragon targeted; `.die` (mark `k`); wait 3 s; `.respawn` (mark
    `r`); wait 3 s; `.npc info` "Entry: <the entry read in Spots>", alive, "(current): 832750."; `.npc aiinfo` the same struct
    name as in Spots' record (no W2 judgement: recorded).
  - Restore: the dragon alive (premise); `.god off`. Nothing else: the kill gave a corpse that `.respawn` replaced (open check 6.2
    reads `creature_respawn` after a run: none expected).
- **dn-ysondre** (base map spot 52364, then 52350, 52359, 52357).
  - Setup (the locate loop; at 52357 the camps 34181, 33284, 33213, 33211, 33214 and 33230 picked and killed by `.die`, one hop each, then the hop back,
    premise `dn ds=` killed / gone / none, the kills recorded in `dn dr`), Mode C++ (`.npc aiinfo` holds boss_ysondreAI; `expect_fail` i3 / w1), Mode rows (CreatureEventAI and not
    boss_ysondreAI; `expect_fail` i1 / i2 / w2 / local).
  - Pull and Fight: the common block; YS1 the yell in a-1..a+2; YS2 `spell 24819 by 14887` first in a+9..a+14.5, later 7..13.5
    s apart, through a+145.
  - HP pushes from a+40 (x0 a+40, x1 a+45, y0 a+60, y1 a+65, z0 a+80, z1 a+85): YS3 in each of x1, y1, z1: exactly three new
    `seen 15260` and the druids' yell in +0..+2.5, none in x0..x1, y0..y1, z0..z1. YS5: each new druid's `target 15260 -> player`
    or `attack start by 15260 on player` in +0..+3. YS6: `spell 24957 by 15260` in x1..x1+6.5. YS7: `spell 16247 by 15260` in
    x1+3..x1+11.5, `.list auras` on One at x1+12 "id: 16247 ". YS8: `spell 6726 by 15260` in x1+4..x1+13.5. `.modify hp 500000`
    on One at y0-2 and z0-2 (nine druids).
  - Fog 2 (C5): One stays in melee, swing off, until a+145: two new `seen 15224` in a+139.3..a+141.8, none in a+22..a+139.3.
  - Evade (C17, YS9): the common evade; YS9: `gone` for every 15260 guid in e..e+3.
  - Restore: the common restore.
- **dn-lethon** (base map spot 52350, then 52359, 52364, 52357).
  - Setup, Mode C++ (boss_lethonAI), Mode rows: as dn-ysondre.
  - Pull and Fight: the common block; LE1 the yell in a-1..a+2; LE2 `.list auras` on Lethon at a+2 "id: 24834 "; LE3 at least 6
    `spell 248xx by 14888` lines (24820-24823, 24835-24838) in a..a+40.
  - HP pushes (x0 a+40, x1 a+45, y0 a+60, y1 a+65, z0 a+80, z1 a+85): LE5 in each of x1, y1, z1: `spell 24811 by 14888` and the
    shades' yell in +0..+2.5; `.list auras` on One at about x1+1.6 "id: 24811 ". LE8 and LE6: no `seen 15261` in x1..x1+2, exactly one
    new in x1+2..x1+4. LE9: `.npc info` on Lethon at about x1+0.5 (h1) and at x1+9 (h2): h2 = h1 + 15000 (whole: the swing off, no other
    damage); `spell 24804 by 15261` in x1+2..x1+8. LE10: `gone` for that shade within 3.5 s of its 24804 line. The y and z pushes
    read LE5 and LE6 only (y0 and z0 from a fresh `.npc info`).
  - Evade (C17, LE4): the common evade; LE4 `.list auras` on Lethon at e+4 without "id: 24834 ".
  - Restore: the common restore.
- **dn-emeriss** (base map spot 52357, then 52364, 52350, 52359).
  - Setup, Mode C++ (boss_emerissAI), Mode rows: as dn-ysondre.
  - Pull and Fight: the common block; EM1 the yell in a-1..a+2; EM2 `spell 24906 by 14889` first in a-0.5..a+1.5, then 9..11.5 s
    apart, 4 lines in a..a+40, `.list auras` on One at a+2 "id: 24906 "; EM3 `spell 24928 by 14889` first in a+10..a+14.5,
    `.list auras` on One at a+15 "id: 24928 ".
  - HP pushes (x0 a+40 .. z1 a+85): EM5 in each of x1, y1, z1: `spell 24910 by 14889` and "Taste your world's corruption!" in
    +0..+2.5, none in x0..x1, y0..y1, z0..z1; `.list auras` on One at x1+2 "id: 24910 ".
  - Death (EM6, C21, mark `d`): at z1+6, One in melee (24906 and 25042 on him: `.list auras` premise); `TargetUnit('player')`,
    `.god off`, `.die` (mark `d`). EM6: `go+ 180517` within 10 yd of One in d..d+2.5. C21: `.list auras` on One at d+2 "id:
    25040 ". The dragon has no target left: it evades (mark `e` = d): C17 read as in the common evade (`gone` 15224 in d..d+2.5,
    no 25041 at d+4).
  - Re-pull (C18, C22, mark `p`): at d+10 `.revive`, `.god on`, `.modify hp 500000`; `.unaura` 24928, 24910 (not 25040); `.go
    xyz` 35 yd off; wait until the dragon is home (as the evade); the clock armed and the mark `pp`, then `.gm off`; the walk in
    until `wait_for` `attack start by 14889 on player` after `pp` (40 s), mark `p`; `AttackTarget()`. C18: EM1's yell in p-1..p+2, `.list auras` on Emeriss at p+2 "id: 25041 ",
    `spell 25044 by 14889` in p-0.5..p+1.5. C22: `spell 25043` on player, or `.list auras` on One "id: 25043 ", in p..p+7.
  - Mushroom (EM7): `.gm on` at p+10 (the second evade); One waits by the stand; the mushroom's guid (EM6) still reported at
    d+115 (`go+` with no `go-` before it); `go-` for it in d+119..d+131.5 (the wire form a lab point, 7.2; One within 60 yd of the
    corpse spot: `.go xyz` to 20 yd of it at d+100).
  - Restore: the common restore.
- **dn-taerar** (base map spot 52359, then 52357, 52350, 52364).
  - Setup, Mode C++ (boss_taerarAI), Mode rows: as dn-ysondre.
  - Pull and Fight: the common block; TA1 the yell in a-1..a+2; TA2 `spell 24857 by 14890` first in a+10..a+14.5, later 9..17.5 s
    apart; TA3 `spell 22686 by 14890` first in a+26..a+31.5.
  - Banish 1 (x0 a+40, x1 a+45): TA4 in x1..x1+2.5: `spell 24883 by 14890`, exactly three new `seen 15302`, the shades' yell;
    `.list auras` on Taerar at x1+2 "id: 24883 "; `.npc info` flags at x1+2 with 0x2000000 (7.4). TA12 each shade's `target
    15302 -> player` or `attack start by 15302 on player` in x1..x1+3. TA10 `spell 24839 by 15302` in x1+9..x1+13.5. TA11 `spell
    24840 by 15302` in x1+7..x1+16.5. TA6: at x1+20, x1+22, x1+24 (k1, k2, k3) `TargetByName('Shade of Taerar')`, `.die`; at
    k2+1 `.list auras` on Taerar "id: 24883 "; at k3+1.5 without it; `gone` for every 15224 still seen in k3..k3+2.5. TA5: no
    `spell 24818 / 15847 / 24857 / 22686 / 24813 by 14890` in x1+1..k3. C9: `spell 24778 by 15224 hit on player` in the step's
    start..k3. `.modify hp 500000` on One at k3+3.
  - Banish 2 (y0 k3+10, y1 y0+5): TA4 again in y1..y1+2.5 (three new shades); the shades are left alive; TA7: `.list auras` on
    Taerar at y1+115 "id: 24883 ", at y1+122 without it. `.modify hp 500000` on One at y1+30, y1+60 and y1+90.
  - Banish 3 and Evade (z0 y1+125, z1 z0+5): TA4 again in z1..z1+2.5; at z1+5 the common evade (mark `e`); TA9: `.list auras` on
    Taerar at e+4 without "id: 24883 "; `gone` for every 15302 guid (banish 2's and 3's) in e..e+2.5; C17 as in the common evade;
    the Pull's attack forbid from the step's start to e (a camp that joins heals Taerar off the z edge, so it is named here).
  - Restore: the common restore.

## 6. Open checks (the lab, read-only)

Eight points (seven SELECT groups and one log read). Answer per world in the port notes,
then a section 9.x here. Points 1, 2, 3 and 7 decide whether a world can run the cards.

1. The templates as each world has them (1.1, 4.1, S2, S3, S9):
   ```sql
   SELECT `entry`, `name`, `level_min`, `rank`, `health_min`, `health_max`, `faction`, `unit_flags`, `loot_id`, `spell_list_id`, `ai_name`, `script_name` FROM `creature_template` WHERE `entry` IN (14887, 14888, 14889, 14890, 15224, 15260, 15261, 15302, 63109, 63110, 63111, 63112);
   ```
   Expected: as `w0510` / `w0511`: the dragons 832750 hp, faction 50, `ai_name` '', 'boss_dragon_of_nightmare'; the adds their
   script names; 63109-63112 'EventAI', no script.
2. The spawns, the event tie, the respawn state (S1, G1, G3, P3):
   ```sql
   SELECT `guid`, `id`, `map`, `position_x`, `position_y`, `position_z`, `spawntimesecsmin`, `spawntimesecsmax`, `movement_type`, `spawn_flags` FROM `creature` WHERE `id` IN (14887, 14888, 14889, 14890, 63109, 63110, 63111, 63112);
   SELECT * FROM `game_event` WHERE `entry` = 66;
   SELECT * FROM `game_event_creature` WHERE `guid` IN (52350, 52357, 52359, 52364);
   SELECT * FROM `creature_respawn` WHERE `guid` IN (52350, 52357, 52359, 52364);   -- the DB that holds it
   ```
   Expected: the four spawns of `cre`, `spawn_flags` 33, 52364 movement 2; event 66 hard-coded; the four guids in it; no pending
   respawn on a world that runs the cards (all four alive).
3. The saved variables and the event's state, **in the characters database** (`OMc:624`) (P1, G1, G2):
   ```sql
   SELECT `index`, `value` FROM `variables` WHERE `index` BETWEEN 30000 AND 30007;
   SELECT * FROM `game_event_status` WHERE `event` = 66;
   ```
   Expected: 30004 = 14888, 30005 = 14890, 30006 = 14887, 30007 = 14889 (the base map of the table above), 30002 in the past;
   event 66 active. A world whose characters database lacks 30004-30007 gets no permutation (`ed:244`): its map is the identity
   and dn-spots' P1 follows it. The map per world is written into dn-spots before its first run there.
4. The texts (S5, the quotes):
   ```sql
   SELECT `entry`, `content_default`, `type` FROM `script_texts` WHERE `entry` IN (-1000360, -1000361, -1000399, -1000400, -1000401, -1000402, -1000590, -1000591);
   ```
5. The gameobject and the mushroom's summon (S6, EM6, EM7, D5):
   ```sql
   SELECT * FROM `gameobject_template` WHERE `entry` = 180517;
   SELECT `guid`, `id`, `map` FROM `gameobject` WHERE `id` = 180517;
   SELECT `entry`, `durationIndex`, `effect1`, `effectMiscValue1` FROM `spell_template` WHERE `entry` IN (24904, 24813, 24814, 24841, 24842, 24843, 25040, 25042, 24811);
   ```
   Expected: 180517 'go_putrid_shroom'; no spawn; the duration indexes (their seconds from the client's SpellDuration table) say
   how long 24904's mushroom, the fogs and the shades live without the scripts (D5).
6. No rows yet, and the id block free (R1):
   ```sql
   SELECT * FROM `creature_ai_events` WHERE `creature_id` IN (14887, 14888, 14889, 14890, 15224, 15260, 15261, 15302);
   SELECT `id` FROM `creature_ai_events` WHERE `id` BETWEEN 5503501 AND 5503599;
   SELECT `id` FROM `creature_ai_scripts` WHERE `id` BETWEEN 5503501 AND 5503599;
   SELECT `id` FROM `generic_scripts` WHERE `id` BETWEEN 5503501 AND 5503599;
   SELECT `condition_entry` FROM `conditions` WHERE `condition_entry` BETWEEN 5503501 AND 5503599;
   SELECT `entry` FROM `broadcast_text` WHERE `entry` BETWEEN 5503501 AND 5503599;
   ```
   Expected: all empty.
7. The module on each world (W1, W5): `mod-wboss-dragons-of-nightmare.Enable` in the world's conf (C++ worlds 1, rows worlds 0
   or unloaded); the start log's `ldr:21` line (C++) or `ldr:17` line / "Script not found" lines (rows); and any "Only %u
   nightmare dragons exist" line (`HE:252-308`: a dragon missing at the event's update).
8. What else is hostile at each spot (the Pull's forbid, `trash`):
   ```sql
   SELECT `guid`, `id`, `map`, `position_x`, `position_y`, `position_z` FROM `creature` WHERE (`map` = 0 AND ((`position_x` BETWEEN 819 AND 920 AND `position_y` BETWEEN -4025 AND -3925) OR (`position_x` BETWEEN -10560 AND -10380 AND `position_y` BETWEEN -550 AND -340))) OR (`map` = 1 AND ((`position_x` BETWEEN 3150 AND 3352 AND `position_y` BETWEEN -3820 AND -3630) OR (`position_x` BETWEEN -2923 AND -2822 AND `position_y` BETWEEN 1834 AND 1935)));
   ```
   Expected: a list per spot; each hostile entry goes into the card's `trash` and the Setup's camps. Round 5 widened Taerar's box
   to the slope's foot (the fight goes there): the base sql gives the Phantim 33284 and the Emeraldon 33212, 33213, 33244. The camps
   the knockbacks reach beyond it are read by distance, not by the box: every spawn within 45 yd of a point One stood on after the
   stand (`track.log`, all runs at 52357): the Emeraldon 33211, 33227, 33242 (13 yd), 33214, 33215, 33246 (29 yd; west of the box) and
   33230, 33231, 33245 (40 yd); all killed in the Setup.

## 7. Notes for the first runs, lab questions

1. benilla texts: the eight yells (-1000361's dash is mojibake in the base file: what the client shows is recorded), the `.npc
   info` lines and the "dies" line are recorded on the first C++ run; the quotes follow the record.
2. Triggered spells send no spell start: 25041, 24813, 24814, 24834, 24804, 24776, 24904, 24778, 24841-24843 and the whirl's
   volleys are triggered; if the wire tag reads only the start, those checks read the server trace `spell_go`, and the `.list
   auras` reads (C1, LE2) and the `seen` lines (C4, TA4) carry them alone. The gameobject lines `go+` / `go-` for 180517 are
   recorded on the first dn-emeriss run (pitfalls item 10: a `go+` proves only a spawned object).
3. `.npc info` on a dragon: whether it prints the spawn's guid (dn-spots reads it to tie an entry to a spot); if not, the hop's
   guid is the tie.
4. Taerar's banish flag: the `.npc info` flags line and whether a GM can target a not-selectable unit (`TargetByName` for the
   `.list auras` read); if not, TA4, TA6, TA7 read Taerar's aura by `.npc near` / the wire `aura` lines.
5. `.die` on One with `.god off`: whether 24906 and 25042 are removed "by death" (EM6, C21); if the GM kill removes them another
   way, the Death step uses a real kill (One at 1 hp under the dragon's melee, `.god off`, `.modify hp 1`).
   Round 48: god mode holds One at 1 hp, so the dragon's next hit after `.god off` killed him before `.die` and its clock; the pool
   is set to 500000 first. A dead client sends no SAY: the reads on the corpse, `.gm on` and `.revive` are whispered to himself.
6. The fogs' and the mushroom's lifetimes without the scripts (open check 6.5): recorded on the first rows run.
7. The stand 35 yd off each spot, and the Duskwood dragon's path: a lab point per spot. Since the first runs the Setup tries the
   spot's side first and then the other compass sides until One lands within 6 yd of the dragon's height: the west stands of
   Lethon (dz -17) and Taerar (dz -14) were slopes, the melee walk stopped short of the aggro and Arcane Blast threw One downhill.
   Round 48: Lethon's bough had no level landing at 35 yd on any side (13-23 yd below it), so the eight sides are tried again at
   31 and 28 yd; a fall onto a slope slides (Taerar's east landing 3.4 yd off the hop), so the stand is the landing itself, never
   nearer than 27 yd; and One must be out of combat 2 s after GM off (a fallback stand near the Jademir camps was taken up).
   Round 3: Taerar's Arcane Blast knockbacks carry the fight down his slope while One's swing is off for the pushes, and then
   nothing extends the dragon's leash but standing reached for 5 s (`TMG:414-421`): with both more than ThreatRadius (100 yd)
   from the pull point for 12 s the dragon evades (`Creature.cpp:2779-2797`, `ThreatManager.cpp:322-326`; i2-20261123-031828,
   y1+142, z0 read full health). One hops back to the stand (32 yd from the pull point) before the y and z pushes.
   Round 5: the hop does not hold, as Summon Player 24776 takes One back to a dragon whose walk up is long (i2-20261123-044300);
   the hop is gone, and One's swing is on in the live gaps instead (k3 to the y push, y1+122 to the z push): his damage extends
   the leash (`Unit.cpp:833-838`). The Duskwood dragon walks onto a fixed-side stand (w1-20261123-045253: the west stand was path
   point 3), so at that spot the candidates go farthest from the path first (`PATHS`, the 17 points of `creature_movement` 52364).
8. The C++ runs need the base map (open check 6.3) or the world's own map written into dn-spots.
9. Round 6 (the round-53 reds): (a) Taerar's Arcane Blast knocks One back; a breath due before Taerar reaches him finds One outside
   its cone. Its range is self (rangeIndex 1): `CanCastSpell` passes it untested (`CreatureAI.cpp:97-98`), the cast goes
   nowhere (no wire line), and `DoCastSpellIfCan` returns CAST_OK (`CreatureAI.cpp:168-169`), so `ed:111-112` restarts 9-11 s. One lost try on both modes (C++ i2 gaps
   20.8 s and 19.6 s; rows w1-20261123-055901 20.5 s): dn-taerar's C11 gap is 8..23.5 s. (b) Where the slow fogs first reach
   the knocked-about One is the run's own: C9 on dn-taerar spans the fogs' life (a+20..k3: the
   last `spell 24778 by 15224 hit on player` at or before k3, a `latest` read, as a window never leaves its step). (c) A push the server takes late
   (i2-20261123-060859: no packet for 2.6 s, `.damage 1` landed at y1+1.9) left the yell read at y1+1.9 before the yell: the
   read waits for p1+2.8 and follows the group's own reads.
10. Round 8 (the round-57 red, dn-lethon C++ w2-20261123-094000): One's swing was on through the HP pushes, and a stunned or
   sleeping One's Attack press is refused by his own state (the fogs' Sleep 24778 holds him for most of the fight, Draw Spirit
   24811 for 5 s), so the post-push stop loop ran its whole 4 s and held h1 past the shade's offering and the aura read past the
   stun. A friendly selection ends the attack whatever his state: every stop (`back_off`, the stop after each push) presses once,
   then self-picks while the swing is still on and picks the dragon again. Lethon's one-point pushes have no stop before their
   reads (Draw Spirit stuns One at once): h1 at about p1+0.5, the aura read at about p1+1.6, whose self-pick ends a swing.

## 8. Coverage check (Opus)

Independent inventory of the module (6 names, 10 structs, 1016 + 22 lines of C++, the README and the conf) against the world rows
on fork/1181dev f60763ae0 and the core's event, AI, spell and movement code.

### 8.1 Every row to its card

Read by a card: P1, P2, P3 (dn-spots); W2, C1, C2, C3, C4, C6, C7, C9, C11, C12, C15, C17 (each dragon card); C5, YS1, YS2, YS3,
YS5, YS6, YS7, YS8, YS9 (dn-ysondre); LE1, LE2, LE3, LE4, LE5, LE6, LE8, LE9, LE10 (dn-lethon); C18, C21, C22, EM1, EM2, EM3,
EM5, EM6, EM7 (dn-emeriss); TA1, TA2, TA3, TA4, TA5, TA6, TA7, TA9, TA10, TA11, TA12 (dn-taerar). 53 of 53 M.

No card: E: W1, W4, W5, P4, C10, C16, C19, C20, C23, YS10, LE11, LE12, LE13, EM4, EM8, TA8, G1, G2, G3, S1-S9; U: W3, C8, C13,
C14, YS4, LE7.

### 8.2 Module defects and rows defects

The module defects are a fix on a branch off fork/1181dev (`fix/dn-module`); none changes what the cards judge on their path
(one player, no zone exit), except item 3, which TA6 reads as it is.

1. **Medium.** `ed:76`: no `return` after `EnterEvadeIfOutOfHomeArea()`. The evade's `Reset` sets the special counter back to 1
   while the dragon's health is still below 75 %, so on the same update `ed:78-79` fires a special on the evading dragon:
   Ysondre's druids attack the players, Lethon stuns everyone near with Draw Spirit, Emeriss casts Corruption of the Earth,
   Taerar banishes himself with three shades and a 120 s timer. The null victim is safe (`U:11133-11143`; the timers were just
   reset). Fix: `return;` after an evade (make `EnterEvadeIfOutOfHomeArea` report it).
2. **Low.** `ys:78`: the druids' despawn delay is 30 **ms** out of combat (the other summons use seconds): a druid vanishes the
   moment its fight drops. Fix: `30 * IN_MILLISECONDS` (to be confirmed against the original's intent; R1 copies the fixed value).
3. **Low.** `ta:95`: the third shade death calls `RemoveGuardians()`, which removes every guardian, the Dream Fogs too. Fix: remove
   only the 15302 guardians (or none: the three are dead).
4. **Low.** `ta:86-98`: the shade deaths are counted by entry, not by banish: a shade left alive by a timed-out banish counts
   toward the next banish's three, which then ends early. Fix: remember the current banish's three guids.
5. **Trivial.** `ed:50-56`: the evade removes guardians only; Lethon's Spirit Shades (temporary summons, 60 s) live on and offer
   15000 to the reset Lethon.
6. **Trivial.** `ys:19`, `ys:61-84`: 24795 is declared and unused (`DoSpawnCreature` instead), and Ysondre's special always
   returns `true`.
7. **Trivial.** The random-target casts (`em:73`, `ys:91`, `ta:125`, the druid's Curse and Silence) with no eligible player cast
   nothing and keep no timer: they retry every update; a banished Taerar retries Aura of Nature and a due special every update
   (both fail stunned).
8. **Trivial.** `ed:240-261`: the factory changes the entry as a side effect of `GetAI`, returns `nullptr` for an unknown entry,
   and a variable of 0 (a characters database without 30004-30007) silently leaves every spot its own dragon.
9. **Trivial.** `ed:58-61`: a `JustDied` override that only calls the base.
10. **Doc.** `readme`, `ldr:1-3`: a task token and a tool reference (no task names in code or docs of the module). Fix: drop
    them.
11. **Medium (D18).** `le:71-75`: `SummonedMovementInform(FOLLOW)` casts Dark Offering 24804 at every inform, and the core
    informs a finished follow at every update (`TargetedMovementGenerator.cpp:672-674`), so one shade heals 75000-90000, not
    15000, before its 300 ms despawn. Fix: cast once (a flag on the shade, or no cast once it has offered). The rows follow the
    fixed C++: the four MOVEMENT_INFORM events 5503591-5503594 then not repeatable.

Rows defects:
- **R1 (high): no rows.** On a rows world the four dragons and their adds have no EventAI, so the dragons fight as plain elites
  at their own spots. The package (a dated world update on fork/1181dev, like the Dark Reaver's rk-rows; **do not build now**):
  - Ids: **5503501-5503599** (99 ids, free: Sources). `creature_template.ai_name` 'EventAI' on 14887-14890, 15224, 15260,
    15261, 15302; `creature_ai_events` / `creature_ai_scripts` per dragon (AGGRO: the yell, 25041, Lethon's 24834; the C
    timers; the dragon's own timers; three HP events 74/49/24 for the special; EVADE: REMOVE_GUARDIANS, the auras, Taerar's
    unbanish); SPAWNED with UPDATE_ENTRY 27 under `CONDITION_SAVED_VARIABLE` 70 for the permutation (the builder proves that
    the new entry's EventAI starts, 7.x of the package); per add (the fog's aura and target, the druid's three spells and
    attack, the shade's visibility, follow and offering via `MOVEMENT_INFORM` 29 / `SPELL_HIT_TARGET` 36, the Shade of
    Taerar's two spells); Taerar's banish as a phase with `SUMMONED_JUST_DIED` 25 and a 120000 timer, `EXTEND_LEASH` 157;
    `broadcast_text` for the eight texts (or the `script_texts` ids as they are).
  - Every id checked free again by `scripts/package_gate.py` before its hand-off; each step's layout is the builder's, against
    `SMh` and `EAI`.
  - **What rows may not express here** (core request candidates; the builder confirms each against `SMh` / `EAI` first):
    the fog's "a random attacker of my owner" target (D9); the Spirit Shade's copy of its player's look (D10); Ysondre's druid
    count from the threat list's players (D11); a delete timer on a spell-summoned gameobject (D5, if 24904's duration is not
    121 s); Summon Player's "out of reach for 6 s" (C13) and the home-area evade (C14), both U today.
  - Post-check: on a rows world each spot holds the C++ map's dragon and every dragon card turns green but Mode C++.
- **R2 (low, not the module's): the orphan copies 63109-63112** (`w0510:2109-2112`): four more dragons with `ai_name` 'EventAI'
  and no events, the same loot, spawned nowhere. A data clean-up outside this package (DECISIONS 6).

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | P1 on a spot with another entry than the map; P2 on two spots with one entry; P3 on a respawn as another dragon; C1, LE2 on a missing aura; C3, C11, C12, YS2, EM2, EM3, TA2, TA3 on no line or a gap outside its range; C4, C5 on fewer or more than two fogs or one early; C15 on a special at the x0/y0/z0 push or none at x1/y1/z1; YS3, TA4 on a count other than three; LE9 on a health change other than 15000; LE8 on a shade seen before 2 s; TA5 on any listed spell in a banish; TA6 on the stun gone before the third death or still there after; TA7 on the stun gone before 115 s or still there at 122 s; C17, YS9, TA9 on an add or aura left after the evade; EM6, EM7 on no mushroom or one gone early or late; C21, C22 on no mark or no stun |
| 2. GM-set vs played | (the character: 4.1) played: the walk in, the pull, the attack, the fight, the re-pull; GM-set: the hops, god mode, the health pool, the reads, the evade (`.gm on`), the HP pushes (`.damage`), One's death (`.die`), the shade kills, the Restore |
| 3. places a player cannot reach | none: all four spots are open groves |
| 4. which world | W2: `.npc aiinfo` names the dragon's struct on a C++ world and CreatureEventAI on a rows world |
| 5. shortcut kills | `.damage` on the dragon alone; `.die` on one Shade of Taerar at a time (TA6: `SummonedCreatureJustDied` runs as at a real kill, `U:1420-1437`), on One (dn-emeriss), on the dragon at 52350 (dn-spots); no `.aoedamage` |
| 6. anchored windows | the fight on `a` (the dragon's own attack line), the pushes on `x0..z1`, the evade on `e`, the death on `d`, the re-pull on `p`, the shade kills on `k1..k3`; clock windows only, no `wait_for` but the pulls' |
| 7. scaled | none (the real timers; the HP pushes stand for the fight's damage, they scale nothing) |
| 8. what the cards do not see | the E and U rows (section 3); the fog's switch, Summon Player, the home-area evade, the druid count above 3, the shade's look; items 1, 2, 4-9 off the path |
| 9. console errors | `forbid_err` from Setup; none expected on C++; on rows "Script not found" is the start's, before the run |
| 10. staleness | `depends` = the module, `HardcodedEvents.cpp`, `trt:crates/trt/`, R1's update once it exists |
| 11. Setup does only its subject | the locate loop (at most four hops, `setup_reason`), the premises, `.god on`, the health pool, one hop 35 yd off; no clear, no event start |
| 12. the lead's faction | One (Alliance): the dragons are hostile to both factions on contested or Alliance ground (4.1) |

## DECISIONS (for the reviewer; the default first)

1. Cards per dragon.
   - Default: **one card per dragon** plus dn-spots (five cards, each under 5 min).
   - Alternative: cut dn-emeriss (Death, Re-pull, Mushroom into dn-emeriss-death) and dn-taerar (Banish 2 into dn-taerar-timeout).
2. The fog's switch (C8).
   - Default: One alone; C8 is U.
   - Alternative: Two (god mode) on the threat list: each fog's victim changes within 6-10 s and the old victim's threat drops.
3. Summon Player (C13).
   - Default: U.
   - Alternative: One runs out at `.modify speed 4` for 7 s on open ground (the border of the home area a lab point first: the
     run may trip C14).
4. The home-area evade (C14, item 1).
   - Default: U; fix item 1.
   - Alternative: a card that drags a dragon over its grove's area border (the border a lab point per spot).
5. The permutation in rows (D4).
   - Default: R1 copies it (SPAWNED, UPDATE_ENTRY under condition 70); the builder proves the new entry's EventAI starts.
   - Alternative: a core request ("the spawn's entry from a saved variable" as spawn data), the rows then empty for it.
6. R2 (the copies 63109-63112).
   - Default: leave them (not the module's); noted here only.
   - Alternative: a data clean-up outside this package.
7. Module defects 1-10.
   - Default: items 1-4 (medium, low) fixed on `fix/dn-module`, R1 copies the fixed forms; items 5-10 notes (10 in the same fix).
   - Alternative: fix all; each behaviour change copied into R1 in the same package.

## Counts

87 mechanic rows: M 53, E 28, U 6. All 53 M are read by a card.

| Class | Rows |
|---|---|
| M (53) | W2, P1, P2, P3, C1, C2, C3, C4, C5, C6, C7, C9, C11, C12, C15, C17, C18, C21, C22, YS1, YS2, YS3, YS5, YS6, YS7, YS8, YS9, LE1, LE2, LE3, LE4, LE5, LE6, LE8, LE9, LE10, EM1, EM2, EM3, EM5, EM6, EM7, TA1, TA2, TA3, TA4, TA5, TA6, TA7, TA9, TA10, TA11, TA12 |
| E (28) | W1, W4, W5, P4, C10, C16, C19, C20, C23, YS10, LE11, LE12, LE13, EM4, EM8, TA8, G1, G2, G3, S1, S2, S3, S4, S5, S6, S7, S8, S9 |
| U (6) | W3, C8, C13, C14, YS4, LE7 |

D: 17:

| Class | Count | D |
|---|---|---|
| rows wrong | 4 | D1, D2, D3, D4 |
| module wrong | 3 | D6, D7, D8 |
| open | 4 | D5, D9, D10, D11 |
| accepted | 1 | D12 |
| rows equal | 5 | D13, D14, D15, D16, D17 |

Module defects: 10 items: medium 1 (item 1, the special at an out-of-area evade), low 3 (items 2-4), trivial 5 (items 5-9), doc
1 (item 10). Rows defects: 2 (R1 high; R2 low and not the module's). Rows wip: **needed** (R1, one package, ids
5503501-5503599, not built; up to five core request candidates, 8.2).

Old cards: none of the module's; the number and name hits keep; dw-corrupter keeps with a "not with" note (section 2).

Open checks: 8 (6.1-6.8).

New cards: 5, each led by One (Alliance):

| Folder | Cards |
|---|---|
| `Spots` | dn-spots |
| `Ysondre` | dn-ysondre |
| `Lethon` | dn-lethon |
| `Emeriss` | dn-emeriss |
| `Taerar` | dn-taerar |
