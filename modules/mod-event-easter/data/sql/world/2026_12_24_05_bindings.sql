-- Script bindings of this module that every installation needs.
UPDATE `item_template` SET `script_name` = 'item_easter_egg' WHERE `entry` = 92010;
UPDATE `creature_template` SET `script_name` = 'npc_egg_hunter' WHERE `entry` = 60150;
