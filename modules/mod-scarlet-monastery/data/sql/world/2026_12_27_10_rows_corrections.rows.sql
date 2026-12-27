-- Rows of this module that differ from its C++. Idempotent.
-- Herod charges a victim more than 11 yd off, both bounding radii taken off: the C++ asks MELEE_RANGE + 10, and MELEE_RANGE is 1.
-- 189005 (15 yd) stays: other bosses read it too.
REPLACE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES (189016,1038,11,1,0,0,0);
UPDATE `creature_ai_events` SET `condition_id`=189016, `comment`='Herod - Rushing Charge at a victim 11 yd off' WHERE `id`=397506 AND `creature_id`=3975;
UPDATE `creature_ai_scripts` SET `comments`='Herod - Rushing Charge at a victim 11 yd off' WHERE `id`=397506;
