-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
DELETE FROM `scripted_areatrigger` WHERE `entry`=2786;
