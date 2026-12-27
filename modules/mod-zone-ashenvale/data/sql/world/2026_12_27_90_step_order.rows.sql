-- Rows of this module: steps of the same moment run in the order Tortoise runs them. The inserts in the files before
-- this one number some of these steps differently. Idempotent.
UPDATE `event_scripts` SET `priority` = CASE WHEN `datalong` = 230121 AND ABS(`x` - 0) < 0.002 THEN 0 WHEN `datalong` = 3310091 AND ABS(`x` - 0) < 0.002 THEN 1 WHEN `datalong` = 3310090 AND ABS(`x` - 0) < 0.002 THEN 2 WHEN `datalong` = 12921 AND ABS(`x` - 2237.47998046875) < 0.002 THEN 3 WHEN `datalong` = 12921 AND ABS(`x` - 2202.159912109375) < 0.002 THEN 4 ELSE `priority` END WHERE `id` = 6721 AND `delay` = 0;
