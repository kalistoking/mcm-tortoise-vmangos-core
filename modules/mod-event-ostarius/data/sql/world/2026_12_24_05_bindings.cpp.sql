-- Script names of this module's C++ AI: applied only where that C++ is on.
UPDATE `creature_template` SET `script_name` = 'boss_ostarius' WHERE `script_name` = '' AND `entry` IN (80935);
UPDATE `creature_template` SET `script_name` = 'mob_uldum_construct' WHERE `script_name` = '' AND `entry` IN (80938);
UPDATE `creature_template` SET `script_name` = 'mob_uldum_sentry' WHERE `script_name` = '' AND `entry` IN (80939);
UPDATE `creature_template` SET `script_name` = 'npc_uldum_pedestal' WHERE `script_name` = '' AND `entry` IN (80970);
UPDATE `gameobject_template` SET `script_name` = 'GO_pedestal_of_uldum' WHERE `script_name` = '' AND `entry` IN (142343);
UPDATE `gameobject_template` SET `script_name` = 'go_uldum_portal' WHERE `script_name` = '' AND `entry` IN (3000270);
UPDATE `gameobject_template` SET `script_name` = 'go_uldum_suppression' WHERE `script_name` = '' AND `entry` IN (3000271);
