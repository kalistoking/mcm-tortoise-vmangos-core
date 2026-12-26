-- What both the module's C++ and its rows read: the menus of Daisy and Dolores, their conditions, what a choice
-- does (the whisper and the booking in the player's object data) and the say and offer of quest 50316. The C++ has
-- no gossip of its own: without these rows nobody can book a race. Safe to run twice.
DELETE FROM `broadcast_text` WHERE `entry` IN (5502901,5502902);
INSERT INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
(5502901,'Get ready! Shimmering Flats race event is about to start! Make haste if you wish to attend!',NULL,4,0,0,0,0,0,0,0,0),
(5502902,'You are registered for a test race.',NULL,4,0,0,0,0,0,0,0,0);
DELETE FROM `conditions` WHERE `condition_entry` IN (5502918,5502924,5502925,5502926,5502927,5502928,5502929,5502930,5502931,5502934,5502935,5502936,5502937,5502938,5502940,5502941,5502942,5502943,5502944,5502945,5502946,5502947,5502948,5502949);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5502918,1071,0,0,0,0,3),
(5502924,8,50310,0,0,0,0),
(5502925,8,50312,0,0,0,0),
(5502926,8,50310,0,0,0,1),
(5502927,8,50312,0,0,0,1),
(5502928,9,50310,1,0,0,0),
(5502929,9,50311,1,0,0,0),
(5502930,9,50312,1,0,0,0),
(5502931,9,50313,1,0,0,0),
(5502934,-2,5502924,5502925,0,0,0),
(5502935,-1,5502924,5502929,0,0,0),
(5502936,-1,5502925,5502931,0,0,0),
(5502937,-1,5502925,5502931,0,0,1),
(5502938,1080,533393,0,1,2,0),
(5502940,1080,533393,0,1,2,1),
(5502941,-1,5501310,533344,5502938,0,0),
(5502942,-1,5501310,533344,5502940,0,0),
(5502943,-1,5502942,5502935,0,0,0),
(5502944,-1,5502942,5502936,0,0,0),
(5502945,-1,5502942,5502935,5502937,0,0),
(5502946,-1,5501310,533393,5502934,0,0),
(5502947,-1,533344,5502918,0,0,0),
(5502948,-1,533344,5501310,5502926,5502928,0),
(5502949,-1,533344,5501310,5502927,5502930,0);
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(533344,1071,2,0,0,0,0),
(533393,1071,2,1,0,0,0),
(5501310,1071,0,0,2,0,2);
DELETE FROM `gossip_menu` WHERE `entry` IN (5502901,5502902);
INSERT INTO `gossip_menu` (`entry`,`text_id`,`script_id`,`condition_id`) VALUES
(5502901,90250,0,0),
(5502901,90255,0,5502945),
(5502901,90256,0,5502944),
(5502901,90257,0,5502941),
(5502902,90251,0,0),
(5502902,90257,0,5502947);
DELETE FROM `gossip_menu_option` WHERE `menu_id` IN (5502901,5502902);
INSERT INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
(5502901,0,0,'I\'ll join the Goblin\'s Team.',0,1,1,-1,0,5502901,0,0,NULL,0,5502943),
(5502901,1,0,'I\'ll join the Gnome\'s Team.',0,1,1,-1,0,5502901,0,0,NULL,0,5502944),
(5502901,2,0,'I want to leave the race queue.',0,1,1,-1,0,5502902,0,0,NULL,0,5502946),
(5502902,0,0,'I want to test drive the Goblin team\'s racecar.',0,1,1,-1,0,5502903,0,0,NULL,0,5502948),
(5502902,1,0,'I want to test drive the Gnomish team\'s racecar..',0,1,1,-1,0,5502903,0,0,NULL,0,5502949);
DELETE FROM `gossip_scripts` WHERE `id` IN (5502901,5502902,5502903);
INSERT INTO `gossip_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5502901,0,0,0,4,0,0,0,0,0,0,0,5502901,0,0,0,0,0,0,0,0,'Mirage Raceway - the join whisper'),
(5502901,0,1,114,2,1,0,0,0,0,0,2,0,0,0,0,0,0,0,0,0,'Mirage Raceway - booked for the real race'),
(5502902,0,0,114,2,0,0,0,0,0,0,2,0,0,0,0,0,0,0,0,0,'Mirage Raceway - out of the real race queue'),
(5502903,0,0,0,4,0,0,0,0,0,0,0,5502902,0,0,0,0,0,0,0,0,'Mirage Raceway - the test race whisper'),
(5502903,0,1,114,2,2,0,0,0,0,0,2,0,0,0,0,0,0,0,0,0,'Mirage Raceway - booked for the test race');
DELETE FROM `quest_relation_condition` WHERE `giver_type`=0 AND `giver_entry`=4507 AND `quest`=50316;
INSERT INTO `quest_relation_condition` (`giver_type`,`giver_entry`,`quest`,`condition_id`) VALUES
(0,4507,50316,5502934);
DELETE FROM `quest_start_scripts` WHERE `id`=50316;
INSERT INTO `quest_start_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(50316,0,0,0,0,0,0,0,0,0,0,0,66113,0,0,0,0,0,0,0,0,'Daisy - Go ahead and queue for a race!');
UPDATE `creature_template` SET `gossip_menu_id`=5502901 WHERE `entry` IN (4507) AND `gossip_menu_id`=0;
UPDATE `creature_template` SET `gossip_menu_id`=5502902 WHERE `entry` IN (50533) AND `gossip_menu_id`=0;
UPDATE `quest_template` SET `StartScript`=50316 WHERE `entry` IN (50316) AND `StartScript`=0;
