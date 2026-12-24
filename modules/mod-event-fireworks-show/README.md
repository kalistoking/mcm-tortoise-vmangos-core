# mod-event-fireworks-show (local only, not for the core)

Fireworks Show's C++ lives here and nowhere else:
its files are gone from the core, with their lines in `src/scripts/CMakeLists.txt` and
`ScriptLoader.cpp`; the module registers their scripts under the names the world database gives.

Taken from the core:

- `src/scripts/events/event_fireworks_show.cpp`

## The schedulers

The show (game event 6: minutes 0 to 9 of the hours from 6 PM to 6 AM during the New Year, the Lunar New Year, July 4th
and September 30th) and the Toasting Goblets after it (game event 39: minutes 10 to 20, New Year and Lunar New Year)
register with the core's game event pass as Tortoise WoW has them. With the module off the two events follow their
`game_event_schedule` rows.

## The switch

- **loaded**: its C++ runs, as before;
- **unloaded** (`module unload mod-event-fireworks-show` on a running server, or `mod-event-fireworks-show.Enable = 0` for the next
  start): the names find no script, and the core gives the creatures their `ai_name`.

Split out of the core by script.
