# mod-content-phase

TortoiseWoW opens its content in phases (`Progression.ContentPhase` in mangosd.conf, 3 = everything). This module keeps
closed what a later phase opens:

- **Entrances.** An area trigger whose `tw_x_areatrigger_teleport.required_phase` is above the world's phase does not
  teleport; the player reads in which phase it opens (counted from 1). Game masters and ghosts are refused too, as on
  TortoiseWoW. Uses `MCM_HOOK_AREATRIGGER_TELEPORT` (API minor 96).
- **Game events.** An event whose `tw_x_game_event.required_phase` is above the world's phase is disabled at startup,
  before the event system starts. Only in memory: `game_event.disabled` is not written.

Both tables come with the converted world; without them the module closes nothing. At the default phase 3 nothing is
closed.

Config: `mod-content-phase.Enable` (default 1).
