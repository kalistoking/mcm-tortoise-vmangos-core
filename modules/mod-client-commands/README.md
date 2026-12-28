# mod-client-commands

What the interface of the TortoiseWoW 1.18.1 client and its addons ask of the server.

Chat commands, as TortoiseWoW has them:

- `.queststatuses` (player): the ids of the turned-in quests, as addon messages `TWQUEST\t<id> <id> ... `. Quest addons ask at login.
- `.copy <name>` (player, takes an Appearance Change Token 80699): the face of the named character of the same race.
- `.guildname "<name>"` (guild master, takes a Guild Name Change Token 80499): renames the guild.
- `.petname` (hunter, takes a Pet Name Change Token 80555): the current pet can be renamed again.
- `.server info` (player): no core revision and no queue numbers, and the server's date and time (staff get the time, then the
  core's lines).
- `.radio 1|2` (player): plays music 60401 or 60423.
- `.start` (player, not in combat or on a taxi): casts Stuck 7355 on oneself.
- `.unstuck` (player, level 10+, not in combat, in a battleground or on a taxi): alive, casts Undying Soul 20939
  (`mod-miscellaneous` scripts its aura); as a ghost, Resurrection Sickness, a one hour cooldown and a teleport to the nearest
  graveyard (without one: WorldSafeLocs 4 on map 0 for the Alliance, 10 on map 1 for the Horde).
- `.account email <old> <new> <new>` (player): changes the e-mail of the own account.
- `.guild leader [name]` (developer): makes the named or selected member the leader of their guild.
- `.character diffitems <name>` (moderator, also from the console): the items the character got and no longer owns,
  compared with `character_inventory_copy` (the inventories at the last honor maintenance).

Addon requests (`SendAddonMessage(prefix, text, "GUILD")`):

- `TW_BUFF`: the auras of the selected creature, as TortoiseWoW lists them:
  `TW_BUFF:<icon>|<stacks>|<dispel>|<name>|<ms left>|<tooltip>|<spell>#...`. Icons come from `SpellIcon.dbc` of the DataDir,
  tooltips from `spell_template.auraDescription`; both are read at startup.
- `TW_CHAT_MSG_WHISPER<Name>`: hands the text to that player, as TortoiseWoW does. Errors come back as
  `SyntaxError:WrongDestination` and `Error:CantFindPlayer:<Name>`.
- `TW_TIME`: the server's clock as `HH:MM` (the client's `GameTime.lua`).
- `TW_UI`, `REQUEST_PLAYER_CHALLENGES;<guid>`: answered with `RESPONSE_PLAYER_CHALLENGES`, `<guid>:<mask>` (the client's
  `TargetFrame.lua`). The bits follow `Turtle_AvailableChallenges` of the client's `Globals.lua`. A player without a challenge,
  and one the asker neither sees nor is grouped with, gets no answer: the client takes that for none.

At login the client's own addons `Turtle_General` and `Turtle_GroupUI` get the public key in `mod-client-commands.AddonKey`
(`MCM_HOOK_ADDON_KEY`), as TortoiseWoW sends it. The shipped value is that key; an empty value sends none.

`TW_TIME` and `TW_UI` are not in the TortoiseWoW server source; their form comes from the Lua of the 1.18.1 client.
The threat list (`TWT_UDTSv4`) is `mod-threat-meter`. No SQL.
