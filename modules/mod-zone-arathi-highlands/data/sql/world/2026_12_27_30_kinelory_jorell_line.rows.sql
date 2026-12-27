-- When Kinelory's fight is with Apothecary Jorell, Jorell also says his line to her (arathi_highlands.cpp
-- npc_kineloryAI::Aggro), besides what his own EventAI says. Idempotent.
DELETE FROM `conditions` WHERE `condition_entry` = 4500015;
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(4500015,1016,2733,0,0,0,2);
DELETE FROM `creature_ai_events` WHERE `id` = 4500077;
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(4500077,2713,4500015,4,0,100,0,0,0,0,0,4500077,0,0,'Kinelory - aggro by Jorell: he says his line');
DELETE FROM `creature_ai_scripts` WHERE `id` = 4500077;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(4500077,0,0,0,0,0,0,0,0,0,0,2,896,0,0,0,0,0,0,0,0,'Kinelory - Jorell: text 896');
