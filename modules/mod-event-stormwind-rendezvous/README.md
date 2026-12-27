# mod-event-stormwind-rendezvous (local only, not for the core)

the Stormwind rendezvous's C++ lives here and nowhere else:
its files are gone from the core, with their lines in `src/scripts/CMakeLists.txt` and
`ScriptLoader.cpp`; the module registers their scripts under the names the world database gives.

Taken from the core:

- `src/scripts/events/quest_stormwind_rendezvous.cpp`
- `src/scripts/events/quest_stormwind_rendezvous.h`

## The switch

- **loaded**: its C++ runs, as before;
- **unloaded** (`module unload mod-event-stormwind-rendezvous` on a running server, or `mod-event-stormwind-rendezvous.Enable = 0` for the next
  start): the names find no script, and the core gives the creatures their `ai_name`.

Rows: `data/sql/world/2026_12_27_95_start_only_from_windsor.rows.sql` starts the masquerade from Windsor only, not from a shared quest; `2026_12_27_96_accept_steps_one_clock.rows.sql` times the accept steps of quests 6403 and 5503003 on one clock.

Split out of the core by script.
