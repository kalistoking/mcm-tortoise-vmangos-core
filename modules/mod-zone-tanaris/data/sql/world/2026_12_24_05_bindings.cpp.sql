-- Script names of this module's C++ AI: applied only where that C++ is on.
UPDATE `creature_template` SET `script_name` = 'mob_aquementas' WHERE `script_name` = '' AND `entry` IN (9453);
UPDATE `gameobject_template` SET `script_name` = 'go_slickwick_control_panel' WHERE `script_name` = '' AND `entry` IN (2020225, 2020226, 2020227, 2020228);
