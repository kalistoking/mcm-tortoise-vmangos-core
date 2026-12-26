# mod-event-mirage-raceway (local only, not for the core)

Mirage Raceway's C++ lives here and nowhere else:
its files are gone from the core, with their lines in `src/scripts/CMakeLists.txt` and
`ScriptLoader.cpp`; the module registers their scripts under the names the world database gives.

Taken from the core:

- `src/scripts/events/event_mirage_raceway.cpp`

## The switch

- **loaded**: its C++ runs, as before;
- **unloaded** (`module unload mod-event-mirage-raceway` on a running server, or `mod-event-mirage-raceway.Enable = 0` for the next
  start): the names find no script, and the core gives the creatures their `ai_name`.

Split out of the core by script.

`npc_car_controller` (50529, 50531) and `npc_landing_site` (50537) have no rows form (a guid told to the AI; a check
of the player's mount display), so they are registered and bound whether the C++ switch is on or off.
