-- Lazy Peon: the credit of a whack is decided at the hit, as in durotar.cpp (peon_wake_up). As a spell script it ran at
-- the next script pass and was lost when the sleep aura ran out in between (every 120 s), with the peon woken all the same.
-- The event has no phase mask: the C++ credits every whack while the aura is on, also in the 3 s before it wakes. Idempotent.
DELETE FROM `creature_ai_events` WHERE `id` = 1400006;
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(1400006,10556,9420004,8,0,100,1,19938,127,0,0,1400006,0,0,'Lazy Peon - whacked while the sleep aura is on: the kill credit');
DELETE FROM `creature_ai_scripts` WHERE `id` = 1400006;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1400006,0,0,8,10556,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Lazy Peon - kill credit for the whacking player');
DELETE FROM `spell_scripts` WHERE `id` = 19938;
