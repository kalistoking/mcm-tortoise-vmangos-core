-- Rows of this module: steps of the same moment run in the order Tortoise runs them. The inserts in the files before
-- this one store these steps with the same priority, and the order such steps are read in is not fixed. Idempotent.
UPDATE `creature_ai_scripts` SET `priority` = CASE WHEN `command` = 37 AND `datalong` = 4 THEN 0 WHEN `command` = 15 THEN 1 WHEN `command` = 37 AND `datalong` = 13 THEN 10 ELSE `priority` END WHERE `id` = 1041603 AND `delay` = 0;
UPDATE `creature_ai_scripts` SET `priority` = CASE WHEN `command` = 37 THEN 0 WHEN `command` = 56 THEN 1 ELSE `priority` END WHERE `id` = 1044002 AND `delay` = 0;
