-- Rows of this module: steps of the same moment run in the order Tortoise runs them. The inserts in the files before
-- this one number some of these steps differently. Idempotent.
UPDATE `creature_ai_scripts` SET `priority` = CASE WHEN `command` = 15 AND `datalong2` = 7 THEN 0 WHEN `command` = 37 AND `datalong2` = 1 THEN 1 WHEN `command` = 39 AND `datalong2` = 0 THEN 2 WHEN `command` = 11 AND `datalong2` = 0 THEN 3 WHEN `command` = 37 AND `datalong2` = 3 THEN 4 ELSE `priority` END WHERE `id` = 485702 AND `delay` = 0;
