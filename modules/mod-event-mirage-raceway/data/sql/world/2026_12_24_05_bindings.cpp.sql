-- Script names of this module's C++ AI: applied only where that C++ is on.
UPDATE `creature_template` SET `script_name` = 'npc_daisy' WHERE `script_name` = '' AND `entry` IN (4507);
UPDATE `creature_template` SET `script_name` = 'npc_dolores' WHERE `script_name` = '' AND `entry` IN (50533);
UPDATE `creature_template` SET `script_name` = 'npc_race_sheep' WHERE `script_name` = '' AND `entry` IN (50513);
UPDATE `gameobject_template` SET `script_name` = 'go_race_checkpoint' WHERE `script_name` = '' AND `entry` IN (1000039);
UPDATE `gameobject_template` SET `script_name` = 'go_speed_up' WHERE `script_name` = '' AND `entry` IN (1000051);
UPDATE `creature_template` SET `script_name` = 'npc_car_controller' WHERE `script_name` = '' AND `entry` IN (50529, 50531);
UPDATE `creature_template` SET `script_name` = 'npc_landing_site' WHERE `script_name` = '' AND `entry` IN (50537);
