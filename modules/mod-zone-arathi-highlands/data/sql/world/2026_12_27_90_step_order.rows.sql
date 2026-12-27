-- Rows of this module: steps of the same moment run in the order Tortoise runs them. The inserts in the files before
-- this one number some of these steps differently. Idempotent.
UPDATE `quest_start_scripts` SET `priority` = CASE WHEN `datalong` = 230121 THEN 0 WHEN `datalong` = 4500002 THEN 1 WHEN `datalong` = 999 THEN 2 WHEN `datalong` = 1 THEN 3 WHEN `datalong` = 147 THEN 4 WHEN `datalong` = 4500040 THEN 5 ELSE `priority` END WHERE `id` = 667 AND `delay` = 0;
