-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
DELETE FROM `creature_ai_events` WHERE `id`=899712;
DELETE FROM `creature_ai_events` WHERE `id`=899708;
DELETE FROM `creature_ai_events` WHERE `id`=899705;
UPDATE `creature_template` SET `spell_list_id`=0 WHERE `entry`=61365;
UPDATE `creature_template` SET `spell_list_id`=0 WHERE `entry`=61390;
UPDATE `creature_template` SET `spell_list_id`=0 WHERE `entry`=61418;
