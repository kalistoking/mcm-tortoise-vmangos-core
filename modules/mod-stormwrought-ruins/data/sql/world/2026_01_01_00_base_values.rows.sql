-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
UPDATE `creature_template` SET `level_min`=36, `level_max`=36, `faction`=40, `flags_extra`=2 WHERE `entry`=62731;
