# mod-event-darkmoon-faire

The Darkmoon Faire as Tortoise WoW has it: the weekly scheduler of the game events 4, 5, 23 and 24 (odd weeks of the
year the Alliance site, even weeks the Horde site, Wednesday the installation) and the faire's scripts (the music
object, the Steam Tonk creatures, Sayge).

The scheduler registers with the core's game event pass (`GameEventMgr::AddHardcodedEvent`), which leaves these four
events out of its own window loop while the module is loaded.

## The switch

`module unload mod-event-darkmoon-faire` on a running server, or `mod-event-darkmoon-faire.Enable = 0` for the next
start: the names find no script, and the four events follow their `game_event_schedule` rows.

With `mod-event-darkmoon-faire.Cpp = 0` the music object, the Steam Tonk creatures and Sayge run on the module's
`*.rows.sql` files; the scheduler and the spell scripts stay C++.
