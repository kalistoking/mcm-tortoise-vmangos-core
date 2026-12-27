# mod-miscellaneous (local only, not for the core)

Miscellaneous's C++ lives here and nowhere else:
its files are gone from the core, with their lines in `src/scripts/CMakeLists.txt` and
`ScriptLoader.cpp`; the module registers their scripts under the names the world database gives.

Taken from the core:

- `src/scripts/miscellaneous/areatrigger_scripts.cpp`
- `src/scripts/miscellaneous/custom_exploration_triggers.cpp`
- `src/scripts/miscellaneous/feature_custom_spell_test.cpp`
- `src/scripts/miscellaneous/feature_gardening.cpp`
- `src/scripts/miscellaneous/gameobject_scripts.cpp`
- `src/scripts/miscellaneous/item_orb_of_draconic_energy.cpp`
- `src/scripts/miscellaneous/jewelcrafting.cpp`
- `src/scripts/miscellaneous/ptr.cpp`
- `src/scripts/miscellaneous/ptr.hpp`
- `src/scripts/miscellaneous/random_scripts_0.cpp`
- `src/scripts/miscellaneous/random_scripts_1.cpp`
- `src/scripts/miscellaneous/random_scripts_2.cpp`
- `src/scripts/miscellaneous/random_scripts_3.cpp`
- `src/scripts/world/boss_omen.cpp`
- `src/scripts/world/boss_omen.h`

## Chronoboon Displacer

`chronoboon_world_buffs.cpp` (moved out of the core's `Player`): the Chronoboon Displacer (83000) saves the 15 world
buffs of the character in `character_aura_suspended` and takes them off; the Supercharged one (83001) applies them again.
While a set is suspended, a PlayerScript (ON_UPDATE, every 3 minutes) strips the same buffs. The table belongs to the
module (created at registration, `data/sql/characters`); the core migration 20261217130000 that first made it stays in the
migration list so databases that applied it keep starting without an extra-migration warning.

## Honor rank title masker

The gossip script `title_masker` hides the honor rank title for 5 gold. The choice is the variable `IgnoreTitles` (1000) of
mod-player-state (`character_variables`; mod-player-state copies the old `characters`.`ignore_titles` = 1 rows in once);
`honor_rank_display.cpp` answers the core's `MCM_HOOK_PLAYER_HONOR_RANK_DISPLAY` and keeps the rank byte and the honor bar
as they are for such a character. Without mod-player-state loaded the choice is not saved.

## Jolly Holly Dances Prolly

Quest 50328 asks the player to get drunk and then dance with Holly Tallhair. `mod_miscellaneous_player_rules.cpp` credits
the drink (70010) on `MCM_HOOK_SPELL_HIT_UNIT` for any spell with an inebriate effect a player casts; `npc_chihkoa`
credits the dance (70011). Alcohol a creature puts on the player (Booze Spit) is not credited: the hook is for player casts.

## Pets on ships and zeppelins

A player who boards a ship or a zeppelin loses the pet (as if dismissed, its reagents come back) and the companion pet:
`mod_miscellaneous_player_rules.cpp` on `MCM_HOOK_PLAYER_GRACE_EVENT`, stage 1. Elevators and the tram are not included.

## Mounting while transformed

`mod_miscellaneous_player_rules.cpp` answers `MCM_HOOK_UNIT_MOUNT_FORM` with Tortoise's two display lists: one set of
transform displays may mount as they are, the other is demorphed first and then mounts. Other displays follow the core.

## Pet bar commands and raid invites

`mod_miscellaneous_player_rules.cpp` reads `CMSG_PET_ACTION` before the core: in a dungeon or raid the attack command does
nothing when the target is out of combat and neither the player nor the pet sees it; dismissing a summoned pet gives its
reagents (the soul shard) back. Entering a raid cancels a pending group invite (`PLAYERHOOK_ON_MAP_CHANGED`).

## Rallying Cry of the Dragonslayer

The attack power of the buff (22888) counts for ranged attacks too: aura script `spell_rallying_cry_of_the_dragonslayer` in
`mod_miscellaneous_auras.cpp`, bound by `data/sql/world/2026_12_27_00_miscellaneous_rallying_cry.sql`.

## The switch

- **loaded**: its C++ runs, as before;
- **unloaded** (`module unload mod-miscellaneous` on a running server, or `mod-miscellaneous.Enable = 0` for the next
  start): the names find no script, and the core gives the creatures their `ai_name`.

Split out of the core by script.
