-- Piznik never strikes back while his event runs (npc_piznikAI::AttackStart returns while InEvent). The core turns melee
-- and combat movement back on at every combat stop, so the end of a wave would undo what the quest's start script set.
-- This rule turns both off again. Runs after the base values and again without harm.
DELETE FROM `creature_ai_events` WHERE `id` IN (4276017);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(4276017,4276,4276001,30,0,100,0,0,0,0,0,4276017,0,0,'Piznik - combat stop in the event: still no melee and no chase');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (4276017);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(4276017,0,0,42,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'he does not fight back'),
(4276017,0,1,43,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'and does not run at them');
