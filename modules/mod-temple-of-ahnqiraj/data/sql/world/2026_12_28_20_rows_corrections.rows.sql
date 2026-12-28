-- boss_skeram.cpp CancelFulfillment: an image frees only the player it fulfilled, not every fulfilled player in range.
-- The killing blow (event 37) still has the remembered unit; the death event runs after it is cleared.
DELETE FROM `creature_ai_scripts` WHERE `id`=1526339 AND `command`=68;
DELETE FROM `creature_ai_events` WHERE `id`=1526344;
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(1526344,15263,531051,37,0,100,0,0,0,0,0,1526344,0,0,'The Prophet Skeram - an image dying: the player it fulfilled freed');
DELETE FROM `creature_ai_scripts` WHERE `id`=1526344;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1526344,0,0,14,785,0,0,0,0,0,131,18,0,0,0,0,0,0,0,0,0,'Skeram image - its own fulfilled player freed (785)'),
(1526344,0,1,14,2313,0,0,0,0,0,131,18,0,0,0,0,0,0,0,0,0,'Skeram image - its own fulfilled player freed (2313)'),
(1526344,0,2,14,26525,0,0,0,0,0,131,18,0,0,0,0,0,0,0,0,0,'Skeram image - its own fulfilled player freed (26525)');
