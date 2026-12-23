# Naxxramas Opening (the necropolis invasion, event module `mod-event-naxxramas`): the audit sheet

Opus 5.5 (the coverage check of the event module). Same structure as `test-cases/Scourge-Invasion/SHEET.md`,
`test-cases/War-Effort/SHEET.md` and `test-cases/Dark-Reaver/SHEET.md`. The rule: an event is done like a dungeon, by its module
and not by flat cards; measure the C++ first, then make the rows identical (rows that differ from the C++ are a rows defect
unless the C++ is proven wrong). This is an EVENT module, not the raid: the Naxxramas raid's boss scripts (map 533,
`modules/mod-naxxramas`) are a separate, later epic (section 1.12). Row ids (S1, X4, R3 ...) are cited in the quotes of the
cards to be generated; D-numbers are the parity differences of section 1.11.

It covers the whole module `modules/mod-event-naxxramas` (one file, 1259 lines): **fourteen registered names** (`en:1162-1240`),
all registered when the module is on:
- the necropolis chain: `npc_necropolis_relay` (`NecropolisRelayAI`, 16386), `npc_necropolis_proxy` (`NecropolisProxyAI`, 16398)
  and `go_necropolis` (181223, 181215, 181373, 181374);
- the camp: `npc_necrotic_shard` (16136, kept through its swap to Damaged Necrotic Shard 16172), `npc_cultist_engineer` (16230,
  AI and gossip), `npc_shadow_of_doom` (16143);
- the camp's soldiers: `npc_ghoul_berserker` (16141), `npc_spectral_soldier` (16298), `npc_skeletal_shocktrooper` (16299);
- the low-level Scourge around the capitals: `npc_skeletal_trooper` (16438), `npc_spectral_spirit` (16437),
  `npc_spectral_apparition` (16423);
- the Argent Dawn: `naxx_event_rewards_giver` (AI and gossip, 16384 / 16395 / 16433-16436) and `npc_argent_emissary` (gossip
  only, 16285 Argent Emissary and 16359 Argent Messenger).

