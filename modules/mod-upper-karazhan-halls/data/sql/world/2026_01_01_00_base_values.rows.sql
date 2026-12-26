-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
UPDATE `creature_template` SET `loot_id`=2000291 WHERE `entry`=59989;
UPDATE `spell_template` SET `effect1`=77 WHERE `entry`=51083;
UPDATE `spell_template` SET `effect1`=77 WHERE `entry`=51086;
UPDATE `spell_template` SET `effect1`=77 WHERE `entry`=51185;
UPDATE `spell_template` SET `effect1`=77 WHERE `entry`=51199;
UPDATE `spell_template` SET `effect1`=77, `effect2`=77 WHERE `entry`=51203;
UPDATE `spell_template` SET `effect1`=77, `effect2`=77 WHERE `entry`=51205;
UPDATE `spell_template` SET `effect1`=77 WHERE `entry`=51216;
