-- Rows of this module: steps of the same moment run in the order Tortoise runs them. The inserts in the files before
-- this one number some of these steps differently. Idempotent.
UPDATE `gossip_scripts` SET `priority` = CASE WHEN `command` = 0 THEN 0 WHEN `command` = 37 THEN 1 ELSE `priority` END WHERE `id` = 6249801 AND `delay` = 5;
