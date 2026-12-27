# Deliberate differences from Tortoise

Tortoise behaviour is the target. Each entry below is a clear Tortoise bug that is fixed here on purpose.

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
