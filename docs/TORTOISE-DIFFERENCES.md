# Deliberate differences from Tortoise

Tortoise behaviour is the target. Each entry below is a clear Tortoise bug that is fixed here on purpose.

## Escort NPC running off after it respawns

On Tortoise an escort NPC that ended an escort dead can be sent towards the place of its last fight when its area
unloads, and it then runs there from its spawn point after respawning, so a player does not find the quest giver.
Here a dead escort NPC is not sent anywhere (`src/game/AI/ScriptedEscortAI.cpp`).
