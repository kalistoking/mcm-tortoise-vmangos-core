-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
DELETE FROM `creature_ai_events` WHERE `id`=1448401;
DELETE FROM `creature_ai_events` WHERE `id`=1448501;
DELETE FROM `creature_ai_scripts` WHERE `id`=1448401;
DELETE FROM `creature_ai_scripts` WHERE `id`=1448501;
DELETE FROM `gossip_menu` WHERE `entry`=7167 AND `text_id`=8437;
UPDATE `spell_template` SET `effectDieSides1`=26, `effectBasePoints1`=79, `customFlags`=160 WHERE `entry`=23073;
