-- Script bindings of this module that every installation needs.
UPDATE `creature_template` SET `script_name` = 'arena_master' WHERE `script_name` = '' AND `entry` IN (50099, 81026);
