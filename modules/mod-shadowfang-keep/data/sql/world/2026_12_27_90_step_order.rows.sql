-- Rows of this module: steps of the same moment run in the order Tortoise runs them. The inserts in the files before
-- this one number some of these steps differently. Idempotent.
UPDATE `creature_movement_scripts` SET `priority` = CASE WHEN `dataint` = 0 THEN 0 WHEN `dataint` = 1321 THEN 1 WHEN `dataint` = 1322 THEN 2 ELSE `priority` END WHERE `id` = 384911 AND `delay` = 0;
UPDATE `creature_movement_scripts` SET `priority` = CASE WHEN `command` = 0 THEN 0 WHEN `command` = 25 THEN 1 ELSE `priority` END WHERE `id` = 384911 AND `delay` = 10;
UPDATE `creature_movement_scripts` SET `priority` = CASE WHEN `command` = 0 THEN 0 WHEN `command` = 15 THEN 1 ELSE `priority` END WHERE `id` = 385012 AND `delay` = 0;
UPDATE `creature_movement_scripts` SET `priority` = CASE WHEN `command` = 0 THEN 0 WHEN `command` = 18 THEN 1 ELSE `priority` END WHERE `id` = 385012 AND `delay` = 12;
