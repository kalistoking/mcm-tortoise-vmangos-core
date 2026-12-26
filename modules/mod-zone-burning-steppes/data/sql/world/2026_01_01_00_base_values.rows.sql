-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
UPDATE `creature_ai_events` SET `condition_id`=4600017 WHERE `id`=952001;
UPDATE `creature_ai_events` SET `condition_id`=4600017 WHERE `id`=952002;
UPDATE `spell_template` SET `effect2`=77, `effectImplicitTargetA2`=38 WHERE `entry`=14250;
