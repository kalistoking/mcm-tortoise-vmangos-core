-- The boss doors' death rules open their door only on map 36 (condition 5564402, MAP_ID): Rhahk'Zor, Sneed or Gilnid killed
-- elsewhere has no door to open and wrote a console error. Runs after the base values and again without harm.
DELETE FROM `conditions` WHERE `condition_entry` = 5564402;
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5564402,33,36,0,0,0,0);
UPDATE `creature_ai_scripts` SET `condition_id` = 5564402 WHERE `id` = 64402 AND `command` = 11 AND `datalong` = 30533 AND `condition_id` = 0;
UPDATE `creature_ai_scripts` SET `condition_id` = 5564402 WHERE `id` = 64301 AND `command` = 11 AND `datalong` = 26185 AND `condition_id` = 0;
UPDATE `creature_ai_scripts` SET `condition_id` = 5564402 WHERE `id` = 176302 AND `command` = 11 AND `datalong` = 26182 AND `condition_id` = 0;
