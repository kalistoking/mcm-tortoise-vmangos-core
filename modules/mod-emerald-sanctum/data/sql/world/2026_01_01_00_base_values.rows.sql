-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
UPDATE `creature_template` SET `faction`=7 WHERE `entry`=60748;
UPDATE `tw_x_creature_template` SET `unit_flags`=65536 WHERE `entry`=60748;
