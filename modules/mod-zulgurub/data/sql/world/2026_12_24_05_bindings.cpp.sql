-- Script names of this module's C++ AI: applied only where that C++ is on.
UPDATE `creature_template` SET `script_name` = 'boss_thekal' WHERE `script_name` = '' AND `entry` IN (14509, 14599);
UPDATE `creature_template` SET `script_name` = 'mob_spawn_of_marli' WHERE `script_name` = '' AND `entry` IN (15041);
UPDATE `creature_template` SET `script_name` = 'mob_zealot_lorkhan' WHERE `script_name` = '' AND `entry` IN (11347);
UPDATE `creature_template` SET `script_name` = 'mob_zealot_zath' WHERE `script_name` = '' AND `entry` IN (11348);
UPDATE `creature_template` SET `script_name` = 'npc_brazier' WHERE `script_name` = '' AND `entry` IN (987800);
UPDATE `gameobject_template` SET `script_name` = 'go_pile_dechets' WHERE `script_name` = '' AND `entry` IN (180228, 180229);
UPDATE `gameobject_template` SET `script_name` = 'go_table_madness' WHERE `script_name` = '' AND `entry` IN (180358, 180364, 180365, 180393, 987654, 987655, 987656, 987657);
