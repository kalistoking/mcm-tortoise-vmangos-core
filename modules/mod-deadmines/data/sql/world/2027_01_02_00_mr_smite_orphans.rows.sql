-- Mr. Smite: the rows repoint or delete events 64601-64606, so the scripts of the same numbers are unused.
-- Runs after the base values file, and again without harm.
DELETE FROM `creature_ai_scripts` WHERE `id` IN (64601,64602,64603,64604,64605,64606);
