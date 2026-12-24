# mod-event-war-effort (local only, not for the core)

The War Effort's NPC scripts live here and nowhere else: their file is gone
from the core, with its lines in `src/scripts/CMakeLists.txt` and `ScriptLoader.cpp`; the module
registers the eight script names the world database gives (`npc_AQwar_collector`,
`npc_resonating_Crystal`, `npc_ironforge_infantry`, `npc_orgrimmar_infantry`,
`npc_orgrimmar_rifleman`, `npc_priestess`, `npc_aqwar_ch_attack`, `npc_aqwar_saurfang`).

Taken from the core:

- `src/scripts/events/event_wareffort.cpp` -- the eight NPC scripts: the resource collectors (gossip,
  turn-in counting, supply-pile spawns), the Resonating Crystal, the Ironforge and Orgrimmar
  infantry and riflemen, the priestess, the Cenarion Hold wave trigger and Saurfang.
- `src/scripts/events/event_wareffort.h` -- the collector's tables: the gossip texts
  (`WarEffortGossipText`) and the supply-pile game object tiers (`GOBars`, `GOCooking`, `GOHerbs`,
  `GOSkins`, `GOBandages`); they are now `src/war_effort_collector.h` here.

Nothing of the event stays in the core. The module also holds the stages and the scheduler, the
resource objectives and their world states, the stock lookups, the auto-complete, the gong and the
`.wareffort`, `.wareffortget` and `.wareffortset` commands; its config keys are
`Rate.WarEffortResourceComplete` and `WarEffortResourceCompletePeriod`. The core only offers the
generic hooks (commands, player world states, world events).

## The switch

- **loaded**: its C++ runs, as before;
- **unloaded** (`module unload mod-event-war-effort` on a running server, or
  `mod-event-war-effort.Enable = 0` for the next start): the names find no script.

## Module off

The server without it: each of these creatures has no script and the core picks its AI
(`CreatureAISelector.cpp` `selectAI`: the `ai_name`, else by permit -- AggressorAI / ReactorAI /
GuardAI / NullCreatureAI).

| script name | creatures (spawns) | lost with the module off |
|---|---|---|
| npc_AQwar_collector | 30 entries 15383-15535 (30 spawns), no ai_name | (1) turn-ins stop counting: `QuestComplete_npc_AQwar_collector` is the only player-driven writer of the resource saved variables -- the quests still complete and reward from their rows, but the stock does not grow; (2) the progress / complete gossip texts (`WarEffortGossipText`) and the bow / cheer emotes; (3) the quest-giver flag is no longer removed at the goal, so turn-ins go on past it; (4) the supply piles (50 GO entries, 5 tiers x 5 kinds x 2 factions) are no longer spawned / despawned by tier each minute -- they keep the state last saved; (5) the per-player world-state refresh on gossip |
| npc_resonating_Crystal | 15769 (12 spawns), faction 370, no ai_name | Whisperings of C'Thun by zone (26259 / 26258 / 26195 / 26197 / 26198); the "more than one player within 55 yd" aggro rule; combat movement off -- it gets a permit AI and melees / chases like a plain mob |
| npc_ironforge_infantry | 15861 (18 spawns) | no move to the wave line when event 59 (CH attack) starts, no ready emote at home, no follow of Saurfang when event 61 (final battle) starts, no respawn beside him |
| npc_orgrimmar_infantry | 15853 (18 spawns) | as the Ironforge infantry (counter-clockwise ring, two-hand ready state) |
| npc_orgrimmar_rifleman | 15855 (9 spawns) | as the Orgrimmar infantry (rifle ready state) |
| npc_priestess | 15634 (10 spawns), ai_name EventAI | the line placement (10 slots), the mount when following Saurfang, the follow; and the other way round: her EventAI row 1562911 (Mass Healing on friendlies) runs only with the module off |
| npc_aqwar_ch_attack | 21010 "AQ War Cenarion Hold Wave Trigger" (1 spawn) | no Cenarion Hold waves: 12 waves of 8 (5/6 Colossal Anubisath 15743, 1/6 Qiraji Destroyer 15744), the first 60 s after spawn, then every 15 min |
| npc_aqwar_saurfang | 987000 High Overlord Saurfang (1 spawn) | the CH-attack warning (-1780300), the final-battle speech (-1780301..-1780310), the world text -1780311, the 12-point march to the gate, his spells (Execute, Mortal Strike, Cleave, Charge, Thunder Clap, Saurfang's Rage, Battle Shout) |

With the module off there is no event: no stages, no world states, no `.wareffort` commands.

## Source

- Origin: Tortoise WoW core (modules/ folder).
- Author as named in the file headers: Nostalrius (copyright line "2011-2016").
- Files carrying these headers (2): `src/event_wareffort.cpp`, `src/events/war_effort_state.h`.
- The headers are kept exactly as found in the source. The files are distributed under GPL-2.0 as part of this derived work (see the NOTICE file in the repository root).
