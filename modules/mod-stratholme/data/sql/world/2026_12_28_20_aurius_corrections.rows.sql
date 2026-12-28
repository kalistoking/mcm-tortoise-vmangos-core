-- Aurius (10931) at Baron Rivendare: the Baron could take him to 1 hp before he struck, faster than the 200 ms threat drop.
-- The fight now sets UNIT_FLAG_NOT_ATTACKABLE_1 on him before his attack step (the flag is read on a victim only, so he still
-- attacks the Baron) and the feign takes it off after CombatStop has given his own faction back. The threat drop rule goes.
-- Runs twice safely; a world without these rows gets nothing.
DELETE FROM `generic_scripts` WHERE `id` = 3291012 AND `command` = 4 AND `datalong` = 46;
UPDATE `generic_scripts` SET `priority` = 2 WHERE `id` = 3291012 AND `command` = 26;
UPDATE `generic_scripts` SET `priority` = 3 WHERE `id` = 3291012 AND `command` = 75;
INSERT INTO `generic_scripts`
(`id`, `delay`, `priority`, `command`, `datalong`, `datalong2`, `datalong3`, `datalong4`, `target_param1`, `target_param2`, `target_type`, `data_flags`, `dataint`, `dataint2`, `dataint3`, `dataint4`, `x`, `y`, `z`, `o`, `condition_id`, `comments`)
SELECT 3291012, 0, 1, 4, 46, 128, 1, 0, 0, 0, 0, 16, 0, 0, 0, 0, 0, 0, 0, 0, 0, 'Aurius - no creature may attack him, as with the neutral 1080 of the C++'
FROM `generic_scripts` WHERE `id` = 3291012 AND `command` = 26 LIMIT 1;
UPDATE `generic_scripts` SET `datalong2` = 128, `comments` = 'Aurius - attackable again (the fight set NOT_ATTACKABLE_1)'
WHERE `id` = 3291046 AND `command` = 4 AND `datalong` = 46 AND `datalong2` = 512 AND `datalong3` = 2;
DELETE FROM `creature_ai_events` WHERE `id` = 1044004;
DELETE FROM `creature_ai_scripts` WHERE `id` = 1044004;
