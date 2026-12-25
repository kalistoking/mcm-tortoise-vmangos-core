# mod-spells-vanilla-rules

Vanilla (1.12) spell rules that belong to no class, moved out of the core. The core only enforces the groups a module
gives it (`MCM_HOOK_SPELL_GENERAL_GROUP`, asked for a spell no class module put into a group).

| group | number | rule |
|---|---|---|
| tracking | 7 | one per target |
| flask | 16 | one per target (the `spell_elixir` table) |
| well fed | 19 | one per target |
| food, drink, food and drink | 20, 21, 22 | one per target; food and drink spells replace their own kind and the ones that are both |
| attack speed slow | 23 | one per target, a weaker one is refused |
| movement slow | 24 | one per target, a weaker one is refused |

Every install selection builds and enables it. With `mod-spells-vanilla-rules.Enable = 0`, or built without it, these auras stack.
