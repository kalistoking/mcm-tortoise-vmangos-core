# Naxxramas: lines proven by reading only (2026-12-17)

| row | mechanic | C++ read | why no card can prove it |
|---|---|---|---|
| FH-U4 (P-8) | after the Four Horsemen are DONE, a respawn of Zeliek, Thane, Blaumeux or Mograine is force-despawned (`forcedDespawn = GetData(TYPE_FOUR_HORSEMEN) == DONE` in `OnCreatureRespawn`) | instance_naxxramas.cpp:673-676, :714-719 | the Horsemen do not respawn inside a live instance after DONE: the respawn comes from loading the saved instance again, which needs a world restart; a card cannot restart the world mid-run (the restart pairs of MC MJ-E5 are the only such shape, and none is written for Naxxramas). SHEET-four-horsemen.md row FH-U4, STATIC by the maintainer 2026-12-12 |
