-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
DELETE FROM `creature_ai_scripts` WHERE `id`=9026101;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(9026101,0,0,28,7,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Faulk - lies down'),
(9026101,0,1,2,143,32,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Faulk - dynamic flags: dead'),
(9026101,0,2,112,0,3,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Faulk - no aggro by sight'),
(9026101,0,3,42,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Faulk - no melee'),
(9026101,0,4,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Faulk - phase 0 again');
DELETE FROM `creature_ai_scripts` WHERE `id`=9026103;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(9026103,0,0,28,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Faulk - stands up'),
(9026103,0,1,2,143,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Faulk - dynamic flags cleared'),
(9026103,0,2,0,0,0,0,0,0,0,0,0,9026901,0,0,0,0,0,0,0,0,'Faulk - says thanks to the caster'),
(9026103,0,3,44,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Faulk - phase 1'),
(9026103,0,4,112,0,3,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Faulk - no aggro by sight'),
(9026103,0,5,42,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Faulk - no melee');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (9026107);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(9026107,0,0,42,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Faulk - no melee again after a fight');
DELETE FROM `creature_ai_events` WHERE `id` IN (9026107);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(9026107,6177,0,30,0,100,0,0,0,0,0,9026107,0,0,'Narm Faulk - out of combat: no melee again');
