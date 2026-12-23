# Molten Core: lines proven by reading only (2026-12-07)

| row | mechanic | C++ read | why no card can prove it |
|---|---|---|---|
| MJ-M9 | each add death raises the living adds' melee damage (dmg + dmg / AddVivant) | boss_majordomo_executus.cpp:143-165 | no wire, chat or GM line shows an add's weapon damage; no Lua probe of it exists |
| MJ-M10 | at four adds left: polymorph and stun immunity, confuse removed; at one left the same step | boss_majordomo_executus.cpp:167-185 | the immunities write no line; proving them needs a polymorph/stun cast on an add (no source in the lab) |
| RA-M7 | Lava Burst waves of three (GO 178088), phase 1 and submerged | boss_ragnaros.cpp:245-291, :416, :426 | the waves start after the eight Sons of Flame are banished or dead, and the lab has no banish source |
| RA-M8 | early emerge when every son is banished or dead | boss_ragnaros.cpp:368-390 | the same: no banish source for the eight sons |
| RA-M9 (yell) | kill yell SAY_KILL when he kills a player (not Domo) | boss_ragnaros.cpp:213-220 | One is a god: nobody dies, so no victim for the yell (the slot 9 part has mc-ragnaros-done). 2026-12-17: now a card, mc-ragnaros-kill-yell (One drops god mode after the route); this row stays as the reading |
| X-M5 | a 19th Lava Spawn within 100 yd is despawned (cap MAX_LAVA_SPAWNS = 18) | instance_molten_core.cpp:307-313; molten_core.h:37 | 19 spawns need 19 creature adds (`.npc add` writes creature rows, never used by a card); no lab aid summons them |
| TW-M2 (heals) | a heal on one twin raises the other by the same percent (HealedBy: uiAmount / max health * twin max health, capped at max) | boss_twin_golems.cpp:59-67 | a heal reaches HealedBy only when a friendly caster heals the hostile twin; the lab has no healer on the twins' side and a GM cast of a heal on a hostile creature is refused as an invalid target; the damage half is proven by mc-twins-health |
