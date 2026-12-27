# mod-event-april-fools

April Fools' Day of Tortoise WoW, whose core asks `World::IsAprilFools()` (saved variable 42000) in seven places. The
module answers the same seven through hooks; the core knows nothing of the event. It is off until the variable is set.

No row can say any of this, so the module has no rows form and no `.Cpp` switch.
