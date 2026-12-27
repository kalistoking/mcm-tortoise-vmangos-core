-- Arei's closing lines come at Tortoise's times (felwood.cpp Dialogue): 4, 7, 14 and 19 s after the last treant dies
-- (the steps were stored at 4, 4, 11 and 16 s). Idempotent.
UPDATE `generic_scripts` SET `delay` = 19000 WHERE `id` = 5500438 AND `delay` = 16000;
UPDATE `generic_scripts` SET `delay` = 14000 WHERE `id` = 5500438 AND `delay` = 11000;
UPDATE `generic_scripts` SET `delay` = 7000 WHERE `id` = 5500438 AND `delay` = 4000 AND `command` = 0 AND `dataint` = 5500496;
-- the guards of the new step: dead or gone, or respawned, ends the dialogue
DELETE FROM `generic_scripts` WHERE `id` = 5500438 AND `delay` = 7000 AND `command` = 32;
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5500438,7000,0,32,1000,0,1,0,0,0,0,16912,0,0,0,0,0,0,0,0,0,'Arei - dead or gone: the dialogue is over, a dead unit has no AI update'),
(5500438,7000,1,32,14871,0,0,0,0,0,0,16912,0,0,0,0,0,0,0,0,0,'Arei - a quest giver again: respawned, the dialogue is off');
