# mod-group-finder

The group finder of Tortoise WoW (`src/game/LFT` of its core) for the client's `Turtle_GroupUI`: player-made group
listings, the dungeon queue, the role check and the offer, over `TW_LFG` addon messages.

- The four `LFT*` files are the Tortoise sources in the namespace `mod_group_finder`; `LFTCompat.h` replaces what this
  core answers another way (bot status and roles, the addon packet, hardcore status from `mod-hardcore`).
- `mod_group_finder.cpp` feeds them: `MCM_HOOK_ADDON_MESSAGE`, `OnUpdate`, `OnLogout`.
- A hardcore character's addon messages with `LFT` in them go to nobody, as on Tortoise.
- Listings are kept in `lft_user_groups` (world database).

Differences from Tortoise: a request is answered on the next world tick, because this core handles guild and party chat
off the world thread. The bots module does not reach the queue: its `LFT/LFTMgr.h` is an empty stand-in
(`cmake/compat/tortoisebots`). Bots in a party still answer the role check by themselves.

`mod-group-finder.Enable = 0`: nothing is registered.
