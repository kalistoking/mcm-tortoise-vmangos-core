-- Rows of the race car controller (50529, 50531) and the landing site greeting (50537). Safe to run twice.
UPDATE `creature_template` SET `script_name` = '' WHERE `entry` IN (50529, 50531) AND `script_name` = 'npc_car_controller';
UPDATE `creature_template` SET `script_name` = '' WHERE `entry` = 50537 AND `script_name` = 'npc_landing_site';
UPDATE `creature_template` SET `ai_name` = 'EventAI' WHERE `entry` IN (50529, 50531, 50537) AND `ai_name` = '';

DELETE FROM `broadcast_text` WHERE `entry` IN (5503950, 5503951);
INSERT INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
(5503950,'Ugh, another one… Welcome to tha Mirage Raceway, $N!',NULL,0,0,0,0,0,0,0,0,0),
(5503951,'Ya go ahead and talk to Jizzle Grikbot or Gregor Fizzwuzz ta git ya on track in all manner of meanings.',NULL,4,0,0,0,0,0,0,0,0);

-- The player's mount display (field 133) is exactly 18510: every bit of 18510 set (2, 4, 8, 64, 2048, 16384), no
-- other bit (8370097), and no aura 130. Flags 2: the player, not the creature, is asked; 1: reversed.
DELETE FROM `conditions` WHERE `condition_entry` BETWEEN 5503950 AND 5503960;
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5503950,31,133,2,0,0,2),
(5503951,31,133,4,0,0,2),
(5503952,31,133,8,0,0,2),
(5503953,31,133,64,0,0,2),
(5503954,31,133,2048,0,0,2),
(5503955,31,133,16384,0,0,2),
(5503956,31,133,8370097,0,0,3),
(5503957,1,130,-1,0,0,1),
(5503958,-1,5503950,5503951,5503952,5503953,0),
(5503959,-1,5503954,5503955,5503956,5503957,0),
(5503960,-1,5503958,5503959,0,0,0);

-- A player within 200 yd, line of sight not asked (param1 1280: any reaction, 0x100 no LoS, 0x400 players only),
-- every time he is noticed moving.
DELETE FROM `creature_ai_events` WHERE `id` IN (5052901, 5053101, 5053701);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(5053701,50537,5503960,10,0,100,1,1280,200,0,0,5053701,0,0,'Mirage Raceway - greet a flying machine'),
(5052901,50529,0,4,0,100,0,0,0,0,0,5052901,0,0,'Mirage Raceway - car controller never swings'),
(5053101,50531,0,4,0,100,0,0,0,0,0,5052901,0,0,'Mirage Raceway - car controller never swings');

DELETE FROM `creature_ai_scripts` WHERE `id` IN (5052901, 5053701);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5053701,0,0,0,0,0,0,0,0,0,0,0,5503950,0,0,0,0,0,0,0,0,'Mirage Raceway - the landing site say'),
(5053701,0,1,0,0,0,0,0,0,0,0,0,5503951,0,0,0,0,0,0,0,0,'Mirage Raceway - the landing site whisper'),
(5053701,0,2,1,66,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mirage Raceway - the salute'),
(5052901,0,0,42,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mirage Raceway - melee off');