**The module never starts or ends anything by itself.** The invasion's driver is the core's hardcoded `ScourgeInvasionEvent`
(`HE:570-1110`, registered at `HE:1552`), bound to `game_event` **17** "Scourge Invasion", which is `hardcoded = 1` and
**`disabled = 1` on every world** (`ge`). While 17 is disabled the core summons no relay, no necropolis and no shard, and
`.event start 17` is refused ("disabled", `Cmd:13039-13043`); only `.event enable 17`, which writes `game_event.disabled` in the
world DB (`GEM:132-170`), would wake it. The Argent Dawn in Stormwind, Ironforge and Orgrimmar and the 265 low-level Scourge
around the six capitals stand while `game_event` **80** runs (`gec`); 80 has start and end 0000-00-00, so its window never opens
by itself, and a `.event stop 80` does not stick (core note 2, the same as the Scourge Invasion sheet's core note 1). **With the
module off nothing replaces it:** every creature of the list has `ai_name = ''` (`ct`), so they fall to the core's default AI;
there are no rows (EventAI, gossip menus, scripts) for any of them today. **The driver stays in the core when the module is
off** (core note 1): `ScourgeInvasionEvent`, the invasion worldstates of `SMSG_INIT_WORLD_STATES` (`PL:9866-9890`) and the
shared header `src/scripts/events/event_naxxramas.h` (`enh`, included by `HE:4`, `PL:86` and the module).

No struct holds a creature or player pointer across ticks (the shard's adds, the relay's shards and the engineer's shard are
`ObjectGuid`s): no dangling-pointer risk.

**The sources.** Read as files on `tc/nc-sheet` (2c5456eaa; the module's last commit 795198132, `fork/1181dev` differs in
comment and README wording only); no database was opened.
- `en` = `modules/mod-event-naxxramas/src/event_naxxramas.cpp`: `IsPermanent` `en:29-43` (unused), the proxy `en:48-90`, the
  relay `en:96-178`, `go_necropolis` `en:184-201`, the shard `en:206-414`, the engineer `en:419-512`, the Shadow of Doom
  `en:518-590`, the ghoul `en:596-660`, the soldier `en:666-722`, the shocktrooper `en:728-783`, the trooper `en:789-845`, the
  spirit `en:851-886`, the apparition `en:892-938`, the rewards giver `en:943-1032`, the emissary `en:1038-1159`, `AddSC`
  `en:1162-1257` (registrations and the saved-variable inits `en:1242-1256`).
- `enh` = `src/scripts/events/event_naxxramas.h` (core, 255 lines): spells `enh:27-89`, creatures `enh:91-126`, constants
  `enh:128-161` (`MODELID_PYLON_DAMAGED = 16136`, `ENGINEER_MOD_HEALTH_PER_SEC = 15`, the elite timers 12 / 18 / 15 min), the
  worldstates and saved variables `enh:163-198`, the texts `enh:211-255`.
- `ldr` = `src/mod_event_naxxramas_loader.cpp` (option `mod-event-naxxramas.Enable`, default true; logs
  "[mod-event-naxxramas] Naxxramas's scripts registered from the module" or "... disabled by mod-event-naxxramas.Enable -- no
  script registered", `ldr:15-21`); `cnf` = `conf/mod-event-naxxramas.conf.dist` (`Enable = 1`); `rdm` = the README (the code
  came from the core's `src/scripts/events/event_naxxramas.cpp`).
- `HE` = `src/game/HardcodedEvents.cpp` (`ScourgeInvasionEvent`: the six zones and their necropolis and shard points
  `HE:570-720`, `Update` `HE:722-780`, `Disable` `HE:795-841`, `HandleActiveZone` `HE:852`, `SummonNecropolis` `HE:1005-1026`:
  the relay at z - 11.5, `MANUAL_DESPAWN`; the necropolis GO 181223 and the shards summoned by the relay, shards
  `CORPSE_TIMED_DESPAWN` 60 s); `PL` = `src/game/Objects/Player.cpp`; `GEM` = `src/game/GameEventMgr.cpp` (`StartEvent`
  73-106, `StopEvent` 108-130, `EnableEvent` 132-170, `Update` 622-683); `Cmd` = `src/game/Commands/Commands.cpp` (`.npc
  summon` 10567-10581, `.npc delete` 10831-10898, `.event start` 13005-13048, `.gobject tmpadd` 13529-13554, `.variable`
  13574-13600); `Cr` = `src/game/Objects/Creature.cpp` (`UpdateEntry` 512 on: no `AIM_Initialize`, the AI is kept); `OM` =
  `src/game/ObjectMgr.cpp:518-519, 624` (saved variables live in the **characters** DB table `variables`).
- `ct` = `creature_template` as the refresh `sql/database_updates/world/20260510092659_world.sql` leaves it (no later update
  touches these entries); `cr` = `sql/base/tw_world_creature.sql`; `gec` = `tw_world_game_event_creature.sql`; `ge` =
  `tw_world_game_event.sql`; `gog` = `tw_world_gameobject.sql` + `tw_world_game_event_gameobject.sql`; `st` =
  `tw_world_spell_template.sql`; `sst` = `tw_world_spell_script_target.sql`; `nt` / `bt` = `tw_world_npc_text.sql` /
  `tw_world_broadcast_text.sql`; `it` = `tw_world_item_template.sql`; `gm` = `tw_world_gossip_menu.sql` /
  `tw_world_gossip_menu_option.sql`.

## 1. Inventory

### 1.1 Units, objects, items, texts

| Entry | Name | Role | Script (`ct`) | Spawned by |
|---|---|---|---|---|
| 16386 | Necropolis Relay | invisible relay under a necropolis (faction 35, unit_flags 33554560: not selectable) | `npc_necropolis_relay` | the core only (`HE:1007`) |
| 16398 | Necropolis Proxy | relay helper | `npc_necropolis_proxy` | **nothing** (no DB spawn, no summon anywhere) |
| 181223 (and 181215, 181373, 181374) | Necropolis | the flying necropolis | `go_necropolis` | six event-17 spawns over the capitals (`gog`: guids 3996407, 3996468, 3996470-3996473) and the core's camps |
| 16136 | Necrotic Shard | the camp crystal; faction 1630, 3357 hp, display 16135, `flags_extra` 0x200002 (large AOI, no aggro), regeneration 0 | `npc_necrotic_shard` | the core's camps (`HE:1022`); `.npc summon` in the lab |
| 16172 | Damaged Necrotic Shard | the shard after a lethal hit; display 16136, regeneration 3 | none (keeps the shard's AI through `UpdateEntry`, `Cr:512` on) | `UpdateEntry` only |
| 16230 | Cultist Engineer | faction 190, npc_flags 1 (gossip), unit_flags 2 (not attackable), 3357 hp | `npc_cultist_engineer` | the damaged shard |
| 16143 | Shadow of Doom | mini boss, faction 1630, 53724 hp, loot 16143 | `npc_shadow_of_doom` | an engineer given 8 runes |
| 16141, 16298, 16299 | Ghoul Berserker, Spectral Soldier, Skeletal Shocktrooper | the camp's 30 soldiers, level 59-60, 4397 hp | own scripts | the shard |
| 16379, 16380, 14697 | Spirit of the Damned, Bone Witch, Lumbering Horror | rare elites, level 61, `spell_list_id` 163790 / 163800 / 146970 | none (creature spells) | the shard's timer |
| 16423, 16437, 16438 | Spectral Apparition (6-7), Spectral Spirit (9-10), Skeletal Trooper (9-10) | low-level Scourge around the capitals | own scripts | event 80: 168 / 31 / 66 spawns (`cr`, `gec`) |
| 16395 / 16433 / 16434 | Argent Dawn Paladin / Crusader / Champion | Alliance rewards giver, tier 1 / 2 / 3 (faction 814) | `naxx_event_rewards_giver` | 16395: event 80 (Stormwind guid 12417, Ironforge 12414), event 17 (Light's Hope 1242980, Darnassus 1243000) |
| 16384 / 16435 / 16436 | Argent Dawn Initiate / Cleric / Priest | Horde rewards giver, tier 1 / 2 / 3 | `naxx_event_rewards_giver` | 16384: event 80 (Orgrimmar guid 12593), event 17 (Undercity 1242982, Thunder Bluff 1242989) |
| 16285 / 16359 | Argent Emissary / Argent Messenger | the news-teller | `npc_argent_emissary` (gossip only) | event 80 (Stormwind 12416, Ironforge 12410, Orgrimmar 12591), event 17 (four more) |
| 16421, 16422, 16214 | Necropolis health, Skeletal Soldier, the controller enum | enum only | none | nothing in the module |
| GO 181227 | Circle of summoning | where the engineers appear | none | 40 event-17 spawns (`gog`); `.gobject tmpadd` in the lab |
| item 22484 | Necrotic Rune | 8 open the engineer's option | | `it` |
| items 23194 / 23195 / 23196 | Lesser Mark / Mark / Greater Mark of the Dawn | the giver's gift (spells 28319 / 28320 / 28321, `st`: create item) | | `it` |

Texts (`nt` -> `bt`, all present): engineer page 8436 (12111 "This cultist is in a deep trance..."), option 12112 "Use 8
necrotic runes and disrupt his ritual."; giver option 12302 "Give me one of your magic items.", pages 8525 (12299 "The battle is
won."), 8526 (12300 "The battle goes well."), 8527 (12301 "The first steps of our fight against the Scourge go well."); emissary
page 8434 (12109 "The time has come for Horde and Alliance ..."), options 12176 "What's happening?", 12207 "What can I do?",
12434 "Where are we battling the Scourge?", 12398 "How many battles have we won?", 12478 "I have another question.", the six
zone options 12198 / 12201 / 12203 / 12205 / 12476 / 12477, answers 8471 (12180 "The tides of war have come again."), 8486
(12209 "The Scourge are establishing small staging points ..."), 8573 (12435 "The Scourge brought only small forces ..."),
8481 (12200 "For the time being, that area is free of Scourge influence."), 8551 / 8554 / 8555 ("We have won $2219W battles
against the Scourge." with three endings), the six zone answers 8480 / 8482 / 8483 / 8484 / 8593 / 8594; Shadow of Doom says
12420 "Our dark master has noticed your trifling, and sends me to bring a message... of doom!" and 12422 "Your battle here is
but the smallest mote of a world wide invasion, whelp! ...". **No `gossip_menu` row exists for 8434, 8436 or 8525** and every
giver, emissary and engineer has `gossip_menu_id = 0` (`gm`, `ct`): the menus are the module's alone.

Spells (`st`, `sst`): 28395 periodic, triggers 28373 every 15 s; 28373 "send visual" (targets 18 / 40; script targets 16136,
16172, 16386, 16398 and GOs 181154, 181215, 181223, 181373, 181374); 28351 Communique Camp-to-Relay (target 25, script target
16386); 28032 Zap Crystal (15 damage, target 38, script targets 16136 / 16172); 28078 Buttress Channel; 28681 Soul Revival
(target 22, aura 79, +10 % damage); 28350 Veil of Darkness; 28449 Camp Receives Communique (dummy); 28126 Spirit Particles
(purple); 7102 Contagion of Rot; 8599 Enrage; 11971 Sunder Armor; 27579 Demoralizing Shout (enum only); 17014 Bone Shards; 15496
Cleave; 589 Shadow Word: Pain; 28265 Scourge Strike; 12542 Fear; 16568 Mind Flay.

### 1.2 The way in

- **Event 17 is not a way in** for the cards: it is disabled, and enabling it writes the world DB and starts the core's
  invasion of two zones at once (a global state of every map). Its camp chain (N rows) is read in the lab by the lab (6.8).
- **The camp is built by hand** without a DB write: `.gobject tmpadd 181227 <seconds>` puts a temporary circle at the GM
  (`Cmd:13529-13554`, a `SummonGameObject` with a despawn time), and `.npc summon 16136` puts a temporary shard at the GM
  (`Cmd:10567-10581`, `TEMPSUMMON_DEAD_DESPAWN`, 25 s). The shard's own constructor brings its 30 soldiers. A summoned shard is
  removed with `.npc delete` on it (`Cmd:10889-10891`: a temporary summon is unsummoned, no DB write; **never** on a DB creature,
  which `.npc delete` removes from the world DB).
- **The Argent Dawn and the low-level Scourge** come with `.event start 80` (`gec`). The spot is a capital: Stormwind (the
  Paladin 12417 at -8839.21 646.997 96.05, the Emissary 12416 at -8831.22 640.15 94.44) for the Alliance, Orgrimmar (the
  Initiate 12593 at 1581.95 -4413.12 7.67, the Messenger 12591 at 1589.03 -4422.22 8.61) for the Horde; the low-level Scourge
  outside Orgrimmar's gate (Skeletal Trooper 1242691 at 1297.80 -4428.09 26.77, Spectral Spirit 1242703 at 1295.34 -4424.08
  26.67, Spectral Apparition 12489 at 1371.48 -4423.58 29.92).
- **The camp's spot**: a core shard point of the Blasted Lands west necropolis, -11023.10 -2783.82 4.45 (`HE:661-670`); the
  adds' card uses a second spot 100 yd from the first so the two cards do not share soldiers.

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the loader registers the fourteen names and logs its line; `Enable = 0` registers nothing | `ldr:15-21`, `cnf` | none | none (the lab’s log read, 6.1) | E | equal | none |
| W2 | which world: the subject's AI class | `en:1162-1240` | `ai_name ''` on every entry (`ct`) | Setup of each card: `.npc aiinfo` on the subject; the C++ world names the script, the rows world the default AI (EventAI after R1) | M | D1 | all six |
| W3 | the option's default is on | `cnf` | | none | E | equal | none |
| W4 | module off: every creature falls to the default AI (no rows exist) | `ct` | | read by every card's rows run | E | D1 | none |
| W5 | the module re-inits saved variables 10-23 the core already inits (`InitSavedVariable` only inserts a missing value) | `en:1242-1256`, `HE:578-594` | | none | E | equal | none |
| W6 | the driver (`ScourgeInvasionEvent`, the worldstates, the header) stays in the core: module off does not switch it | `HE:570-1110`, `PL:9866-9890`, `enh` | | none | E | D14 | none |

### 1.4 The necropolis chain, "N" (relay, proxy, necropolis)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| N1 | the relay: active, visibility 3000, on reset casts 28395 (28373 every 15 s) | `en:96-117` | none | none | U: only the core's camp makes a relay (event 17); a GM-summoned relay is not selectable and cannot be removed by a card | D12 | none |
| N2 | the relay keeps its necropolis GO and its shards from its own summons | `en:118-126` | none | none | U: as N1 | D12 | none |
| N3 | 28373's hit on a creature: the relay and the proxy pass the necropolis guid (`InformGuid`); the shard has no `InformGuid`, so nothing is kept | `en:65-81`, `en:127-135` | none | none | U: as N1 | D12 | none |
| N4 | a listed shard's 28351 on the relay: erase it; the last one: despawn animation, 20 s, necropolis deleted, relay removed; otherwise a custom animation | `en:136-175` | none | none | U: as N1 | D12 | none |
| N5 | the proxy: 28373 from another caster makes it recast 28373 | `en:70-75` | none | none | U: nothing spawns 16398 (dead script) | D12 | none |
| N6 | `go_necropolis`: active, visibility 3000, no update | `en:184-201` | none | none | E: the six DB necropolises are event 17's | D12 | none |

### 1.5 The shard, "S" (`npc_necrotic_shard`, 16136 / 16172)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| S1 | at its creation: active, visibility 3000, full health, no combat movement; 30 soldiers of a random pair (shocktrooper + ghoul, soldier + ghoul, shocktrooper + soldier) 10-30 yd out, `MANUAL_DESPAWN`, corpse 120 s, respawn delay 30 s, wander 20 yd | `en:208-232`, `en:264-283` | none | Camp: within 3 s of the summon, wire `seen` of 30 soldiers within 35 yd of the shard, all of two of the three entries | M | D1 | nx-camp |
| S2 | the soldiers go when the shard dies or leaves the world | `en:246-257`, `en:321` | none | Doom / Kill: no soldier `seen` 3 s after the shard's death; Restore of nx-camp: none 3 s after `.npc delete` | M | D1 | nx-camp, nx-doom, nx-adds |
| S3 | a killed soldier comes back 30 s after its corpse goes | `en:276-277` (respawn delay on a `MANUAL_DESPAWN` summon) | none | none | U: whether a temporary summon respawns at all is open (6.5); the corpse alone takes 120 s | D1 | none |
| S4 | a rare elite every 12-18 min (then every 27-33 min): 16379, 16380 or 14697, 10-30 yd out, 15 min | `en:363-390`, `enh:149-151` | none | none | U: the first one comes after 12-18 min; a scaled lab build only (6.9) | D13 | none |
| S5 | a soldier's Zap Crystal 28032 hits the shard (15 damage); the shard answers 28449 | `en:324-328`, T4 | none | Adds: after each kill, wire `spell 28032 by <add>` and `spell 28449 by Necrotic Shard` in k..k+2 | M | D1 | nx-adds |
| S6 | 28373 (from a relay) makes the shard cast 28449 | `en:324-328` | none | none | U: as N1 | D12 | none |
| S7 | a lethal hit: the damage becomes 0; Veil of Darkness 28350; four engineers 7 yd around the nearest 181227 within 50 yd, 5 yd up, facing in, `TIMED_OR_DEAD_DESPAWN` 223.8 s; the shard becomes 16172 (AI kept) | `en:330-355`, `Cr:512` on | none | Damage: after `.damage 3356` then `.damage 100`: `.npc info` entry 16172, the name "Damaged Necrotic Shard", `.list auras` "id: 28350 ", four Cultist Engineers `seen` within 10 yd of the circle in d..d+2, the shard alive | M | D1, D2 | nx-camp, nx-doom |
| S8 | a lethal hit with no circle in 50 yd: no engineer; the shard becomes 16172 and dies at its next update (S11) | `en:338-354`, `en:400-407` | none | Kill (nx-adds): the shard's death within 2 s of the second lethal hit | M | D1 | nx-adds |
| S9 | heals from anyone but an engineer are zeroed | `en:357-361` | none | none | E: no healer exists in a camp, and players cannot heal a hostile shard | D3 | none |
| S10 | the damaged shard at full health: back to 16136, 28350 removed | `en:392-397` | none | Heal back: within 70 s of S7 `.npc info` entry 16136, no "id: 28350 " | M | D1 | nx-camp |
| S11 | the damaged shard with no living engineer and no living Shadow of Doom within 100 yd: Soul Revival 28681 and death; at death 28681 again, 28351 to the relay, soldiers despawned | `en:399-407`, `en:312-322` | none | Doom / Kill: wire `spell 28681 by Damaged Necrotic Shard` and the shard's death in k..k+2 after the last defender goes; `.list auras` on the player "id: 28681 " | M | D1, D11 | nx-doom, nx-adds |
| S12 | at death, a custom animation on its necropolis | `en:314-315` | none | none | U: the guid is never set (N3, item 5); needs event 17 | D12 | none |
| S13 | at a respawn the entry goes back to 16136 | `en:307-310` | none | none | E: a summoned shard never respawns | equal | none |

### 1.6 The engineer and the Shadow of Doom, "X"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| X1 | the engineer's page 8436; the option 12112 only with 8 Necrotic Runes 22484 | `en:505-512` | none (`gossip_menu_id 0`) | Runes: a click without runes shows "This cultist is in a deep trance..." and no option; after `.additem 22484 8` the option "Use 8 necrotic runes and disrupt his ritual." | M | D6 | nx-doom |
| X2 | every 1 s each engineer adds 15 health to the damaged shard; it removes itself when the shard is full, no longer damaged-looking, or gone | `en:468-484`, `enh:141` | none | Heal back: the shard's health (UnitHealth) rises by 50-70 a second with four engineers (+10 s, +20 s reads); no engineer `seen` 3 s after S10 | M | D4 | nx-camp |
| X3 | the engineer channels Buttress Channel 28078 on the shard | `en:434-450` (called from `SET_PYLON`) | none | none (a unit field, no wire line) | E | D1 | none |
| X4 | the option with the runes: 8 runes taken, the menu closed, a Shadow of Doom at the engineer attacking the player, the player its loot recipient, the engineer dead | `en:445-466`, `en:493-503` | none | Runes: in r..r+2 Shadow of Doom `seen` within 5 yd of the engineer, the engineer's death, the bag scan 0 of 22484, the Shadow's first swing on the player | M | D6 | nx-doom |
| X5 | without runes the select does nothing and leaves the page open | `en:493-503` | none | none | E | equal | none |
| X6 | the engineers go after 223.8 s (3357 / 15 s) | `en:347-349` | none | none | E: by reading; S11 follows | D1 | none |
| X7 | the Shadow: Mind Flay 16568 at 6 s, Fear 12542 at 10 s, each again 10 s after a cast; Scourge Strike 28265 at 120 s and every 120 s; melee | `en:529-584` | none | Fight: wire `spell 16568 by Shadow of Doom` in a+5..a+7.5 and a+15..a+18; `spell 12542` in a+9..a+11.5 and a+19..a+22; `spell 28265` in a+118..a+123 | M | D1 | nx-doom |
| X8 | the Shadow's say, one of 12420 / 12422: written in `JustSummoned(Creature*)`, a hook that fires only when the Shadow summons something, so it never speaks | `en:540-548` | none | Runes: `CHAT_MSG_MONSTER_SAY` from Shadow of Doom "Our dark master has noticed your trifling" or "Your battle here is but the smallest mote" in r..r+3 (the fixed module, item 2) | M | D9 | nx-doom |
| X9 | the Shadow's loot to the player | `ct` loot 16143 | the same rows | none | E | equal | none |

### 1.7 The camp's soldiers, "T"

The timers count only in combat (each `UpdateAI` returns without a victim); `a` is the add's aggro on the player.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| T1 | Ghoul Berserker 16141: Spirit Particles 28126; Contagion of Rot 7102 at 10 s, then 8 s; below 20 % Enrage 8599, again every 60 s | `en:596-655` | none | Ghoul: `.list auras` "id: 28126 "; wire `spell 7102 by Ghoul Berserker` in a+9..a+11.5 and a+17..a+19.5; after a push to 19 %, `spell 8599` in p..p+1.5 | M | D5 | nx-adds |
| T2 | Spectral Soldier 16298: 28126; Sunder Armor 11971 on the player at 10 s, then 8 s; at 15 s and every 30 s the "shout", which casts Sunder Armor on **itself** (the enum's Demoralizing Shout 27579 is never cast) | `en:666-717`, `enh:27-89` | none | Soldier: 28126; `spell 11971 by Spectral Soldier` on the player in a+9..a+11.5 and a+17..a+19.5; `spell 27579 by Spectral Soldier` in a+14..a+16.5 (the fixed module, item 3) | M | D5, D10 | nx-adds |
| T3 | Skeletal Shocktrooper 16299: 28126; Cleave 15496 at 8 s, then 10 s; Bone Shards 17014 on itself at 10 s, then 12 s | `en:728-778` | none | Shocktrooper: 28126; `spell 15496` in a+7..a+9.5 and a+17..a+19.5; `spell 17014` in a+9..a+11.5 and a+21..a+23.5 | M | D5 | nx-adds |
| T4 | each soldier at death: Zap Crystal 28032 if a 16136 stands within 100 yd | `en:624-628`, `en:688-692`, `en:750-754` | none | the kill of each (S5) | M | D1 | nx-adds |
| T5 | a spawn smoke or spirit spawn-in on what they summon (4335, 17321): they summon nothing, and 4335 is "Axe Specialization" | `en:611-614`, `en:683-686`, `en:745-748` | none | none | E: dead hooks (item 6) | equal | none |

### 1.8 The low-level Scourge, "L" (event 80)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| L1 | Spectral Apparition 16423: 28126; Scourge Strike 28265 at 120 s, then 120 s; Zap Crystal at death near a shard | `en:892-933` | none | Apparition: 28126; `spell 28265 by Spectral Apparition` in a+118..a+123; no other cast | M | D5 | nx-low |
| L2 | Spectral Spirit 16437: 28126; melee only; zap at death | `en:851-881` | none | Spirit: 28126; no `spell ... by Spectral Spirit` in a..a+30 | M | D5 | nx-low |
| L3 | Skeletal Trooper 16438: 28126; Shadow Word: Pain 589 at 15 s, then 30 s; Scourge Strike 28265 at 120 s, then 120 s; zap at death | `en:789-840` | none | Trooper: 28126; `spell 589` in a+14..a+16.5 and a+44..a+46.5; `spell 28265` in a+118..a+123 | M | D5 | nx-low |
| L4 | they stand only while event 80 runs (168 + 31 + 66 around the six capitals) | `gec` | `gec` | Setup: the three subjects `seen` after `.event start 80` | M | equal | nx-low |

### 1.9 The rewards giver, "R" (`naxx_event_rewards_giver`)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| R1 | the tier by saved variable 14 (victories): under 50 tier 1 (16395 / 16384), under 100 tier 2 (16433 / 16435), else tier 3 (16434 / 16436); checked every update, `UpdateEntry` on a change | `en:958-970` | none | Giver: `.npc info` entry 16395 (nx-paladin) at s and s+10 | M | D7 | nx-paladin, nx-initiate |
| R2 | tiers 2 and 3 | `en:961-967` | none | none | U: setting variable 14 is a characters-DB write `.variable` cannot undo (a value of 0 means "read", `Cmd:13574-13600`); 230 by SQL (6.4) | D7 | none |
| R3 | `_alliance` is set only for 16395; on every other giver it is **uninitialised** (undefined behaviour): a Horde Initiate can turn into the Alliance Paladin, a tier-2/3 Alliance giver into a Horde one | `en:945-952` | none | Initiate: `.npc info` entry 16384 at s, s+5, s+10 (the fixed module, item 1) | M | D8 | nx-initiate |
| R4 | the page: option 12302; page 8525 when no zone is under attack, else 8526 or 8527 at random; the zone variables 10 / 11 are never 0 (the core inits 440 / 4), so 8525 never shows | `en:1006-1032` | none (`gossip_menu_id 0`) | Giver: the option "Give me one of your magic items." and a page "The battle goes well." or "The first steps of our fight" | M | D6 | nx-paladin, nx-initiate |
| R5 | the option: the giver casts 28319 / 28320 / 28321 on the player by tier (Lesser Mark / Mark / Greater Mark of the Dawn), then closes; no cost, no limit | `en:978-1004` | none | Giver: wire `spell 28319 by Argent Dawn Paladin` (or Initiate) in c..c+2; the bag scan of 23194 up by at least 1 (recorded count) | M | D6 | nx-paladin, nx-initiate |

### 1.10 The emissary, "A" (`npc_argent_emissary`, 16285 / 16359)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| A1 | the hello: worldstates 2219 (variable 14) and 2279-2284 (variables 18-23) to the player; options 12176, 12207, 12434, 12398; page 8434 | `en:1130-1159` | none (`gossip_menu_id 0`) | Emissary: the page "The time has come for Horde and Alliance" with the four options | M | D6 | nx-paladin, nx-initiate |
| A2 | "What's happening?": page 8471 and "I have another question." | `en:1042-1045` | none | Emissary: "The tides of war have come again." | M | D6 | nx-paladin |
| A3 | "What can I do?": page 8486 and "I have another question." | `en:1046-1049` | none | Emissary: "The Scourge are establishing small staging points" | M | D6 | nx-paladin |
| A4 | "Where are we battling the Scourge?": page 8573, the six zone options and "I have another question." | `en:1050-1060` | none | Emissary: "The Scourge brought only small forces" and the six zone options | M | D6 | nx-paladin |
| A5 | a zone option with no necropolis left (its variable 0): page 8481 and the way back to the zone list | `en:1083-1124` | none | Emissary: "Is Tanaris currently under attack?" -> "For the time being, that area is free of Scourge influence." | M | D6 | nx-paladin |
| A6 | "How many battles have we won?": 8551, 8554 or 8555 at random ("We have won $2219W battles", the count from A1's worldstate) | `en:1061-1073` | none | Emissary / Messenger: a page starting "We have won" (the count recorded) | M | D6 | nx-paladin, nx-initiate |
| A7 | "I have another question.": back to page 8434 and the four options | `en:1074-1082` | none | Emissary: the page of A1 again | M | D6 | nx-paladin |
| A8 | the tree never closes the menu | `en:1126` | none | none | E | equal | none |
| A9 | a zone option with necropolises left: the zone's own page (8480 / 8482 / 8483 / 8484 / 8593 / 8594) with the count | `en:1083-1124` | none | none | U: with event 17 off every count is 0 (`HE:795-841`) | D6 | none |

### 1.11 The events and the variables, "G" (core, read for the cards)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| G1 | event 17 is hardcoded and disabled: no camp, `.event start 17` refused | `HE:570-1110`, `GEM:73-106`, `Cmd:13039-13043`, `ge` | | none | E | equal | none |
| G2 | event 80 holds the Argent Dawn of Stormwind, Ironforge and Orgrimmar and the low-level Scourge; its window never opens by itself; a stop does not stick (core note 2) | `gec`, `ge`, `GEM:108-130` | the same rows | Setup: `.event start 80`, the subject `seen`; Restore: `.event stop 80`, `.event info 80` read 150 s later | M | equal | nx-paladin, nx-initiate, nx-low |
| G3 | event 17 holds the other Argent Dawn (Light's Hope, Undercity, Thunder Bluff, Darnassus), the six necropolises, 40 circles, 200 fire auras, 200 consecrated earths, the tents and banners | `gec`, `gog` | the same rows | none | E: event 17 is off | equal | none |
| G4 | the saved variables 10-23 live in the characters DB (`OM:518-519, 624`); the world dump also carries a `variables` table no code reads | `OM`, `sql/base/tw_world_variables.sql` | | none | E (6.3) | equal | none |
| G5 | `InitSavedVariable` of variable 13 twice (`en:1243`, `en:1246`) | `en:1242-1256` | | none | E: harmless (item 9) | equal | none |
| G6 | `.variable <index> 0` cannot set 0 | `Cmd:13574-13600` | | none | E (core note 3) | equal | none |
| G7 | the invasion worldstates in `SMSG_INIT_WORLD_STATES` only while 17 is active | `PL:9866-9890` | | none | E | equal | none |

### 1.12 Parity differences (D)

| D | Rows | C++ | Rows today | Kind | Rows |
|---|---|---|---|---|---|
| D1 | the camp: soldiers, damage swap, heal back, death (S1, S2, S5, S7, S8, S10, S11, T4, X3, X6, X7) | the module | the default AI: no soldiers, the shard dies at the first lethal hit | **rows wrong** (R1) | 1.5-1.7 |
| D2 | the lethal hit | damage 0, health kept where it was | R1's `SCRIPT_COMMAND_INVINCIBILITY` clamps at a threshold (1 hp) | **open** (DECISIONS 4) | S7 |
| D3 | the heal filter | heals from non-engineers zeroed | nothing can say it | **accepted** (no healer in a camp) | S9 |
| D4 | the engineer's +15 health a second on another unit | `ModifyHealth` | no rows command heals another unit by a set amount without a spell | **open** (core request C2) | X2 |
| D5 | the soldiers' and low-level Scourge's aura and timers | the module | the default AI: melee only | **rows wrong** (R1) | T1-T3, L1-L3 |
| D6 | the gossip of the engineer, the giver and the emissary | the module | no menu (`gossip_menu_id 0`): the core's empty greeting | **rows wrong** (R1: `gossip_menu` with `CONDITION_SAVED_VARIABLE` 70 and `SCRIPT_COMMAND_SEND_WORLD_STATE` 111) | X1, X4, R4, R5, A1-A7, A9 |
| D7 | the tier swap | `UpdateEntry` by variable 14 | nothing | **rows wrong** (R1: `SCRIPT_COMMAND_UPDATE_ENTRY` 27 under a saved-variable condition) | R1, R2 |
| D8 | the uninitialised `_alliance` | undefined | R1 decides by entry | **module wrong** (item 1) | R3 |
| D9 | the Shadow's say | never | never (nc-rows copies the dead hook) | **module wrong** (item 2) | X8 |
| D10 | the soldier's "shout" | Sunder Armor on itself | Sunder Armor on itself (nc-rows copies it) | **module wrong** (item 3) | T2 |
| D11 | Soul Revival at the no-defender death | twice; once since the module fix (fix/nx-module 3eaadfdc0: the no-defender rule only kills, JustDied casts) | twice in nc-rows; once since nc-rows-2 (update 20261119190000 drops 5503610 priority 4, keeps the death's 5503611 priority 0) | **module wrong** (item 4), **fixed on both** (one `no targets` line per death on w1 and w2, nx-adds and nx-doom of 2026-11-23 07:28-07:34) | S11 |
| D12 | the relay chain, the necropolis, the proxy | the module | nothing | **accepted**: inert while event 17 is off on every world; R1 copies it only if 6.8 is run | N1-N6, S6, S12 |
| D13 | the rare elites | the module | nothing | **rows wrong** (R1: a timed summon) | S4 |
| D14 | the driver in the core | stays on module off | stays | **open** (core note 1) | W6 |
| D15 | spawns, loot, events 17 / 80 | world rows | the same | **equal on both** | G2, G3, X9, L4 |
| D16 | Soul Revival 28681 on the players near the shard's death | cast, `no targets` (no `spell_script_target` row for its area 22 / 7) | the same cast, `no targets` (nc-rows-2's death script 5503611) | **core** (item 11): `spell_script_target` names creatures only (Spell.cpp:2540-2542, the caster excluded :2566-2568), so neither mode can reach a player; equal on both. Core need NX-SOULREV (a player type for the target-7/8 loops, Spell.cpp:2537-2560 / :2589-2610, and one row for 28681); a module SpellScript would split the modes. The cards' Soul Revival step is expect-failed on every world as the bridge | S11 |
| D17 | the givers' page and option (16384 / 16395 / 16433-16436) | the option 12302 casts 28319 / 28320 / 28321 by tier; page 8525, or 8526 / 8527 at random | nc-rows keeps `gossip_menu_id 0`: the core's empty greeting, no option, no gift (nx-paladin i3-20261123-051258, nx-initiate i3-20261123-051919: "nx optg n=0 []") | **rows wrong**: the option needs no core (a menu per tier with option 12302 and a gossip script CAST_SPELL 28319 / 28320 / 28321 on the player, then close); the page by the attack time needs a condition "saved variable below now" (core) | R4, R5 |
| D18 | the soldiers at the shard's death | `DespawnAdds()` in JustDied, no error | the DEATH event's three START_SCRIPT_FOR_ALL steps (5503611 priorities 2-4, radius 0) queue generic 5503616 for every soldier of the map, alive ones too; a living soldier's own tick removes it first, and the queued DESPAWN_CREATURE logs "call for a nullptr or non-creature source" (4 at nx-doom w1 04:35:10, 6 at nx-adds w1 04:29:11), red on every Must-not console clause | **rows wrong**: give the three steps a condition "the found creature is dead" (CONDITION_IS_ALIVE 46, reversed): only corpses get the script, the living go by their tick as now | S2 |

### 1.13 Other content (not this module: out of scope)

| Content | Where it lives | Owner |
|---|---|---|
| the Naxxramas raid (map 533): bosses, trash, the "Necropolis Acolytes" near Maexxna | `modules/mod-naxxramas` (no shared script name, entry or spell with this module: grep of `npc_necrotic_shard`, `npc_argent_emissary`, `naxx_event_rewards_giver`, `npc_shadow_of_doom`, 16136, 16143, 28373 finds only this module) | the raid epic |
| the city attacks (Flameshocker, Pallid Horror, the necrotic crystals) and their quest enders on event 80 | `modules/mod-event-scourge-invasion` | `test-cases/Scourge-Invasion/SHEET.md` |
| the invasion's instance bosses | event 81 (14682-14695), world rows | the dungeon sheets |
| the camp driver itself (zone choice, timers, worldstates) | the core's `ScourgeInvasionEvent` | core note 1 |

**A note for the Scourge Invasion sheet.** Its section 1.11 calls event 80's low-level skeletons "world rows, not the module's";
265 of them (16423 x168, 16437 x31, 16438 x66) carry this module's scripts (L1-L3). This sheet owns them.

## 2. Existing cards (read)

Grep of `test-cases/` (every folder, Naxxramas included) and the flat cards `Claude outputs/karty/test/*.toml` / `*.py` / `*.json`
for every entry of 1.1, 181223, 28373, 28351 and the names (Necropolis, Necrotic Shard, Cultist Engineer, Shadow of Doom, Argent
Emissary, Argent Messenger, Mark of the Dawn, the soldiers' and low-level names).

| Card | Hit | Verdict |
|---|---|---|
| `a30p6mg`, `a30p6mgc`, `a30p6mw`, `a30p6mwc` (flat and `test-cases/Naxxramas/Maexxna/`), `naxxramas_maexxna_party_cards.py` | "the two Necropolis Acolytes 88785 and 88787" (raid trash near Maexxna) | **keep, raid side**: not this module |
| `a29w1-huhuran`, `a29w1c-huhuran`, `a29f`, `temple_of_ahnqiraj_bosses_split.py`, `ar09` | a number inside a run id or a health value ("...-162853", "1614302") | not a hit |
| `dungeon-entries.json:913`, `Deadmines/SHEET.md`, `Deadmines/dm_cards.py` | 16398 is the Defias Cannon gameobject of Deadmines | not a hit |
| `Hillsbrad-Foothills/SHEET.md:464` | 16386 is a guard's spawn point number there | not a hit |
| `Scourge-Invasion/SHEET.md` | the out-of-scope pointer to this module | not a card |

**No old card covers this module.** Nothing to rewrite or retire.

## 3. Gap classes (every E and U line)

| Row | Class | Why |
|---|---|---|
| W1 | E | a log line, read by the lab (6.1) |
| W3, W4, W5, W6 | E | configuration and core facts, read in the code |
| N1-N5, S6, S12 | U | the relay only comes from the core's camp (event 17, disabled; enabling it writes the world DB and invades two zones); a GM-summoned relay cannot be selected or removed; nothing spawns the proxy. the lab reads the chain on a scratch world (6.8) |
| N6 | E | the six DB necropolises are event 17's |
| S3 | U | the respawn of a temporary summon is open (6.5), and the corpse alone takes 120 s |
| S4 | U | 12-18 min to the first elite: a scaled lab build only (6.9) |
| S9 | E | no healer in a camp; a player cannot heal a hostile shard |
| S13 | E | a summoned shard never respawns |
| X3 | E | a unit channel field, no wire line |
| X5, A8 | E | the page stays open (nothing to see) |
| X6 | E | 223.8 s by reading; S11 is carded |
| X9 | E | loot rows, equal on both |
| T5 | E | dead hooks |
| R2 | U | variable 14 cannot be put back to 0 by a command (G6); 230 by SQL (6.4) |
| A9 | U | every zone count is 0 while event 17 is off |
| G1, G3-G7 | E | core and data facts |

## 4. Party

One character per card, solo, god mode on for every fight (the soldiers are level 59-60 and come thirty at a time).

### 4.1 Character and faction

| Card | Lead | Why (content) |
|---|---|---|
| nx-camp, nx-doom, nx-adds | One (Alliance) | the camp spot is the Blasted Lands, an Alliance-held zone (Nethergarde); the Scourge are hostile to both |
| nx-paladin | One (Alliance) | the Alliance giver and emissary in Stormwind |
| nx-initiate | Orko (Horde) | the Horde giver and messenger in Orgrimmar |
| nx-low | Orko (Horde) | the low-level Scourge outside Orgrimmar's gate |

## 5. Card plan (6 cards)

Single cards: each is one file that runs on a C++ world (module on: i1 / i2 / w2) and on a rows world (module off: i3 / w1).
Until R1 exists the rows runs are red by D1 / D5 / D6 / D7 and carry a per-world `expect_fail` naming R1 on the rows worlds
only; the module defects (items 1-4) carry an `expect_fail` on the C++ worlds naming the item, only on their own step.

| Card | Lead faction | Subject | Steps | Rows | ~min |
|---|---|---|---|---|---|
| nx-camp | One | a hand-built camp: soldiers, damage, heal back | Setup, Camp, Damage, Heal back, Restore | W2, S1, S2, S7, S10, X2 | 4 |
| nx-doom | One | the runes, the Shadow of Doom, the camp's end | Setup, Damage, Runes, Fight, Kill, Restore | W2, S2, S7, S11, X1, X4, X7, X8 | 5 |
| nx-adds | One | the three soldiers, the zap, the death without a circle | Setup, Ghoul, Soldier, Shocktrooper, Kill, Restore | W2, S2, S5, S8, S11, T1, T2, T3, T4 | 4 |
| nx-paladin | One | the Alliance giver and the emissary's whole tree | Setup, Giver, Emissary, Restore | W2, G2, R1, R4, R5, A1-A7 | 3 |
| nx-initiate | Orko | the Horde giver's entry and gift, the messenger | Setup, Initiate, Messenger, Restore | W2, G2, R1, R3, R4, R5, A1, A6 | 3 |
| nx-low | Orko | the three low-level Scourge | Setup, Trooper, Spirit, Apparition, Restore | W2, G2, L1, L2, L3, L4 | 7 |

**Prefix.** `nx-` is free in `test-cases/` (MAP.tsv, INDEX.md, every card folder), in the flat cards and in the generators.
The generator is `test-cases/Naxxramas-Opening/nx_cards.py`; the folder holds the six cards.

**Within one world:** nx-paladin, nx-initiate and nx-low hold `game_event` 80 (the event clock, a global state) and are each
"alone on its world" for it; they also must not run with the Scourge Invasion cards that start 80 (`sx-sw-horror`,
`sx-uc-horror`). nx-camp, nx-doom and nx-adds share no global state; nx-camp and nx-doom use the same spot and are "not with"
each other; nx-adds uses its own spot. Every card is under 10 min; no cut into sub-cards.

### 5.1 Card spec

Each card's `[card]`: `dungeon = "Naxxramas-Opening"`, `family = "nx"`, `suites = ["Naxxramas-Opening"]`, `covers =
["modules/mod-event-naxxramas/", "sql:world.creature_template:<the card's entries>", "sql:world.game_event_creature:80"
(the event-80 cards)]`, `depends` = `core:modules/mod-event-naxxramas/`, `trt:crates/trt/` (and R1's dated update once it
exists); a header comment naming the C++ run, the rows run, the `expect_fail`s and the `Lead faction:` line of 4.1.

**nx-camp** (Lead faction: One, Alliance: Blasted Lands).
- Setup: `.go xyz -11023.10 -2783.82 4.45 0`, GM on, god mode on; `.gobject tmpadd 181227 900`; `.go xyz` 8 yd east; `.npc
  summon 16136`; target the shard; `.npc aiinfo` (W2).
- Camp (S1): within 3 s of the summon, 30 soldiers `seen` within 35 yd, of exactly two of 16141 / 16298 / 16299 (the entries
  recorded).
- Damage (S7): `.damage 3356` (the shard at 1), then `.damage 100`: `.npc info` entry 16172, alive, `.list auras` "id: 28350 ",
  four Cultist Engineers `seen` within 10 yd of the circle in d..d+2.
- Heal back (X2, S10): UnitHealth of the target read at d+10 and d+20 (each read 500-700 above the one before); by d+70 entry
  16136, no "id: 28350 ", no engineer `seen` 3 s later. (6.6 decides whether the damaged shard's own regeneration adds to it.)
- Restore (S2): target the shard (`TargetByName("Necrotic Shard")`), `.npc delete` (a temporary summon only); no soldier `seen`
  3 s later; the circle ends by itself (900 s); god mode off, GM off.

**nx-doom** (Lead faction: One, Alliance: Blasted Lands).
- Setup: as nx-camp, then GM off (god mode stays on: the soldiers attack, the judge reads only the Shadow and the shard).
- Damage (S7): as nx-camp.
- Runes (X1, X4, X8): click an engineer: the page "This cultist is in a deep trance..." with no option; `.additem 22484 8`;
  click again: the option "Use 8 necrotic runes and disrupt his ritual."; select it at r: Shadow of Doom `seen` within 5 yd of
  that engineer, the engineer's death, the bag scan 0 of 22484, the Shadow's first swing on One in r..r+3; the say of X8 in
  r..r+3 (`expect_fail` on i1 / i2 / w2 naming item 2 until the module is fixed).
- Fight (X7): One's swing off; from a = the Shadow's first swing: Mind Flay 16568, Fear 12542 and Scourge Strike 28265 in the
  windows of X7, watched to a+125.
- Kill (S11, S2): push the Shadow down with `.damage` (one by one, no area damage); `.die` on each of the other three engineers
  in turn; at k = the last of them gone: wire `spell 28681 by Damaged Necrotic Shard` once (two before the item 4 fix) and
  the shard's death in k..k+2; no soldier `seen` at k+3.
- Soul Revival (S11): `.list auras` on One "id: 28681 " (read at the end of the Kill); expect-failed on every world (item 11).
- Restore: `.unaura 28681`; the rune scan 0; god mode off.

**nx-adds** (Lead faction: One, Alliance: Blasted Lands, a second spot).
- Setup: `.go xyz -11209.70 -2996.59 3.60 0` (the next core shard point, no circle), GM on, god mode on; the server's clear
  round the stand (r 60: a wild Starving Snickerfang 5984 took the summoned soldiers first in the round-2 run); `.npc summon
  16136`; `.go xyz` 80 yd west of it (out of the camp's reach); GM off.
- Ghoul (T1, T4, S5): `.npc summon 16141`; `.damage 1` on it; from a: 28126 in `.list auras`, Contagion of Rot at a+10 and
  a+18; at a+20 `.damage` to 15 % of its maximum (sized from its `.npc info` health: the ghoul's health is not fixed, 4397 or
  4532): Enrage within 1.5 s; kill it at k: Zap Crystal by it and 28449 by the shard in k..k+2 (6.7
  decides the 60 yd reach; if not, the fight spot moves to 40 yd and the camp's soldiers are taken as they come).
- Soldier (T2, T4, S5): `.npc summon 16298`; the same pull; Sunder Armor on One at a+10 and a+18; Demoralizing Shout 27579 at
  a+15 (`expect_fail` on i1 / i2 / w2 naming item 3); kill: the zap.
- Shocktrooper (T3, T4, S5): `.npc summon 16299`; Cleave at a+8 and a+18, Bone Shards at a+10 and a+22; kill: the zap.
- Kill (S8, S11, S2): `.go` back to the shard with GM on; `.damage 3356`, `.damage 100`: entry 16172 and the death within 2 s
  (no circle, no engineer), 28681 by the shard once, no soldier `seen` at +3.
- Soul Revival (S11): as nx-doom's.
- Restore: `.unaura 28681`, god mode off, GM off.

**nx-paladin** (Lead faction: One, Alliance: Stormwind).
- Setup: `.event start 80`; `.go creature 12417`; the Paladin and the Emissary `seen`; `.npc aiinfo` on the Paladin (W2).
- Giver (R1, R4, R5): `.npc info` entry 16395 at s and s+10; click: the option "Give me one of your magic items." and the
  page 8526 or 8527; select at c: `spell 28319` by the Paladin, the bag scan of 23194 up (count recorded), the menu closed.
- Emissary (A1-A7): click the Emissary 12416: page 8434 with the four options; "What's happening?" -> 8471; "I have another
  question." -> 8434 (A7); "What can I do?" -> 8486; back; "Where are we battling the Scourge?" -> 8573 and six zones; "Is
  Tanaris currently under attack?" -> 8481; back to the zones, back to the main page; "How many battles have we won?" -> a page
  starting "We have won" (the number recorded against `.variable 14`).
- Restore: `.additem 23194 -<the count>`; `.event stop 80`; `.event info 80` read 150 s later (stopped again if running, core
  note 2).

**nx-initiate** (Lead faction: Orko, Horde: Orgrimmar).
- Setup: `.event start 80`; `.go creature 12593`; the Initiate and the Messenger `seen`; `.npc aiinfo` on the Initiate.
- Initiate (R1, R3, R4, R5): `.npc info` entry 16384 at s, s+5 and s+10 (R3, `expect_fail` on i1 / i2 / w2 naming item 1 only
  if the first run shows the swap: undefined behaviour may pass by chance, so the run records it either way); click: option and
  page as nx-paladin; select: `spell 28319` by the Initiate, 23194 up.
- Messenger (A1, A6): click 12591: page 8434 with the four options; "How many battles have we won?" -> "We have won".
- Restore: as nx-paladin.

**nx-low** (Lead faction: Orko, Horde: Orgrimmar's gate).
- Setup: `.event start 80`; `.go xyz 1297.80 -4428.09 26.77`; the Trooper 1242691 and the Spirit 1242703 `seen` (L4).
- Trooper (L3): target it, `.modify hp 500000` on it (kept alive through two minutes), `.damage 1` (the pull; One never swings);
  28126 in `.list auras`; Shadow Word: Pain at a+15 and a+45; Scourge Strike at a+120; `.die` on it.
- Spirit (L2): the same pull on the Spirit; 28126; no spell by it in a..a+30; `.die`.
- Apparition (L1): `.go xyz 1371.48 -4423.58 29.92`; the same pull on 12489; 28126; Scourge Strike at a+120 and no other
  cast; `.die`.
- Restore: `.event stop 80`; `.event info 80` 150 s later (core note 2); the three are DB spawns of event 80 and go with it.

## 6. Open checks (the lab, read-only unless named)

1. The loader's line in each world's log (W1): "registered from the module" on i1 / i2 / w2, "disabled by ..." on i3 / w1.
2. `.event info 17` and `.event info 80` on each world; `game_event.disabled` of 17 is 1 (G1, G2).
3. The characters DB `variables` rows 10-23 on each world (R4, A5, A6, the giver's tier): 14 under 50 is assumed by R1's tier-1
   read; 18-23 at 0 by A5.
4. Tiers 2 and 3 (R2) on a lab world, a characters-DB write by the lab: set 14 to 60, read the givers' entries in Stormwind and
   Orgrimmar (16433 / 16435), then 120 (16434 / 16436), then put the read value back.
5. A summoned soldier killed in a camp: does it come back 30 s after its corpse (S3)?
6. The damaged shard's own regeneration (`ct` regeneration 3 on 16172, 0 on 16136): does it heal without engineers (S10, X2)?
7. Zap Crystal 28032's reach (target 38): does a kill 60 yd from the shard hit it (S5)?
8. The relay chain on a scratch world only: `.event enable 17`, one camp, kill its shards, read 28373 / 28351 on the wire, the
   relay and the necropolis gone 20 s after the last shard (N1-N5, S6, S12); then `.event disable 17` and the scratch world reset.
9. The elites (S4) on a scaled lab overlay of `ELITE_SPAWN_MINIMUM / MAXIMUM`, if wanted.

## 7. Notes for the first runs

- The soldiers are 30 and come at once: god mode on through every camp card; the judge reads the subject's casts by name.
- A lethal `.damage` on 16136 never kills it (S7): the shard ends only by S11 or `.npc delete`.
- `.npc delete` is for the summoned shard only; aimed at a DB creature it deletes the spawn from the world DB.
- The temporary circle lasts 900 s; a rerun on the same spot within that time finds two circles (harmless: the nearest wins).
- R3 is undefined behaviour: record the Initiate's entry on every C++ run, red or green.

## 8. Coverage check (Opus)

### 8.1 Every row to its card

| Card | Rows |
|---|---|
| nx-camp | W2, S1, S2, S7, S10, X2 |
| nx-doom | W2, S2, S7, S11, X1, X4, X7, X8 |
| nx-adds | W2, S2, S5, S8, S11, T1, T2, T3, T4 |
| nx-paladin | W2, G2, R1, R4, R5, A1, A2, A3, A4, A5, A6, A7 |
| nx-initiate | W2, G2, R1, R3, R4, R5, A1, A6 |
| nx-low | W2, G2, L1, L2, L3, L4 |

Every M row has a card step.

### 8.2 Module defects, core notes, rows defects

Module defects:
1. **High: the giver's `_alliance` is uninitialised** (`en:945-952`). Only 16395 sets it; every other giver reads garbage each
   update and may `UpdateEntry` to the other faction's giver. Fix: decide the side from the entry set (16395 / 16433 / 16434 are
   Alliance) in the constructor.
2. **Medium: the Shadow of Doom never speaks** (`en:540-548`): the say sits in `JustSummoned(Creature*)`, which fires only
   when the Shadow summons something. Fix: say it once on its first aggro (or have the engineer make it say on the summon).
3. **Medium: the Spectral Soldier's shout is Sunder Armor on itself** (`en:698-703`): the enum's Demoralizing Shout 27579 is
   never cast. Fix: cast 27579 on the shout timer.
4. **Low: Soul Revival twice** when the shard dies by the no-defender rule (`en:405` and `en:317`). Fix: cast it only in
   `JustDied`. Fixed: fix/nx-module 3eaadfdc0 (the rule at `en:400-404` only kills) and nc-rows-2 (D11).
5. **Low: the shard never learns its necropolis** (`en:240`; no `InformGuid` override; `en:314-315` never fires). Fix: an
   `InformGuid` that keeps the guid, or drop the animation.
6. **Low: dead hooks with a wrong spell**: `JustSummoned` smoke 4335 ("Axe Specialization") and spawn-in 17321 on creatures that
   summon nothing (`en:611-614`, `en:683-686`, `en:745-748`, `en:806-809`, `en:863-866`, `en:907-910`). Fix: delete them.
7. **Low: the soldiers are summoned from the shard's constructor** (`en:232`), before the shard is added to its map; it works
   for the core's and the GM's summons (S1 reads it), but an `OnCreate`-style hook would be safe.
8. **Low: the giver's "no attack" page 8525 never shows** (`en:1011-1018`): the zone variables 10 / 11 are never 0. Fix: test
   the attack's time window, not the zone variable.
9. **Doc: dead code**: `IsPermanent` (`en:29-43`), the relay's `_checkStatusTimer`, the whole proxy script (nothing spawns
   16398), the unused enums (28041, 27579 until item 3, 28250, 31315, 13748, 16243, 29802, 41236, 28344, 28389, 16214, 16421,
   16422, 9153, 28346, 28345, 28281, 28326, 28365, 28366). Fix: remove.
10. **Doc: the saved-variable inits** duplicate variable 13 (`en:1243`, `en:1246`) and the core's own inits (`HE:578-594`).
    Fix: keep one place.
11. **Medium: Soul Revival 28681 reaches no player** (found in the first live runs, nx-doom and nx-adds on i1): its targets are
    22 / 7 (a script area at the source), and no `spell_script_target` row names a target, so every cast at `en:405` and
    `en:317` logs `spell 28681 by <shard> no targets`, the lead 7 yd away included; S11's "Soul Revival on the player" never
    holds. Not a module fix after all: `spell_script_target` names creatures only, so no row can name a player, and a cast
    at each player by the script would leave the rows behind (D16). It is the core need NX-SOULREV; until it lands, the
    clause stands alone in the cards' Soul Revival step, expect-failed on every world of both modes (the only bridge).

Core notes:
1. **Medium: the driver stays in the core** (W6, D14): `ScourgeInvasionEvent` (`HE:570-1110`), the worldstates of `PL:9866-9890`
   and the header `enh` are core code; with the module off the event can still run and summon creatures with no script. A
   dungeon's whole C++ leaves the core: the driver and the header belong in the module (a later core move).
2. **Medium: event 80's stop does not stick** (its 999999999 min length is longer than its 525600 min occurrence), the same as
   the Scourge Invasion sheet's core note 1; the Restore re-reads `.event info 80`.
3. **Low: `.variable <index> 0` cannot set 0** (`Cmd:13574-13600`): a card cannot put a zero variable back. Core request C3:
   an explicit set form.
4. **Data: the world dump carries a `variables` table** (`sql/base/tw_world_variables.sql`: 10 = 139, 11 = 440, 14 = 4) that no
   code reads; the live values are the characters DB's.

Rows defects:
- **R1 (high): no rows at all.** Every entry has `ai_name ''` and `gossip_menu_id 0`; module off leaves default AIs and empty
  pages (D1, D5, D6, D7, D13).

R1 package plan (the line only; **not built now**): ids **5503601-5503699** (free: the taken blocks end at 5503401-5503499 in
`test-cases/Dark-Reaver/SHEET.md`; no sheet or wip package uses 55036xx). Scope: EventAI for 16136 (the 30 soldiers, the
elite timer, `SCRIPT_COMMAND_INVINCIBILITY` and the swap to 16172 with the aura and the four engineers, the death rule by
`CONDITION_NEARBY_CREATURE` 20 on 16230 / 16143, Soul Revival once), 16230 (the channel, the heal, the rune gossip and the
Shadow), 16143 (the say, the three timers), 16141 / 16298 / 16299 / 16423 / 16437 / 16438 (aura, timers, zap), the givers
(tier by `CONDITION_SAVED_VARIABLE` 70 and `SCRIPT_COMMAND_UPDATE_ENTRY` 27; gossip menus with `SCRIPT_COMMAND_CAST_SPELL`) and
the emissary (menus 8434 / 8471 / 8486 / 8573 / zones, `SCRIPT_COMMAND_SEND_WORLD_STATE` 111 on the hello, the zone pages by
`CONDITION_SAVED_VARIABLE`). The relay chain only after 6.8. `scripts/package_gate.py` before any hand-off.

Core requests: C1 = the Scourge Invasion sheet's event stop (shared); C2 = a rows form for "heal another unit by N" (X2, D4) or
an engineer heal spell with a fixed amount; C3 = `.variable` set-to-zero (core note 3); C4 = summon positions around the
nearest gameobject of an entry (S7's four engineers at the circle).

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

- Every C++ hook has a row (1.3-1.11): the fourteen registered names, their AIs, gossips and the saved-variable inits.
- Timers: every timer has a window (X7, T1-T3, L1, L3) or a U reason (S4, X6).
- Texts: the say (X8), every page and option (X1, R4, A1-A9), all present in `nt` / `bt`.
- Spells on the wire: every cast is read by name and id; auras by `.list auras`.
- Global state: event 80 named in the three cards that hold it; event 17 never touched by a card.
- Setup is the shortest legal way: `.go xyz`, `.npc summon`, `.gobject tmpadd`, `.event start 80`; kills one by one.
- Restore stops what it started (`.event stop 80`, the summons, the items, the auras).
- Lead faction: by content (4.1).
- Old cards: none of this module (2).
- Scope: the raid and the city attacks named and owned elsewhere (1.13).

## DECISIONS (the default first)

1. The camp without event 17.
   - Default: the cards build the camp by `.gobject tmpadd 181227` and `.npc summon 16136`; the relay chain is the lab’s scratch
     read (6.8).
   - Alternative: a card that enables event 17 on a scratch world (a world DB write and a two-zone invasion).
2. The giver's tiers 2 and 3.
   - Default: U on the cards, 230 by SQL (6.4).
   - Alternative: core request C3 first, then a card that sets 60 / 120 and puts the value back.
3. The four module defects that change behaviour (items 1-4).
   - Default: fix the module; the cards expect the fixed behaviour with an `expect_fail` on the C++ worlds naming the item;
     R1 says the fixed behaviour.
   - Alternative: keep the module; R1 copies it (the self-Sunder, the silent Shadow, two Soul Revivals; item 1 cannot be
     copied: it is undefined).
4. The lethal hit's form (D2).
   - Default: R1 uses `SCRIPT_COMMAND_INVINCIBILITY` at 1 hp; S7's clauses read the swap, not the health number.
   - Alternative: a core request "ignore a lethal hit" so the health stays where it was.
5. The driver in the core (core note 1).
   - Default: record it; move it with the header in the core-cleanup pass after the zone epics.
   - Alternative: move it now, before the cards.

## Counts

64 mechanic rows: M 33, E 20, U 11. All 33 M are read by a card step. The out-of-scope table 1.13 is not counted.

| Class | Rows |
|---|---|
| M (33) | W2, S1, S2, S5, S7, S8, S10, S11, X1, X2, X4, X7, X8, T1, T2, T3, T4, L1, L2, L3, L4, R1, R3, R4, R5, A1, A2, A3, A4, A5, A6, A7, G2 |
| E (20) | W1, W3, W4, W5, W6, N6, S9, S13, X3, X5, X6, X9, T5, A8, G1, G3, G4, G5, G6, G7 |
| U (11) | N1, N2, N3, N4, N5, S3, S4, S6, S12, R2, A9 |

D: 15:

| Class | Count | D |
|---|---|---|
| rows wrong | 5 | D1, D5, D6, D7, D13 |
| module wrong | 4 | D8, D9, D10, D11 |
| open | 3 | D2, D4, D14 |
| accepted | 2 | D3, D12 |
| equal on both | 1 | D15 |

Module defects: 10 items: high 1 (item 1), medium 2 (items 2, 3), low 5 (items 4, 5, 6, 7, 8), doc 2 (items 9, 10); plus four
core notes (core notes 1 and 2 medium, 3 low, 4 data). No dangling-pointer risk (guids). Rows defects: 1 (R1 high, not built;
ids 5503601-5503699). Core requests: C1 (shared), C2, C3, C4.

Old cards: none of the module's (section 2); the `a30p6m*` "Necropolis Acolytes" stay with the raid.

Open checks: 9 (6.1-6.9).

New cards: 6:

| Folder | Cards | Lead |
|---|---|---|
| `Naxxramas-Opening` | nx-camp, nx-doom, nx-adds, nx-paladin | One |
| `Naxxramas-Opening` | nx-initiate, nx-low | Orko |
