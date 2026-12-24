-- Script names of this module's C++ AI: applied only where that C++ is on.
UPDATE `creature_template` SET `script_name` = 'npc_arena_ambassador' WHERE `script_name` = '' AND `entry` IN (80926, 80927);
UPDATE `creature_template` SET `script_name` = 'npc_arena_vendor' WHERE `script_name` = '' AND `entry` IN (50015);
