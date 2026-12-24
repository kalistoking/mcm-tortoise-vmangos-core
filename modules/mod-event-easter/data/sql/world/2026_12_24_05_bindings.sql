-- Script bindings of this module that every installation needs.
-- A stock world has no item_template.script_name (and no item 92010).
SET @stmt = IF((SELECT COUNT(*) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'item_template' AND COLUMN_NAME = 'script_name') > 0,
    'UPDATE `item_template` SET `script_name` = ''item_easter_egg'' WHERE `entry` = 92010', 'SELECT 1');
PREPARE st FROM @stmt; EXECUTE st; DEALLOCATE PREPARE st;
UPDATE `creature_template` SET `script_name` = 'npc_egg_hunter' WHERE `entry` = 60150;
