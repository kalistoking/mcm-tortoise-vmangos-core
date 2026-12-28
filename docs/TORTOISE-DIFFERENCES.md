# Deliberate differences from Tortoise

Tortoise behaviour is the target. Each entry below is a clear Tortoise bug that is fixed here on purpose.

## Crescent Grove and Karazhan Crypt: no whole-zone pull

The instance scripts of both dungeons on Tortoise hold a call that would pull every creature of the instance into each
fight. A combat test in front of it never passes, so it never runs there. Here the call is left out, in the modules'
C++ (`mod-crescent-grove`, `mod-karazhan-crypt`) and in their rows: what a player meets is what Tortoise plays, the
source of the script is what differs. Do not restore the pull by dropping that test.

## Escort NPC running off after it respawns

On Tortoise an escort NPC that ended an escort dead can be sent towards the place of its last fight when its area
unloads, and it then runs there from its spawn point after respawning, so a player does not find the quest giver.
Here a dead escort NPC is not sent anywhere (`src/game/AI/ScriptedEscortAI.cpp`).

## Follower NPC stuck on a creature that gave up the fight

On Tortoise an NPC that follows a player can keep a creature that evaded and went home on its threat list. It then
starts and stops attacking it without end, does not move and is lost. Here a following NPC drops such a creature from
its threat list and returns to the player, with its C++ script (`src/game/AI/ScriptedFollowerAI.cpp`) and with its rows
(`src/game/AI/CreatureEventAI.cpp`).

## Standing up in the same moment as a cast

On Tortoise a spell cast sent together with standing up can fail with "not standing". Here both are handled in the
order they arrive.

## Creature say and yell lines picked by text id

On Tortoise a player can read a raw `%s` instead of the name, and a monster yell is sent as a say. Here the name is
put into the text and a yell is a yell.

## Lost farm sheep

On Tortoise the branch of the sheep's gossip depends on memory that was never written. Here it is the intended
chance of 20 %.

## Ignite in two copies of one dungeon

On Tortoise two groups in separate copies of a dungeon share the Ignite contributions on the same creature. Here
each instance keeps its own.

## Mariella's sacrifice phase

On Tortoise the phase has no end when nobody eligible to be sacrificed is left. Here it ends.

## Quest 42085, The Moonhoof Celebration

On Tortoise the quest has no objectives and is complete as soon as it is accepted. Here, on C++ and on rows worlds,
it requires its event.

## Quest 4261, Ancient Spirit (rows worlds only)

In rows worlds the quest requires its event; on Tortoise it does not. C++ worlds keep the Tortoise behaviour.

## Argent Dawn reward givers changing faction

On Tortoise a Horde reward giver of the Scourge Invasion can turn into the Alliance one, because the script reads
memory that was never written. Here a Horde giver stays Horde (`mod-event-naxxramas`).

## Tilted objects in buildings (vmaps and mmaps)

Tortoise's extractor reads the rotation of a building's doodads (pipes, chairs, lamps) with the sign of one axis
flipped, so a tilted one blocks sight and paths in a place where the client does not show it. Here the rotation is
taken as it stands in the client files (`contrib/vmap_extractor/vmapextract/model.cpp`, `Doodad::ExtractSet`).

## Buyback list with a free place

On Tortoise, selling into a buyback list that has a free place below a taken one can still throw out the oldest sold
item. Here the free place is used (`src/game/Objects/Player.cpp`, `Player::AddItemToBuyBackSlot`).

## Buildings and objects missing from or misplaced in the map data

The client data gives some objects on the map the same id twice, gives different models the same file name, and does
not name every tile that a building reaches. Tortoise's extractors read it as it stands. Here
(`contrib/vmap_extractor`, `src/game/vmap/TileAssembler.cpp`):

- Two objects with one id are both kept, unless they are the same model in the same place. On Tortoise only the first
  one blocks sight and paths: about 210 buildings and 9500 smaller objects are missing, for example two Dark Iron
  towers above the Slag Pit.
- Two models with one file name in different folders each keep their own collision. On Tortoise the second one gets the
  walls of the first, for example the common human farm those of a custom farm.
- A building or object is listed on every map tile it reaches. On Tortoise it does not block on the tiles where the
  client does not name it.
- A building whose stored bound is smaller than its walls (Kul Tiras battleship and town, two Desolace bridges)
  blocks as a whole. On Tortoise the part outside the bound does not block.

## Water on dry ground

A cell of a map's water layer that the client does not draw carries the mark `0x0F`, sometimes together with other
flags. Tortoise takes only the bare mark as dry, so about 81000 dry cells count as water, for example in Northridge
Point, where walking on grass can start the breath timer. Here the other flags are ignored
(`contrib/extractor/System.cpp`).

## Flooded rooms in buildings

A few indoor rooms have a liquid type but no water surface in the client files: the client floods them up to the
ceiling. On Tortoise they are dry on the server. Here they are filled with water
(`contrib/vmap_extractor/vmapextract/wmo.cpp`). The pathfinding data leaves this water out.

## Entering the world while the character is being backed up

An approved departure. At the character list the server writes a backup of a character above
`AutoPDump.MinCharLevel`, at most once a week. On Tortoise the character stays locked for up to about five seconds and
entering the world in that time is refused. Here the backup starts at once, and an entry that comes before it is
written waits and then goes on (`src/game/ServerTools.cpp`, `src/game/Handlers/CharacterHandler.cpp`,
`WorldSession::StartHeldLogin`).

## The knockback at C'Thun's stomach exit

An approved departure. The knockback that waits above C'Thun's stomach (spell 26230) counts as a helpful spell, and such an
area spell reaches only friends of its caster, so on Tortoise the players who leave the stomach are not thrown. Here a
`spell_mod` row marks the spell as harmful and it throws them away from the exit.

## Sapphiron's Wing Buffet and the Buru egg

An approved departure. Both area spells (29328, 19593) count as helpful, so on Tortoise they miss the players. Here
`spell_script_target` rows name their targets: Wing Buffet takes players, the egg explosion takes players and Buru.

## Soul Revival from a dying Necrotic Shard

An approved departure. When a Necrotic Shard of the Scourge Invasion dies it casts Soul Revival (28681), 10% more damage for
the players around it. The spell counts as helpful, so on Tortoise it misses the players. Here a `spell_script_target` row
names players as its targets.
