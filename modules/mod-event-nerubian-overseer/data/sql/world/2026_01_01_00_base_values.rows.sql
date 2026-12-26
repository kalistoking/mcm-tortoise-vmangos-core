-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
DELETE FROM `creature_ai_events` WHERE `id`=1618401;
DELETE FROM `creature_ai_scripts` WHERE `id`=1618401;
