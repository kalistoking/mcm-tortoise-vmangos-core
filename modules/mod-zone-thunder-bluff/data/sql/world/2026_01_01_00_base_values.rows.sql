-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
UPDATE `creature_template` SET `npc_flags`=3 WHERE `entry`=3057;
UPDATE `creature_template` SET `npc_flags`=3 WHERE `entry`=8664;
