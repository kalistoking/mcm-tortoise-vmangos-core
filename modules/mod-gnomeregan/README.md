# mod-gnomeregan

Gnomeregan behaves as in Tortoise: this module's C++ over Tortoise's rows. Only the Crowd Pummeler (6229) follows
upstream vmangos. The core registers none of the map's script names, so with the module off no C++ runs on the map
and the database rows stand in (the core keeps only the Collecting Fallout spell script).

Gnomeregan's C++ lives here and nowhere else:
its files are gone from the core, with their lines in `src/scripts/CMakeLists.txt` and
`ScriptLoader.cpp`; the module registers their scripts under the names the world database gives.
After the second move map 90 has no C++ outside this module, and the module registers 6 script names (the punchograph, the instance,
Thermaplugg, the gnome-face buttons, Emi Shortfuse and Kernobee).

Taken from the core:

- `src/scripts/dungeons/gnomeregan/gnomeregan_punchograph.cpp`

The second move took the last four files of the folder, by `git mv`,
inside `namespace mod_gnomeregan` (the header too, inside its include guard); the first move line above stays as history:

- `src/scripts/dungeons/gnomeregan/boss_thermaplugg.cpp` (Thermaplugg and `go_gnomeface_button`)
- `src/scripts/dungeons/gnomeregan/gnomeregan.cpp` (Emi Shortfuse's escort, Grubbis, Kernobee's follower quest)
- `src/scripts/dungeons/gnomeregan/instance_gnomeregan.cpp` (the instance, map 90)
- `src/scripts/dungeons/gnomeregan/gnomeregan.h`

## The switch

- **loaded**: its C++ runs, as before;
- **unloaded** (`module unload mod-gnomeregan` on a running server, or `mod-gnomeregan.Enable = 0` for the next
  start): the names find no script, and the core gives the creatures their `ai_name`.

## Module off

With the module unloaded map 90 gets a `GenericInstanceData` (64 slots, no hooks) and the rows. Lost with the C++:

- Emi Shortfuse's event: her gossip option, the escort, the seven trogg packs, the cave-ins, the explosive charges,
  Grubbis and Chomper;
- Kernobee's follower quest A Fine Mess (2904) with the Alarm-a-bomb race;
- Thermaplugg's fight: his yells, knock-backs, the bomb faces, the Walking Bombs, the buttons and the Final Chamber's lock.

**Thermaplugg's Activate Bomb (lab check E4; re-checked 2026-10-24 against the Tortoise rows line, commit b08ce198, still lost).** The `pEffectDummyCreature` hook of his script
(`boss_thermaplugg.cpp:235`) answers the dummy effect 0 of Activate Bomb 11511 (phase one) and 11795 (phase two): it asks
the instance to switch on one of the six gnome faces picked at random (`DoActivateBombFace`, `instance_gnomeregan.cpp:286`,
which opens the face's door-or-button object and starts a 3 s bomb timer); his AI casts the spell on itself every 12 to 17 s
(6 to 12 s in phase two), and each lit face then spawns a Walking Bomb every 10 to 25 s while fewer than six stand
(`boss_thermaplugg.cpp:184-221`). Module off nothing casts either spell (no row in the repo names 11511 or 11795), the map
has a `GenericInstanceData` with no faces to switch, and the dummy effect would do nothing if something did cast it. So no
face lights and no bomb walks, and the buttons (`go_gnomeface_button`, which switch a face off again) have nothing to
switch off. Still so on the Tortoise rows line: `gnomeregan_as_rows.sql` (generator `a13_gnomeregan.py`) covers the punchographs
only and says Thermaplugg stays C++, and no row in `sql/` names 11511 or 11795. In the Tortoise rows world Thermaplugg (7800) has
no `ai_name`, so the old EventAI rows 780001-780006 (Knock Away, three yells, a Walking Bomb every 30 s) do not run
either: a tank-and-spank Thermaplugg with no abilities.

The save layout loads both ways. The full list, covered and not covered, is `docs/am2-gnomeregan-module-move-spec.md`
("What module off means for the map").

Split out of the core by script; the remaining files were moved by hand.
