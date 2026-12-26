-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
UPDATE `spell_template` SET `effect1`=77 WHERE `entry`=23424;
