-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
UPDATE `tw_x_creature_template` SET `unit_flags`=33554432 WHERE `entry`=160100;
UPDATE `tw_x_creature_template` SET `unit_flags`=33554432 WHERE `entry`=160101;
UPDATE `tw_x_creature_template` SET `unit_flags`=33558528 WHERE `entry`=160102;
UPDATE `tw_x_creature_template` SET `unit_flags`=33554432 WHERE `entry`=160103;
UPDATE `tw_x_creature_template` SET `unit_flags`=33558528 WHERE `entry`=160105;
UPDATE `spell_template` SET `effect2`=77, `effectImplicitTargetA2`=25 WHERE `entry`=19938;
