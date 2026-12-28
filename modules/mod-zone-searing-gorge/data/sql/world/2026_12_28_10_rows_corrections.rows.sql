-- Obsidion's Ground Smash 12734 every 8 s on his victim, as the C++ casts it. His spell list 84000 is read only every 1.2 s
-- or later, so its 8 s repeat came out as 9.2-9.4 s, and it cast on himself. The cast becomes TIMER_IN_COMBAT event 5100045
-- and the list leaves him. Runs after the base values and again without harm.
DELETE FROM `creature_ai_events` WHERE `id` IN (5100045);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(5100045,8400,0,0,0,100,1,8000,8000,8000,8000,5100045,0,0,'Obsidion - in combat: Ground Smash every 8 s');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (5100045);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5100045,0,0,15,12734,0,0,0,0,0,1,8,0,0,0,0,0,0,0,0,0,'Obsidion - Cast Ground Smash');
UPDATE `creature_template` SET `spell_list_id` = 0 WHERE `entry` = 8400 AND `spell_list_id` = 84000;
