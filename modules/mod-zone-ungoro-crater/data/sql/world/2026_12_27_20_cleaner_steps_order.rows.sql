-- The Seductress calls The Cleaner: her EventAI runs its step inside her own update, so script 5500841 was queued before
-- the map's script pass. That pass runs the millisecond steps first: with 1 ms or more gone by then, she and the Devourer
-- were hidden and despawned before the steps in seconds summoned The Cleaner (ungoro_crater.cpp:644 summons first).
-- The two EventAI steps that start the script are now queued for the script pass (data_flags 4096 + 512), so 5500841 starts
-- from inside it and its steps in seconds run there first. Safe to run twice; runs after the files before this one.
UPDATE `creature_ai_scripts` SET `data_flags` = `data_flags` | 4608 WHERE `id` IN (5500881,5500882) AND `command` = 39 AND `datalong` = 5500841;
