-- Script names of this module's C++ AI: applied only where that C++ is on.
UPDATE `creature_template` SET `script_name` = 'npc_caravan_vendor' WHERE `script_name` = '' AND `entry` IN (12245, 12246);
UPDATE `gameobject_template` SET `script_name` = 'go_serpent_statue' WHERE `script_name` = '' AND `entry` IN (177673);
