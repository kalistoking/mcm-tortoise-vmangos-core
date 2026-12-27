-- Rows of this module: steps of the same moment run in the order Tortoise runs them. The inserts in the files before
-- this one store these steps with the same priority, and the order such steps are read in is not fixed. Idempotent.
UPDATE `creature_ai_scripts` SET `priority` = CASE WHEN `command` = 44 THEN 0 WHEN `command` = 37 THEN 1 WHEN `command` = 52 THEN 2 WHEN `command` = 0 THEN 3 ELSE `priority` END WHERE `id` = 397601 AND `delay` = 0;
UPDATE `creature_ai_scripts` SET `priority` = CASE WHEN `command` = 37 THEN 0 WHEN `command` = 44 THEN 1 WHEN `command` = 43 THEN 2 WHEN `command` = 42 THEN 3 WHEN `command` = 4 THEN 4 ELSE `priority` END WHERE `id` = 397602 AND `delay` = 0;
