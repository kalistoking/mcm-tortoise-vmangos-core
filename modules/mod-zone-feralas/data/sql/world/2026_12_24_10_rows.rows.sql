-- Rows of this module: what stands in for its C++ where the module's C++ switch is off (the installer applies
-- *.rows.sql only there). Idempotent.
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('777439','Don\'t forget to get my bell out of the chest here. And remember, if do happen to wander off, just ring it and I\'ll find you again.','Don\'t forget to get my bell out of the chest here. And remember, if do happen to wander off, just ring it and I\'ll find you again.','0','0','0','1','0','0','0','0','0');
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('777440','Are we taking the scenic route?','Are we taking the scenic route?','0','0','0','0','0','0','0','0','0');
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('777441','Oh, what a beautiful flower over there...','Oh, what a beautiful flower over there...','0','0','0','0','0','0','0','0','0');
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('777442','Are you sure this is the right way? Maybe we should go this way instead...','Are you sure this is the right way? Maybe we should go this way instead...','0','0','0','0','0','0','0','0','0');
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('777443','Hmmm, I wonder what\'s over this way?','Hmmm, I wonder what\'s over this way?','0','0','0','0','0','0','0','0','0');
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('777444','This is quite an adventure!','This is quite an adventure!','0','0','0','0','0','0','0','0','0');
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('777445','Oh, I wandered off again. I\'m sorry.','Oh, I wandered off again. I\'m sorry.','0','0','0','0','0','0','0','0','0');
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('777446','The bell again, such a sweet sound.','The bell again, such a sweet sound.','0','0','0','0','0','0','0','0','0');
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('777447','%s begins to wander off.','%s begins to wander off.','2','0','0','0','0','0','0','0','0');
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('777450','Leaf him alone Mushgog!','Leaf him alone Mushgog!','1','0','0','0','0','0','0','0','0');
DELETE FROM `creature_ai_events` WHERE `id`='1144701';
DELETE FROM `creature_ai_events` WHERE `id`='1144702';
DELETE FROM `creature_ai_events` WHERE `id`='1144703';
DELETE FROM `creature_ai_events` WHERE `id`='1144704';
DELETE FROM `creature_ai_events` WHERE `id`='1144705';
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1144711','11447','0','0','0','100','9','6000','6000','7500','12000','1144711','0','0','Mushgog - Spore Cloud: 6-6 s, then every 7.5-12 s once a cast lands (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1144712','11447','0','0','0','100','9','2000','2000','8000','12000','1144712','0','0','Mushgog - Entangling Roots: 2-2 s, then every 8-12 s once a cast lands (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1144713','11447','0','0','0','100','9','3500','3500','5000','9000','1144713','0','0','Mushgog - Thorn Volley: 3.5-3.5 s, then every 5-9 s once a cast lands (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1144714','11447','0','2','0','100','8','19','0','0','0','1144714','0','0','Mushgog - below 20 %: Enrage, once per reset; a refused cast is asked again next tick (trt B307, FE1 fe-rows-3)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1144715','11447','0','0','268435454','100','9','1000','1000','1000','1000','1144715','0','0','Mushgog - every second in phase 0 (a pick on the floor: again next tick): a random attacker on the stands is brought to him (trt B307, FE1)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1144716','11447','0','0','268435453','100','1','5000','10000','5000','10000','1144716','0','0','Mushgog - 5-10 s in phase 1: the invocation may come again (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1144717','11447','0','4','0','100','0','0','0','0','0','1144717','0','0','Mushgog - the pull: Griniblix yells (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1144718','11447','0','7','0','100','0','0','0','0','0','1144718','0','0','Mushgog - reset: phase 0 (the AI keeps its phase through an evade) (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1144719','11447','0','6','0','100','0','0','0','0','0','1144719','0','0','Mushgog - dies: 1 in 6 a Black Lotus (trt B307)');
DELETE FROM `creature_ai_events` WHERE `id`='1149701';
DELETE FROM `creature_ai_events` WHERE `id`='1149702';
DELETE FROM `creature_ai_events` WHERE `id`='1149703';
DELETE FROM `creature_ai_events` WHERE `id`='1149704';
DELETE FROM `creature_ai_events` WHERE `id`='1149705';
DELETE FROM `creature_ai_events` WHERE `id`='1149706';
DELETE FROM `creature_ai_events` WHERE `id`='1149707';
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1149711','11497','0','0','0','100','9','5000','5000','6000','6000','1149711','0','0','The Razza - Poison Bolt: 5-5 s, then every 6-6 s once a cast lands (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1149712','11497','0','0','0','100','9','9000','9000','4000','7000','1149712','0','0','The Razza - Chain Lightning: 9-9 s, then every 4-7 s once a cast lands (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1149713','11497','0','0','268435454','100','9','1000','1000','1000','1000','1149713','0','0','The Razza - every second in phase 0 (a pick on the floor: again next tick): a random attacker on the stands is brought to him (trt B307, FE1)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1149714','11497','0','0','268435453','100','1','5000','10000','5000','10000','1149714','0','0','The Razza - 5-10 s in phase 1: the invocation may come again (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1149715','11497','0','4','0','100','0','0','0','0','0','1149715','0','0','The Razza - the pull: Griniblix yells (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1149716','11497','0','7','0','100','0','0','0','0','0','1149716','0','0','The Razza - reset: phase 0 (the AI keeps its phase through an evade) (trt B307)');
DELETE FROM `creature_ai_events` WHERE `id`='1149801';
DELETE FROM `creature_ai_events` WHERE `id`='1149802';
DELETE FROM `creature_ai_events` WHERE `id`='1149803';
DELETE FROM `creature_ai_events` WHERE `id`='1149804';
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1149811','11498','0','0','0','100','9','7000','10000','7000','10000','1149811','0','0','Skarr the Unbreakable - Cleave: 7-10 s, then every 7-10 s once a cast lands (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1149812','11498','0','0','0','100','9','8000','12000','9000','15000','1149812','0','0','Skarr the Unbreakable - Mortal Strike: 8-12 s, then every 9-15 s once a cast lands (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1149813','11498','0','0','0','100','9','5000','7000','10000','13000','1149813','0','0','Skarr the Unbreakable - Knockdown 11428: 5-7 s, then every 10-13 s once a cast lands (fe:495, fe:517, fe:557-563; FE2 item 1, fe-rows-4)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1149814','11498','0','0','268435454','100','9','1000','1000','1000','1000','1149814','0','0','Skarr the Unbreakable - every second in phase 0 (a pick on the floor: again next tick): a random attacker on the stands is brought to him (trt B307, FE1)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1149815','11498','0','0','268435453','100','1','5000','10000','5000','10000','1149815','0','0','Skarr the Unbreakable - 5-10 s in phase 1: the invocation may come again (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1149816','11498','0','4','0','100','0','0','0','0','0','1149816','0','0','Skarr the Unbreakable - the pull: Griniblix yells (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1149817','11498','0','7','0','100','0','0','0','0','0','1149817','0','0','Skarr the Unbreakable - reset: phase 0 (the AI keeps its phase through an evade) (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('777402','7774','230121','1','268435453','100','1','30000','30000','60000','60000','777402','0','0','Shay - 30 s then every 60 s out of combat while she follows: wanders off (trt B305)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('777403','7774','777438','8','268435449','100','1','11402','127','0','0','777403','0','0','Shay - Shay\'s Bell from a player: runs, follows the leader again, a line, the wander 60 s off (trt B305, FE1)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('777404','7774','230121','1','268435449','100','1','1000','1000','1000','1000','777404','0','0','Shay - every second while she follows: Rockbiter within 20 yd (trt B305)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('795611','7956','0','4','0','100','0','0','0','0','0','795611','0','0','Kindal - the fight starts: one of four lines to the victim (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('795612','7956','0','11','0','100','1','0','0','0','0','795612','0','0','Kindal - spawns: her next death is back in 10 s (SetRespawnTime(10)) (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('795613','7956','0','38','268435453','100','136','0','0','0','0','795613','0','0','Kindal - the sixth sprite dead, out of combat: gone, back at her respawn (trt FE1)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('799711','7997','0','29','268435453','100','1','9','1','0','0','799711','0','0','Captured Sprite Darter - at start point 2 (pair 0): on to end point 3 (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('799712','7997','0','29','268435451','100','1','9','1','0','0','799712','0','0','Captured Sprite Darter - at start point 2 (pair 1): on to end point 4 (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('799713','7997','0','29','268435447','100','1','9','1','0','0','799713','0','0','Captured Sprite Darter - at start point 2 (pair 2): on to end point 5 (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('799714','7997','0','29','268435439','100','1','9','1','0','0','799714','0','0','Captured Sprite Darter - at start point 0 (pair 3): on to end point 6 (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('799715','7997','0','29','268435423','100','1','9','1','0','0','799715','0','0','Captured Sprite Darter - at start point 0 (pair 4): on to end point 7 (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('799716','7997','0','29','268435391','100','1','9','1','0','0','799716','0','0','Captured Sprite Darter - at start point 0 (pair 5): on to end point 8 (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('799717','7997','0','29','268435327','100','1','9','1','0','0','799717','0','0','Captured Sprite Darter - at start point 1 (pair 6): on to end point 6 (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('799718','7997','0','29','268435199','100','1','9','1','0','0','799718','0','0','Captured Sprite Darter - at start point 1 (pair 7): on to end point 7 (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('799719','7997','0','29','268434943','100','1','9','1','0','0','799719','0','0','Captured Sprite Darter - at start point 1 (pair 8): on to end point 8 (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('799720','7997','0','29','268434431','100','1','9','1','0','0','799720','0','0','Captured Sprite Darter - at start point 1 (pair 9): on to end point 9 (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('799721','7997','0','29','268433407','100','1','9','1','0','0','799721','0','0','Captured Sprite Darter - at start point 1 (pair 10): on to end point 10 (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('799722','7997','0','29','268431359','100','1','9','2','0','0','799722','0','0','Captured Sprite Darter - at end point 3: saved (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('799723','7997','0','7','268435453','100','0','0','0','0','0','799723','0','0','Captured Sprite Darter - evade in phase 1: back to point 2 (pair 0) (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('799724','7997','0','7','268431359','100','0','0','0','0','0','799724','0','0','Captured Sprite Darter - evade in phase 12: back to point 3 (pair 0) (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('799725','7997','0','7','268435451','100','0','0','0','0','0','799725','0','0','Captured Sprite Darter - evade in phase 2: back to point 2 (pair 1) (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('799726','7997','0','7','268427263','100','0','0','0','0','0','799726','0','0','Captured Sprite Darter - evade in phase 13: back to point 4 (pair 1) (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('799727','7997','0','7','268435447','100','0','0','0','0','0','799727','0','0','Captured Sprite Darter - evade in phase 3: back to point 2 (pair 2) (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('799728','7997','0','7','268419071','100','0','0','0','0','0','799728','0','0','Captured Sprite Darter - evade in phase 14: back to point 5 (pair 2) (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('799729','7997','0','7','268435439','100','0','0','0','0','0','799729','0','0','Captured Sprite Darter - evade in phase 4: back to point 0 (pair 3) (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('799730','7997','0','7','268402687','100','0','0','0','0','0','799730','0','0','Captured Sprite Darter - evade in phase 15: back to point 6 (pair 3) (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('799731','7997','0','7','268435423','100','0','0','0','0','0','799731','0','0','Captured Sprite Darter - evade in phase 5: back to point 0 (pair 4) (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('799732','7997','0','7','268369919','100','0','0','0','0','0','799732','0','0','Captured Sprite Darter - evade in phase 16: back to point 7 (pair 4) (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('799733','7997','0','7','268435391','100','0','0','0','0','0','799733','0','0','Captured Sprite Darter - evade in phase 6: back to point 0 (pair 5) (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('799734','7997','0','7','268304383','100','0','0','0','0','0','799734','0','0','Captured Sprite Darter - evade in phase 17: back to point 8 (pair 5) (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('799735','7997','0','7','268435327','100','0','0','0','0','0','799735','0','0','Captured Sprite Darter - evade in phase 7: back to point 1 (pair 6) (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('799736','7997','0','7','268173311','100','0','0','0','0','0','799736','0','0','Captured Sprite Darter - evade in phase 18: back to point 6 (pair 6) (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('799737','7997','0','7','268435199','100','0','0','0','0','0','799737','0','0','Captured Sprite Darter - evade in phase 8: back to point 1 (pair 7) (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('799738','7997','0','7','267911167','100','0','0','0','0','0','799738','0','0','Captured Sprite Darter - evade in phase 19: back to point 7 (pair 7) (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('799739','7997','0','7','268434943','100','0','0','0','0','0','799739','0','0','Captured Sprite Darter - evade in phase 9: back to point 1 (pair 8) (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('799740','7997','0','7','267386879','100','0','0','0','0','0','799740','0','0','Captured Sprite Darter - evade in phase 20: back to point 8 (pair 8) (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('799741','7997','0','7','268434431','100','0','0','0','0','0','799741','0','0','Captured Sprite Darter - evade in phase 10: back to point 1 (pair 9) (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('799742','7997','0','7','266338303','100','0','0','0','0','0','799742','0','0','Captured Sprite Darter - evade in phase 21: back to point 9 (pair 9) (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('799743','7997','0','7','268433407','100','0','0','0','0','0','799743','0','0','Captured Sprite Darter - evade in phase 11: back to point 1 (pair 10) (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('799744','7997','0','7','264241151','100','0','0','0','0','0','799744','0','0','Captured Sprite Darter - evade in phase 22: back to point 10 (pair 10) (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('799745','7997','0','0','0','100','9','3000','6000','7000','10000','799745','0','0','Captured Sprite Darter - Mana Burn on a mana victim: 3-6 s, then every 7-10 s once a cast lands (trt B307, FE1)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('799746','7997','0','6','0','100','0','0','0','0','0','799746','0','0','Captured Sprite Darter - dies: one more lost (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('799747','7997','0','29','268427263','100','1','9','2','0','0','799747','0','0','Captured Sprite Darter - at end point 4: saved (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('799748','7997','0','29','268419071','100','1','9','2','0','0','799748','0','0','Captured Sprite Darter - at end point 5: saved (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('799749','7997','0','29','268140543','100','1','9','2','0','0','799749','0','0','Captured Sprite Darter - at end point 6: saved (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('799750','7997','0','29','267845631','100','1','9','2','0','0','799750','0','0','Captured Sprite Darter - at end point 7: saved (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('799751','7997','0','29','267255807','100','1','9','2','0','0','799751','0','0','Captured Sprite Darter - at end point 8: saved (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('799752','7997','0','29','266338303','100','1','9','2','0','0','799752','0','0','Captured Sprite Darter - at end point 9: saved (trt B307)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('799753','7997','0','29','264241151','100','1','9','2','0','0','799753','0','0','Captured Sprite Darter - at end point 10: saved (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1144701';
DELETE FROM `creature_ai_scripts` WHERE `id`='1144702';
DELETE FROM `creature_ai_scripts` WHERE `id`='1144703';
DELETE FROM `creature_ai_scripts` WHERE `id`='1144704';
DELETE FROM `creature_ai_scripts` WHERE `id`='1144705';
DELETE FROM `creature_ai_scripts` WHERE `id`='1144711';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1144711','0','0','15','22948','0','0','0','0','0','4','24','0','0','0','0','0','0','0','0','0','Mushgog - Spore Cloud (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1144712';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1144712','0','0','15','12747','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Mushgog - Entangling Roots (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1144713';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1144713','0','0','15','21748','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Mushgog - Thorn Volley (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1144714';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1144714','0','0','15','8599','0','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','Mushgog - Enrage (8599) on himself; refused (spell in progress), the step fails and the rule is asked again (trt B307, FE1 fe-rows-3)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1144715';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1144715','0','2','6','1','14','1','1','0','0','131','18','0','0','0','0','0','0','5','0','777452','the remembered attacker to the boss, 5 yd up, its own facing (fe:392) (trt FE1)'),
('1144715','0','1','15','25681','8192','0','0','0','0','131','24','0','0','0','0','0','0','0','0','0','the spell-go 25681 from the boss to it, nothing cast (SendSpellGo, fe:391, D10) (trt FE1)'),
('1144715','0','0','107','0','0','0','0','0','0','4','24','0','0','0','0','0','0','0','0','777476','a random attacker above z 142 remembered (slot 0); on the floor: the action stops, asked again next tick (fe:383-389, D9) (trt FE1)'),
('1144715','0','3','44','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','phase 1: the 5-10 s of quiet (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1144716';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1144716','0','0','44','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','phase 0 (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1144717';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1144717','0','0','0','1','0','0','0','14395','1800','10','18','777450','0','0','0','0','0','0','0','1000','Griniblix the Spectator yells (alive only) (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1144718';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1144718','0','0','44','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','phase 0 (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1144719';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1144719','0','0','39','777481','0','0','0','0','0','0','0','49','0','0','0','0','0','0','0','0','one in two (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1149701';
DELETE FROM `creature_ai_scripts` WHERE `id`='1149702';
DELETE FROM `creature_ai_scripts` WHERE `id`='1149703';
DELETE FROM `creature_ai_scripts` WHERE `id`='1149704';
DELETE FROM `creature_ai_scripts` WHERE `id`='1149705';
DELETE FROM `creature_ai_scripts` WHERE `id`='1149706';
DELETE FROM `creature_ai_scripts` WHERE `id`='1149707';
DELETE FROM `creature_ai_scripts` WHERE `id`='1149711';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1149711','0','0','15','22937','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','The Razza - Poison Bolt (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1149712';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1149712','0','0','15','16033','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','The Razza - Chain Lightning (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1149713';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1149713','0','2','6','1','14','1','1','0','0','131','18','0','0','0','0','0','0','5','0','777452','the remembered attacker to the boss, 5 yd up, its own facing (fe:392) (trt FE1)'),
('1149713','0','1','15','25681','8192','0','0','0','0','131','24','0','0','0','0','0','0','0','0','0','the spell-go 25681 from the boss to it, nothing cast (SendSpellGo, fe:391, D10) (trt FE1)'),
('1149713','0','0','107','0','0','0','0','0','0','4','24','0','0','0','0','0','0','0','0','777476','a random attacker above z 142 remembered (slot 0); on the floor: the action stops, asked again next tick (fe:383-389, D9) (trt FE1)'),
('1149713','0','3','44','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','phase 1: the 5-10 s of quiet (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1149714';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1149714','0','0','44','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','phase 0 (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1149715';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1149715','0','0','0','1','0','0','0','14395','1800','10','18','9504','0','0','0','0','0','0','0','1000','Griniblix the Spectator yells (alive only) (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1149716';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1149716','0','0','44','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','phase 0 (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1149801';
DELETE FROM `creature_ai_scripts` WHERE `id`='1149802';
DELETE FROM `creature_ai_scripts` WHERE `id`='1149803';
DELETE FROM `creature_ai_scripts` WHERE `id`='1149804';
DELETE FROM `creature_ai_scripts` WHERE `id`='1149811';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1149811','0','0','15','15496','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Skarr the Unbreakable - Cleave (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1149812';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1149812','0','0','15','15708','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Skarr the Unbreakable - Mortal Strike (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1149813';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1149813','0','0','15','11428','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Skarr the Unbreakable - Knockdown (11428) on the victim (FE2 item 1, fe-rows-4)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1149814';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1149814','0','2','6','1','14','1','1','0','0','131','18','0','0','0','0','0','0','5','0','777452','the remembered attacker to the boss, 5 yd up, its own facing (fe:392) (trt FE1)'),
('1149814','0','1','15','25681','8192','0','0','0','0','131','24','0','0','0','0','0','0','0','0','0','the spell-go 25681 from the boss to it, nothing cast (SendSpellGo, fe:391, D10) (trt FE1)'),
('1149814','0','0','107','0','0','0','0','0','0','4','24','0','0','0','0','0','0','0','0','777476','a random attacker above z 142 remembered (slot 0); on the floor: the action stops, asked again next tick (fe:383-389, D9) (trt FE1)'),
('1149814','0','3','44','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','phase 1: the 5-10 s of quiet (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1149815';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1149815','0','0','44','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','phase 0 (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1149816';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1149816','0','0','0','1','0','0','0','14395','1800','10','18','9507','0','0','0','0','0','0','0','1000','Griniblix the Spectator yells (alive only) (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1149817';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1149817','0','0','44','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','phase 0 (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='777402';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('777402','0','5','39','777421','777422','777423','777424','0','0','0','0','25','25','25','25','0','0','0','0','0','one of four distances, 25-40 yd cut in four (trt B305)'),
('777402','0','4','20','0','0','0','1','0','0','0','0','0','0','0','0','0','0','0','0','0','stops following (the motion master cleared) (trt B305)'),
('777402','0','3','25','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','walks (trt B305)'),
('777402','0','2','0','0','0','0','0','0','0','0','0','777440','777441','777442','777443','0','0','0','0','0','Shay - one of four wander lines (trt B305)'),
('777402','0','1','0','2','0','0','0','0','0','0','0','777447','0','0','0','0','0','0','0','0','Shay - "%s begins to wander off." (trt B305)'),
('777402','0','0','44','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','phase 2: wandering (trt B305)');
DELETE FROM `creature_ai_scripts` WHERE `id`='777403';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('777403','0','2','0','0','0','0','0','0','0','0','0','777444','777445','777446','0','0','0','0','0','0','Shay - one of three lines for the bell (trt B305)'),
('777403','0','3','44','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','phase 1: following (the wander timer runs again) (trt B305)'),
('777403','0','4','115','777402','60000','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','the wander 60 s from now, as the recall line sets it (fe:147-148, D3) (trt FE1)'),
('777403','0','0','25','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','runs (trt B305)'),
('777403','0','1','20','15','0','0','0','777401','0','23','16','0','0','0','0','5','0','0','1.5707963705062866','0','follows the escort\'s leader again at 5 yd (map event 777401\'s target; fe:180-185, D6) (trt FE1)');
DELETE FROM `creature_ai_scripts` WHERE `id`='777404';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('777404','0','0','39','777420','0','0','0','7765','20','10','16','100','0','0','0','0','0','0','0','0','the nearest Rockbiter within 20 yd (none: nothing) (trt B305)');
DELETE FROM `creature_ai_scripts` WHERE `id`='795611';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('795611','0','0','0','0','0','0','0','0','0','0','0','4122','4123','4124','4125','0','0','0','0','0','Kindal - one of 4122-4125 to the one the fight starts with: the aggro invoker, the C++ EnterCombat pVictim (trt B307, FE1)');
DELETE FROM `creature_ai_scripts` WHERE `id`='795612';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('795612','0','0','100','10','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','respawn in 10 s (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='795613';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('795613','0','0','44','0','0','0','0','0','0','0','12','0','0','0','0','0','0','0','0','117','in combat: the action stops, asked again next update; else phase 0 (trt FE1)'),
('795613','0','1','18','0','30','0','0','0','0','0','16','0','0','0','0','0','0','0','0','0','gone; back at her respawn (trt FE1)');
DELETE FROM `creature_ai_scripts` WHERE `id`='799711';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('799711','0','2','3','0','0','1','3','0','0','0','0','2','0','0','0','-4563.52001953125','877.1300048828125','61.06999969482422','0','0','runs to end point 3 (point 2, pathfinding) (trt B307)'),
('799711','0','1','44','12','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','phase 12: on the way to end point 3 (trt B307)'),
('799711','0','0','32','777467','0','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','over unless within 5 yd of start point 2 (an evade informs too) (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='799712';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('799712','0','2','3','0','0','1','3','0','0','0','0','2','0','0','0','-4578.419921875','891.02001953125','65.79000091552734','0','0','runs to end point 4 (point 2, pathfinding) (trt B307)'),
('799712','0','1','44','13','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','phase 13: on the way to end point 4 (trt B307)'),
('799712','0','0','32','777467','0','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','over unless within 5 yd of start point 2 (an evade informs too) (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='799713';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('799713','0','2','3','0','0','1','3','0','0','0','0','2','0','0','0','-4592.7099609375','890.6099853515625','69.11000061035156','0','0','runs to end point 5 (point 2, pathfinding) (trt B307)'),
('799713','0','1','44','14','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','phase 14: on the way to end point 5 (trt B307)'),
('799713','0','0','32','777467','0','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','over unless within 5 yd of start point 2 (an evade informs too) (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='799714';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('799714','0','2','3','0','0','1','3','0','0','0','0','2','0','0','0','-4582.4599609375','751.2000122070312','49.650001525878906','0','0','runs to end point 6 (point 2, pathfinding) (trt B307)'),
('799714','0','1','44','15','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','phase 15: on the way to end point 6 (trt B307)'),
('799714','0','0','32','777465','0','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','over unless within 5 yd of start point 0 (an evade informs too) (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='799715';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('799715','0','2','3','0','0','1','3','0','0','0','0','2','0','0','0','-4572.830078125','741.1099853515625','45.689998626708984','0','0','runs to end point 7 (point 2, pathfinding) (trt B307)'),
('799715','0','1','44','16','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','phase 16: on the way to end point 7 (trt B307)'),
('799715','0','0','32','777465','0','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','over unless within 5 yd of start point 0 (an evade informs too) (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='799716';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('799716','0','2','3','0','0','1','3','0','0','0','0','2','0','0','0','-4557.85009765625','730.010009765625','45.56999969482422','0','0','runs to end point 8 (point 2, pathfinding) (trt B307)'),
('799716','0','1','44','17','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','phase 17: on the way to end point 8 (trt B307)'),
('799716','0','0','32','777465','0','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','over unless within 5 yd of start point 0 (an evade informs too) (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='799717';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('799717','0','2','3','0','0','1','3','0','0','0','0','2','0','0','0','-4582.4599609375','751.2000122070312','49.650001525878906','0','0','runs to end point 6 (point 2, pathfinding) (trt B307)'),
('799717','0','1','44','18','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','phase 18: on the way to end point 6 (trt B307)'),
('799717','0','0','32','777466','0','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','over unless within 5 yd of start point 1 (an evade informs too) (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='799718';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('799718','0','2','3','0','0','1','3','0','0','0','0','2','0','0','0','-4572.830078125','741.1099853515625','45.689998626708984','0','0','runs to end point 7 (point 2, pathfinding) (trt B307)'),
('799718','0','1','44','19','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','phase 19: on the way to end point 7 (trt B307)'),
('799718','0','0','32','777466','0','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','over unless within 5 yd of start point 1 (an evade informs too) (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='799719';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('799719','0','2','3','0','0','1','3','0','0','0','0','2','0','0','0','-4557.85009765625','730.010009765625','45.56999969482422','0','0','runs to end point 8 (point 2, pathfinding) (trt B307)'),
('799719','0','1','44','20','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','phase 20: on the way to end point 8 (trt B307)'),
('799719','0','0','32','777466','0','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','over unless within 5 yd of start point 1 (an evade informs too) (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='799720';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('799720','0','2','3','0','0','1','3','0','0','0','0','2','0','0','0','-4529.02001953125','706.9600219726562','60.70000076293945','0','0','runs to end point 9 (point 2, pathfinding) (trt B307)'),
('799720','0','1','44','21','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','phase 21: on the way to end point 9 (trt B307)'),
('799720','0','0','32','777466','0','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','over unless within 5 yd of start point 1 (an evade informs too) (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='799721';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('799721','0','2','3','0','0','1','3','0','0','0','0','2','0','0','0','-4515.8798828125','696.5999755859375','64.37999725341797','0','0','runs to end point 10 (point 2, pathfinding) (trt B307)'),
('799721','0','1','44','22','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','phase 22: on the way to end point 10 (trt B307)'),
('799721','0','0','32','777466','0','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','over unless within 5 yd of start point 1 (an evade informs too) (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='799722';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('799722','0','3','18','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','gone at once (trt B307)'),
('799722','0','2','39','777505','0','0','0','50005','0','11','22','100','0','0','0','0','0','0','0','0','Kindal counts them (her script asks for six) (trt B307)'),
('799722','0','1','65','777500','0','1','1','0','0','0','0','0','0','0','0','0','0','0','0','777454','one more saved (while the escort runs) (trt B307)'),
('799722','0','0','32','777468','0','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','over unless within 5 yd of end point 3 (an evade informs too) (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='799723';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('799723','0','0','3','0','0','1','3','0','0','0','0','1','0','0','0','-4529.43994140625','825.489990234375','60.5099983215332','0','0','runs to point 2 again (point 1, pathfinding) (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='799724';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('799724','0','0','3','0','0','1','3','0','0','0','0','2','0','0','0','-4563.52001953125','877.1300048828125','61.06999969482422','0','0','runs to point 3 again (point 2, pathfinding) (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='799725';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('799725','0','0','3','0','0','1','3','0','0','0','0','1','0','0','0','-4529.43994140625','825.489990234375','60.5099983215332','0','0','runs to point 2 again (point 1, pathfinding) (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='799726';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('799726','0','0','3','0','0','1','3','0','0','0','0','2','0','0','0','-4578.419921875','891.02001953125','65.79000091552734','0','0','runs to point 4 again (point 2, pathfinding) (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='799727';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('799727','0','0','3','0','0','1','3','0','0','0','0','1','0','0','0','-4529.43994140625','825.489990234375','60.5099983215332','0','0','runs to point 2 again (point 1, pathfinding) (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='799728';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('799728','0','0','3','0','0','1','3','0','0','0','0','2','0','0','0','-4592.7099609375','890.6099853515625','69.11000061035156','0','0','runs to point 5 again (point 2, pathfinding) (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='799729';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('799729','0','0','3','0','0','1','3','0','0','0','0','1','0','0','0','-4531.77978515625','807.5','59.91999816894531','0','0','runs to point 0 again (point 1, pathfinding) (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='799730';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('799730','0','0','3','0','0','1','3','0','0','0','0','2','0','0','0','-4582.4599609375','751.2000122070312','49.650001525878906','0','0','runs to point 6 again (point 2, pathfinding) (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='799731';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('799731','0','0','3','0','0','1','3','0','0','0','0','1','0','0','0','-4531.77978515625','807.5','59.91999816894531','0','0','runs to point 0 again (point 1, pathfinding) (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='799732';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('799732','0','0','3','0','0','1','3','0','0','0','0','2','0','0','0','-4572.830078125','741.1099853515625','45.689998626708984','0','0','runs to point 7 again (point 2, pathfinding) (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='799733';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('799733','0','0','3','0','0','1','3','0','0','0','0','1','0','0','0','-4531.77978515625','807.5','59.91999816894531','0','0','runs to point 0 again (point 1, pathfinding) (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='799734';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('799734','0','0','3','0','0','1','3','0','0','0','0','2','0','0','0','-4557.85009765625','730.010009765625','45.56999969482422','0','0','runs to point 8 again (point 2, pathfinding) (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='799735';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('799735','0','0','3','0','0','1','3','0','0','0','0','1','0','0','0','-4513.14013671875','765.4500122070312','60.720001220703125','0','0','runs to point 1 again (point 1, pathfinding) (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='799736';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('799736','0','0','3','0','0','1','3','0','0','0','0','2','0','0','0','-4582.4599609375','751.2000122070312','49.650001525878906','0','0','runs to point 6 again (point 2, pathfinding) (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='799737';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('799737','0','0','3','0','0','1','3','0','0','0','0','1','0','0','0','-4513.14013671875','765.4500122070312','60.720001220703125','0','0','runs to point 1 again (point 1, pathfinding) (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='799738';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('799738','0','0','3','0','0','1','3','0','0','0','0','2','0','0','0','-4572.830078125','741.1099853515625','45.689998626708984','0','0','runs to point 7 again (point 2, pathfinding) (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='799739';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('799739','0','0','3','0','0','1','3','0','0','0','0','1','0','0','0','-4513.14013671875','765.4500122070312','60.720001220703125','0','0','runs to point 1 again (point 1, pathfinding) (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='799740';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('799740','0','0','3','0','0','1','3','0','0','0','0','2','0','0','0','-4557.85009765625','730.010009765625','45.56999969482422','0','0','runs to point 8 again (point 2, pathfinding) (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='799741';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('799741','0','0','3','0','0','1','3','0','0','0','0','1','0','0','0','-4513.14013671875','765.4500122070312','60.720001220703125','0','0','runs to point 1 again (point 1, pathfinding) (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='799742';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('799742','0','0','3','0','0','1','3','0','0','0','0','2','0','0','0','-4529.02001953125','706.9600219726562','60.70000076293945','0','0','runs to point 9 again (point 2, pathfinding) (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='799743';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('799743','0','0','3','0','0','1','3','0','0','0','0','1','0','0','0','-4513.14013671875','765.4500122070312','60.720001220703125','0','0','runs to point 1 again (point 1, pathfinding) (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='799744';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('799744','0','0','3','0','0','1','3','0','0','0','0','2','0','0','0','-4515.8798828125','696.5999755859375','64.37999725341797','0','0','runs to point 10 again (point 2, pathfinding) (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='799745';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('799745','0','0','15','11981','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','469196','Mana Burn (11981) on the victim, if it uses mana (fe:834, D21) (trt FE1)');
DELETE FROM `creature_ai_scripts` WHERE `id`='799746';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('799746','0','0','65','777500','1','1','1','0','0','0','0','0','0','0','0','0','0','0','0','777454','one more dead (while the escort runs) (trt B307)'),
('799746','0','1','39','777506','0','0','0','50005','0','11','22','100','0','0','0','0','0','0','0','0','Kindal counts them (her script asks for six) (trt B307)'),
('799746','0','2','18','10000','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','gone 10 s later (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='799747';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('799747','0','3','18','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','gone at once (trt B307)'),
('799747','0','2','39','777505','0','0','0','50005','0','11','22','100','0','0','0','0','0','0','0','0','Kindal counts them (her script asks for six) (trt B307)'),
('799747','0','1','65','777500','0','1','1','0','0','0','0','0','0','0','0','0','0','0','0','777454','one more saved (while the escort runs) (trt B307)'),
('799747','0','0','32','777469','0','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','over unless within 5 yd of end point 4 (an evade informs too) (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='799748';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('799748','0','3','18','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','gone at once (trt B307)'),
('799748','0','2','39','777505','0','0','0','50005','0','11','22','100','0','0','0','0','0','0','0','0','Kindal counts them (her script asks for six) (trt B307)'),
('799748','0','1','65','777500','0','1','1','0','0','0','0','0','0','0','0','0','0','0','0','777454','one more saved (while the escort runs) (trt B307)'),
('799748','0','0','32','777470','0','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','over unless within 5 yd of end point 5 (an evade informs too) (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='799749';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('799749','0','3','18','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','gone at once (trt B307)'),
('799749','0','2','39','777505','0','0','0','50005','0','11','22','100','0','0','0','0','0','0','0','0','Kindal counts them (her script asks for six) (trt B307)'),
('799749','0','1','65','777500','0','1','1','0','0','0','0','0','0','0','0','0','0','0','0','777454','one more saved (while the escort runs) (trt B307)'),
('799749','0','0','32','777471','0','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','over unless within 5 yd of end point 6 (an evade informs too) (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='799750';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('799750','0','2','39','777505','0','0','0','50005','0','11','22','100','0','0','0','0','0','0','0','0','Kindal counts them (her script asks for six) (trt B307)'),
('799750','0','1','65','777500','0','1','1','0','0','0','0','0','0','0','0','0','0','0','0','777454','one more saved (while the escort runs) (trt B307)'),
('799750','0','0','32','777472','0','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','over unless within 5 yd of end point 7 (an evade informs too) (trt B307)'),
('799750','0','3','18','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','gone at once (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='799751';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('799751','0','0','32','777473','0','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','over unless within 5 yd of end point 8 (an evade informs too) (trt B307)'),
('799751','0','1','65','777500','0','1','1','0','0','0','0','0','0','0','0','0','0','0','0','777454','one more saved (while the escort runs) (trt B307)'),
('799751','0','2','39','777505','0','0','0','50005','0','11','22','100','0','0','0','0','0','0','0','0','Kindal counts them (her script asks for six) (trt B307)'),
('799751','0','3','18','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','gone at once (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='799752';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('799752','0','0','32','777474','0','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','over unless within 5 yd of end point 9 (an evade informs too) (trt B307)'),
('799752','0','1','65','777500','0','1','1','0','0','0','0','0','0','0','0','0','0','0','0','777454','one more saved (while the escort runs) (trt B307)'),
('799752','0','2','39','777505','0','0','0','50005','0','11','22','100','0','0','0','0','0','0','0','0','Kindal counts them (her script asks for six) (trt B307)'),
('799752','0','3','18','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','gone at once (trt B307)');
DELETE FROM `creature_ai_scripts` WHERE `id`='799753';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('799753','0','0','32','777475','0','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','over unless within 5 yd of end point 10 (an evade informs too) (trt B307)'),
('799753','0','1','65','777500','0','1','1','0','0','0','0','0','0','0','0','0','0','0','0','777454','one more saved (while the escort runs) (trt B307)'),
('799753','0','2','39','777505','0','0','0','50005','0','11','22','100','0','0','0','0','0','0','0','0','Kindal counts them (her script asks for six) (trt B307)'),
('799753','0','3','18','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','gone at once (trt B307)');
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='11447' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='11497' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='11498' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='7774' AND `patch`='0';
UPDATE `creature_template` SET `gossip_menu_id`='1802' WHERE `entry`='7775' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='7956' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='7997' AND `patch`='0';
UPDATE `creature_template` SET `gossip_menu_id`='1405' WHERE `entry`='8612' AND `patch`='0';
DELETE FROM `gameobject_scripts` WHERE `id`='50029';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('50029','0','0','32','777454','0','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','over unless the escort runs (trt B307)'),
('50029','0','1','32','777464','0','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','over if the sprites are out already (trt B307)'),
('50029','0','2','65','777500','3','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','released (trt B307)'),
('50029','0','3','68','777484','2','7997','40','0','0','0','1','0','0','0','0','0','0','0','0','0','every Captured Sprite Darter within 40 yd of the door runs (trt B307)');
UPDATE `gossip_menu` SET `script_id`='777480' WHERE `entry`='1405' AND `text_id`='2039';
REPLACE INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
('1801','0','1','I want to browse your goods.','3370','3','4','0','0','0','0','0','','0','0');
REPLACE INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
('1802','0','0','Buy somethin\', will ya?','4720','1','1','1801','0','0','0','0','','0','777451');
DELETE FROM `gossip_scripts` WHERE `id`='777480';
REPLACE INTO `gossip_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('777480','0','0','83','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Screecher Spirits - TalkedToCreature (source the spirit, target the player) (trt B307)'),
('777480','0','1','4','46','33554432','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','the spirit is talked to once: not selectable (trt B307)');
DELETE FROM `quest_start_scripts` WHERE `id`='2845';
REPLACE INTO `quest_start_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('2845','0','0','32','230121','0','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','over if her C++ runs (trt B305)'),
('2845','0','1','32','777428','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','over if she follows already (trt B305)'),
('2845','0','2','0','0','0','0','0','0','0','0','0','777439','0','0','0','0','0','0','0','0','Shay - "Don\'t forget to get my bell..." to the player (trt B305)'),
('2845','0','3','4','46','512','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','no longer immune to NPCs (the template has it; a respawn puts it back) (trt B305)'),
('2845','0','4','22','113','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','faction 113 (escort, neutral, passive), back at her respawn (trt B305)'),
('2845','0','5','4','147','2','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','no npc flags while she follows (trt B305)'),
('2845','0','6','61','777401','910','0','0','0','0','0','0','0','0','777436','777426','0','0','0','0','0','the escort: 910 s, fails with her or her group (trt B305)'),
('2845','0','7','90','777425','0','0','0','0','0','0','1','100','0','0','0','0','0','0','0','0','the starter and the group joined to the escort (trt B305)'),
('2845','0','8','20','15','0','0','0','0','0','0','0','0','0','0','0','5','0','0','1.5707963705062866','0','follows the starter at 5 yd (trt B305)'),
('2845','0','9','44','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','phase 1: following (the wander timer runs only here) (trt B305)');
DELETE FROM `quest_start_scripts` WHERE `id`='2969';
REPLACE INTO `quest_start_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('2969','0','0','32','230121','0','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','over if her C++ runs (trt B307)'),
('2969','0','1','32','777454','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','over if she follows already (trt B307)'),
('2969','0','2','28','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','stands (trt B307)'),
('2969','0','3','35','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','faces the player (trt B307)'),
('2969','0','4','4','46','512','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','no longer immune to NPCs (the template has it; a respawn puts it back) (trt B307)'),
('2969','0','5','0','0','0','0','0','0','0','0','0','4079','0','0','0','0','0','0','0','0','Kindal - "Thank you! ..." (4079) (trt B307)'),
('2969','0','6','22','231','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','faction 231, back at her respawn (trt B307)'),
('2969','0','7','4','147','2','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','no npc flags while she follows (StartFollow) (trt B307)'),
('2969','0','8','61','777500','370','0','0','0','0','0','0','0','0','777463','777508','0','0','0','0','0','the escort: fails with her or her group, or after 370 s (trt B307)'),
('2969','0','9','90','777507','0','0','0','0','0','0','1','100','0','0','0','0','0','0','0','0','the starter and the group joined to the escort (trt B307)'),
('2969','0','10','80','1','0','0','0','50029','0','14','0','0','0','0','0','0','0','0','0','0','the cage door shut (BeginEvent) (trt B307)'),
('2969','3','0','20','15','0','0','0','0','0','0','0','0','0','0','0','2','0','0','1.5707963705062866','0','follows the starter at 2 yd, 3 s on (the C++ paused the follow for 3 s) (trt B307)');
UPDATE `quest_template` SET `StartScript`='2845' WHERE `entry`='2845' AND `patch`='0';
UPDATE `quest_template` SET `StartScript`='2969' WHERE `entry`='2969' AND `patch`='0';
UPDATE `creature_template` SET `script_name`='' WHERE `ai_name`='EventAI' AND `entry` IN (7774, 7956, 7997, 11447, 11497, 11498)
  AND `script_name` IN ('boss_mushgog', 'boss_skarrtheunbreakable', 'boss_therazza', 'npc_captured_sprite_darter', 'npc_kindal_moonweaver', 'npc_shay_leafrunner');
