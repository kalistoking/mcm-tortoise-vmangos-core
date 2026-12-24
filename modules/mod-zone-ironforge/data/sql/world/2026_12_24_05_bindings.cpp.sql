-- Script names of this module's C++ AI: applied only where that C++ is on.
UPDATE `creature_template` SET `script_name` = 'boss_magni_bronzebeard' WHERE `script_name` = '' AND `entry` IN (2784);
UPDATE `creature_template` SET `script_name` = 'npc_blacksmithing_specialisations' WHERE `script_name` = '' AND `entry` IN (11145, 11176);
UPDATE `creature_template` SET `script_name` = 'npc_tinker_mekkatorque' WHERE `script_name` = '' AND `entry` IN (7937);
