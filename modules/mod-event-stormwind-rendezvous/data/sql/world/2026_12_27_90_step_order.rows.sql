-- Rows of this module: steps of the same moment run in the order Tortoise runs them. The inserts in the files before
-- this one number some of these steps differently. Idempotent.
UPDATE `gossip_scripts` SET `priority` = CASE WHEN `command` = 32 THEN 0 WHEN `command` = 114 THEN 1 WHEN `command` = 4 THEN 2 WHEN `command` = 25 THEN 3 ELSE `priority` END WHERE `id` = 5503001 AND `delay` = 0;
UPDATE `gossip_scripts` SET `priority` = CASE WHEN `command` = 108 THEN 0 WHEN `command` = 3 THEN 1 ELSE `priority` END WHERE `id` = 5503001 AND `delay` = 2000;
UPDATE `quest_start_scripts` SET `priority` = CASE WHEN `command` = 32 THEN 0 WHEN `command` = 107 THEN 1 WHEN `command` = 4 THEN 2 WHEN `command` = 114 THEN 3 WHEN `command` = 62 THEN 4 ELSE `priority` END WHERE `id` = 6403 AND `delay` = 0;
UPDATE `quest_start_scripts` SET `priority` = CASE WHEN `datalong` = 5503001 THEN 0 WHEN `datalong` = 0 THEN 1 WHEN `datalong` = 5503008 THEN 2 WHEN `datalong` = 5503011 THEN 3 ELSE `priority` END WHERE `id` = 6403 AND `delay` = 1;
