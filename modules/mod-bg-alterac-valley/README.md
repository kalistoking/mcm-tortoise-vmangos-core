# mod-bg-alterac-valley

Alterac Valley: the battleground class, its creature, gameobject and quest scripts and Ryson's All
Seeing Eye. The core keeps the generic battleground framework and the type and queue ids.

Ported from TortoiseWoW where it differs from vmangos: the team with fewer players gets spell 46438
once, players get spell 44025 on entering, the wrong team at an exit portal (and at areatrigger 95)
is told so, and a premature finish has no winner. vmangos-only parts kept as they were: the Snivvle
yell, the ghost gate event, the cavalry assault reputation before patch 1.6, the honorable kill
reputation reward and the GM battleground commands.

Honor values come from `mod-honor-rules`, graveyard ids from `mod-world-safe-locs`; neither is needed.
