-- LAB ONLY, rows world w1 (mod-naxxramas not loaded). Never into database_updates/, never into a d6 branch.
-- What: Gothik's side headcount, final 10, test 1. The rows' headcount of 10 is conditions 533454/533455 (type 71,
-- Gothik's data 0 / data 1 at most 10), read by 533456 = ok(10) and 533461 = low(10). Their value2 cannot go 10 -> 1:
-- unique_conditions (type, value1, value2, flags, value3, value4) already holds that tuple in 533588/533589 (the ground
-- headcount of 1). So the test writes the same number another way: data <= 1 is NOT (data >= 2): value2 2, value3 1
-- (>=), flags 1 (reverse). The wave and the Kel'Thuzad timers are not part of this file: the world lab factor
-- (.debug timescale) shortens them on both worlds. The C++ world w2 holds the same value as the conf
-- mod-naxxramas.Gothik.SideHeadcount = 1; the card is one for both worlds.
-- No lab_overlay mark: the card declares no [[scaled]], and an overlay applied that the card does not name would end
-- its run nelze posoudit. The lab operator proves the live value by the read-back below, before the run and after the restore.

-- APPLY (idempotent), then `reload conditions` on the world console (or a restart):
UPDATE `conditions` SET `value2` = 2, `value3` = 1, `flags` = 1 WHERE `condition_entry` IN (533454, 533455) AND `type` = 71 AND `value2` = 10 AND `value3` = 2 AND `flags` = 0;

-- READ-BACK (after the apply): expect 533454:2:1:1,533455:2:1:1
SELECT GROUP_CONCAT(CONCAT(`condition_entry`, ':', `value2`, ':', `value3`, ':', `flags`) ORDER BY `condition_entry`) AS seen FROM `conditions` WHERE `condition_entry` IN (533454, 533455);

-- READ-BACK, the rest of the state (both after the apply and after the restore): expect `20000|533454,533455|533454,533455|<0 or 1>` (the wave timer is the retail 20000, 533456/533461 still read 533454/533455; the last field only says whether a lab_overlay table exists)
SELECT CONCAT_WS('|', (SELECT `datalong2` FROM `generic_scripts` WHERE `id` = 5330298 AND `command` = 115 LIMIT 1), (SELECT CONCAT(`value1`, ',', `value2`) FROM `conditions` WHERE `condition_entry` = 533456), (SELECT CONCAT(`value1`, ',', `value2`) FROM `conditions` WHERE `condition_entry` = 533461), (SELECT COUNT(*) FROM `information_schema`.`tables` WHERE `table_schema` = DATABASE() AND `table_name` = 'lab_overlay')) AS seen;
-- and, when the table exists (the last field is 1), `SELECT `name` FROM `lab_overlay`;` must not list p4-a30p4g.
