-- Aurius (10931) at Baron Rivendare: the fight no longer sets UNIT_FLAG_IMMUNE_TO_NPC on him. That flag also refuses his own
-- attack on a creature, so the attack step failed every second. The C++ (npc_Aurius) sets no flag; its faction 1080 is neutral
-- to the Baron, so the Baron never takes him as a victim. The rows need faction 250 for the attack step; how he is kept from
-- being attacked then is in *_aurius_corrections.rows.sql. Runs twice safely; a world without these rows gets nothing.
DELETE FROM `generic_scripts` WHERE `id` = 3291012 AND `command` = 4 AND `datalong` = 46 AND `datalong2` = 512;
