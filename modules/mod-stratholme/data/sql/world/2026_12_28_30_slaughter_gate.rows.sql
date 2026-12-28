-- Slaughter Square gate 49594 at Ramstein's death: the C++ (DoUseDoorOrButton) shuts it if somebody had already opened it,
-- and opens it otherwise. The reset runs first and does nothing on an unused door; after it has shut an open one the
-- open-door step cannot use the door again in the same moment. Runs twice safely; a world without these rows gets nothing.
DELETE FROM `generic_scripts` WHERE `id` = 3291003 AND `command` = 87;
UPDATE `generic_scripts` SET `priority` = 1 WHERE `id` = 3291003 AND `delay` = 0 AND `command` = 11 AND `datalong` = 49594;
INSERT INTO `generic_scripts`
(`id`, `delay`, `priority`, `command`, `target_param1`, `target_type`, `data_flags`, `comments`)
SELECT 3291003, 0, 0, 87, 49594, 14, 16, 'Slaughter Square Gate - shut it if it already stands open'
FROM `generic_scripts` WHERE `id` = 3291003 AND `command` = 11 AND `datalong` = 49594 LIMIT 1;
