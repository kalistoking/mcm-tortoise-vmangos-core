# mod-bg-arathi-basin

Arathi Basin: the battleground class. The core keeps the generic battleground framework and the
type and queue ids.

Ported from TortoiseWoW where it differs from vmangos: entering PvP combat effects end on a flag
click, the wrong team at an exit portal is told so, and a premature finish goes to the team with
more resources. vmangos-only parts kept as they were: the ghost gate event, the pre-1.10
reputation values and the pre-1.7 client paths.

Honor and reputation values come from `mod-honor-rules`, graveyard ids from `mod-world-safe-locs`;
neither is needed.
