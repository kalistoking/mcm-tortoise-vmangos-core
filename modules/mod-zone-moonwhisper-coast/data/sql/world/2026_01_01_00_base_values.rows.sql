-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
UPDATE `quest_template` SET `SpecialFlags`=2 WHERE `entry`=42085;
DELETE FROM `conditions` WHERE `condition_entry` IN (6300012);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(6300012,1071,0,6300040,0,0,0);
