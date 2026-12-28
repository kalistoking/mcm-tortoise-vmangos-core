-- Steam Tonk (15328), Tonk Mine (15368) and Tonk Mortar (16121) as rows, as npc_steam_tonk, npc_tonk_mine and
-- npc_tonk_mortar run them in C++. Their waits are timers while alive (type 38, counted on every update, in
-- and out of a fight), armed at the spawn. Condition 230121 keeps the rows off while the C++ script is loaded.
-- Needs mod-tortoise-db-scripts (condition types 1016, 1062 and 1079; commands 114 and 115). Safe to run twice.
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(230121,1062,0,0,0,0,3),
(409407,1071,0,1,0,0,2);

REPLACE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5504070,1079,0,0,0,0,3),
(5504071,-1,230121,5504070,0,0,0),
(5504072,1016,15328,0,0,0,2),
(5504074,-1,5504072,409407,230121,0,0);

UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (15328,15368,16121) AND `ai_name`='';

DELETE FROM `creature_ai_events` WHERE `id` BETWEEN 5504041 AND 5504048;
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(5504046,15328,230121,11,0,100,0,0,0,0,0,5504046,0,0,'Steam Tonk: at the spawn - the three seconds start, no fighting of its own'),
(5504041,15328,5504071,38,0,100,128,0,0,0,0,5504041,0,0,'Steam Tonk: dies three seconds after the spawn if nobody drives it'),
(5504047,16121,230121,11,0,100,0,0,0,0,0,5504047,0,0,'Tonk Mortar: at the spawn - both waits start'),
(5504042,16121,230121,38,0,100,128,0,0,0,0,5504042,0,0,'Tonk Mortar: explodes after one and a half seconds'),
(5504043,16121,230121,38,0,100,128,0,0,0,0,5504043,0,0,'Tonk Mortar: second explosion and gone at 6.5 seconds'),
(5504048,15368,230121,11,0,100,0,0,0,0,0,5504048,0,0,'Tonk Mine: at the spawn - the arming wait starts'),
(5504044,15368,230121,38,0,100,128,0,0,0,0,5504044,0,0,'Tonk Mine: armed after three seconds'),
(5504045,15368,5504074,10,0,100,0,256,2,0,0,5504045,0,0,'Tonk Mine: armed and a Steam Tonk within two yards');

DELETE FROM `creature_ai_scripts` WHERE `id` BETWEEN 5504041 AND 5504048;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5504046,0,0,42,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Steam Tonk: no melee'),
(5504046,0,1,43,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Steam Tonk: no chase'),
(5504046,0,2,115,5504041,3000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Steam Tonk: the three seconds'),
(5504041,0,0,48,100,1,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Steam Tonk: dies when nobody drives it'),
(5504047,0,0,42,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Tonk Mortar: no melee'),
(5504047,0,1,115,5504042,1500,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Tonk Mortar: the first explosion in 1.5 s'),
(5504047,0,2,115,5504043,6500,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Tonk Mortar: the second in 6.5 s'),
(5504042,0,0,15,27745,2,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Tonk Mortar: the explosion on itself'),
(5504043,0,0,15,27745,2,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Tonk Mortar: the second explosion on itself'),
(5504043,0,1,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Tonk Mortar: gone with the second explosion'),
(5504048,0,0,42,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Tonk Mine: no melee'),
(5504048,0,1,115,5504044,3000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Tonk Mine: the arming wait'),
(5504044,0,0,114,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Tonk Mine: armed'),
(5504045,0,0,15,25099,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Tonk Mine: the detonation on the Steam Tonk'),
(5504045,0,1,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Tonk Mine: gone with the detonation');
