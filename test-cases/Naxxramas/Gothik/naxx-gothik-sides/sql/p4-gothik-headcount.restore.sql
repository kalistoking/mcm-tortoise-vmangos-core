-- RESTORE of p4-gothik-headcount.sql (idempotent), then `reload conditions` on the world console (or a restart):
UPDATE `conditions` SET `value2` = 10, `value3` = 2, `flags` = 0 WHERE `condition_entry` IN (533454, 533455) AND `type` = 71 AND `value2` = 2 AND `value3` = 1 AND `flags` = 1;

-- READ-BACK (after the restore): expect 533454:10:2:0,533455:10:2:0
SELECT GROUP_CONCAT(CONCAT(`condition_entry`, ':', `value2`, ':', `value3`, ':', `flags`) ORDER BY `condition_entry`) AS seen FROM `conditions` WHERE `condition_entry` IN (533454, 533455);

-- READ-BACK, the rest of the state (both after the apply and after the restore): expect `20000|533454,533455|533454,533455|<0 or 1>` (the wave timer is the retail 20000, 533456/533461 still read 533454/533455; the last field only says whether a lab_overlay table exists)
SELECT CONCAT_WS('|', (SELECT `datalong2` FROM `generic_scripts` WHERE `id` = 5330298 AND `command` = 115 LIMIT 1), (SELECT CONCAT(`value1`, ',', `value2`) FROM `conditions` WHERE `condition_entry` = 533456), (SELECT CONCAT(`value1`, ',', `value2`) FROM `conditions` WHERE `condition_entry` = 533461), (SELECT COUNT(*) FROM `information_schema`.`tables` WHERE `table_schema` = DATABASE() AND `table_name` = 'lab_overlay')) AS seen;
-- and, when the table exists (the last field is 1), `SELECT `name` FROM `lab_overlay`;` must not list p4-a30p4g.
