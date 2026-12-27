-- Script names of the module's AI that has no rows form: applied with the C++ switch on and off.
UPDATE `creature_template` SET `script_name` = 'npc_car_controller' WHERE `script_name` = '' AND `entry` IN (50529, 50531);
UPDATE `creature_template` SET `script_name` = 'npc_landing_site' WHERE `script_name` = '' AND `entry` IN (50537);
