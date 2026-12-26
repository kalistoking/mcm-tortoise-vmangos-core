-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
UPDATE `spell_template` SET `effect2`=77, `effectImplicitTargetA2`=25 WHERE `entry`=25813;
