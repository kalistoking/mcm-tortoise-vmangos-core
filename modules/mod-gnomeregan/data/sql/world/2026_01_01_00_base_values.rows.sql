-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
DELETE FROM `creature_ai_events` WHERE `id`=780005;
DELETE FROM `creature_ai_events` WHERE `id`=780006;
DELETE FROM `creature_ai_scripts` WHERE `id`=780005;
DELETE FROM `creature_ai_scripts` WHERE `id`=780006;
UPDATE `gameobject_template` SET `data3`=1423450 WHERE `entry`=142345;
UPDATE `gameobject_template` SET `data3`=1424750 WHERE `entry`=142475;
UPDATE `gameobject_template` SET `data3`=1424760 WHERE `entry`=142476;
UPDATE `gameobject_template` SET `data3`=1426960 WHERE `entry`=142696;
