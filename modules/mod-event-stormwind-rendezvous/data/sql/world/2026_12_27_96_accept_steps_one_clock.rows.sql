-- Quest 6403, Windsor's accept: its first steps were counted in seconds and the next ones in milliseconds (data_flags 512).
-- A map update runs the millisecond steps first, so "start the escort" ran before "end the escort left from before": every
-- accept ended its own escort (scripted map event 5503001). Without it the gate guards could not join, guards saluted
-- again and again, and Windsor never offered the word that starts the keep scene. The two stop steps came too late as well.
-- All steps are now in milliseconds, so they run in their order. The escort starts 3 s after the accept: an event that was
-- just ended stays registered until the map's next one-second event check, and a start before that is refused. Nothing
-- reads the event before the gate guards arrive at 10 s. Safe to run twice; runs after the files before this one.
UPDATE `quest_start_scripts` SET `data_flags` = `data_flags` | 512 WHERE `id` IN (6403,5503003) AND `delay` = 0;
UPDATE `quest_start_scripts` SET `delay` = 3000 WHERE `id` IN (6403,5503003) AND `delay` = 1 AND `command` = 61 AND `datalong` = 5503001 AND `data_flags` & 512;
