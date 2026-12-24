-- Script names of this module's C++ AI: applied only where that C++ is on.
UPDATE `creature_template` SET `script_name` = 'npc_den_commander' WHERE `script_name` = '' AND `entry` IN (160102, 160105);
UPDATE `creature_template` SET `script_name` = 'npc_den_recruit' WHERE `script_name` = '' AND `entry` IN (160100, 160101, 160103);
