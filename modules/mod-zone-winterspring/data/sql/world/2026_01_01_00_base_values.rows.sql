-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
DELETE FROM `conditions` WHERE `condition_entry` IN (6180010,6180011,6180013,6180014,6180015,6180017,6180018,6180019,6180020,6180021,6180022,6180025,6180026,6180027);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(6180010,9,5126,1,0,0,0),
(6180011,5,589,4,0,0,0),
(6180013,1016,14535,0,0,0,0),
(6180014,9,7636,1,0,0,0),
(6180015,15,60,1,0,0,0),
(6180017,2,51636,1,0,0,0),
(6180018,-1,6180015,96,6180017,0,0),
(6180019,-2,6180014,6180018,0,0,0),
(6180020,-1,11000085,96,0,0,1),
(6180021,1038,24,2,0,0,0),
(6180022,1076,2,40,0,35,0),
(6180025,-1,6180013,999,0,0,0),
(6180026,23,12384,1,0,0,1),
(6180027,-1,6180012,6180026,0,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (6180040,6180041,6180042,6180043,6180044,6180045);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(6180040,14531,6180020,4,0,100,0,0,0,0,0,6180040,0,0,'Artorius - attacked by anyone but a player hunter: The Cleaner, then gone'),
(6180041,14531,6180022,0,0,100,129,0,0,1000,1000,6180040,0,0,'Artorius - two fighting players within 40 yd: The Cleaner, then gone'),
(6180042,14531,6180013,0,0,100,137,5000,8000,15000,20000,6180042,0,0,'Artorius the Doombringer - Demonic Frenzy at 5-8 s, then 15-20 s'),
(6180043,14531,6180013,0,0,100,129,7500,7500,7500,7500,6180043,0,0,'Artorius the Doombringer - Demonic Doom every 7.5 s'),
(6180044,14531,6180025,38,0,100,128,0,0,0,0,6180044,0,0,'Artorius the Doombringer - 20 min after the change, out of combat: gone'),
(6180045,14531,0,6,0,100,0,0,0,0,0,6180045,0,0,'Artorius - dies: home back to his spawn');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (6180040,6180042,6180043,6180044,6180045);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(6180040,0,0,34,0,0,0,0,0,0,0,0,0,0,0,0,7909.7099609375,-4598.669921875,710.0079956054688,0.6060130000114441,0,'Artorius - home back to his spawn (winterspring.cpp:254)'),
(6180040,0,1,10,14503,1200000,0,0,0,0,0,0,262144,0,0,1,0,0,0,0,0,'Artorius - The Cleaner on his spot, timed or dead 20 min, attacks the invoker or victim (winterspring.cpp:258-271)'),
(6180040,0,2,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius - gone, back at his respawn time (winterspring.cpp:278)'),
(6180042,0,0,15,23257,0,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Artorius the Doombringer - Demonic Frenzy on himself (winterspring.cpp:335)'),
(6180043,0,0,15,23298,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,6180021,'Artorius the Doombringer - Demonic Doom on his victim within 25 yd (winterspring.cpp:346-347)'),
(6180044,0,0,34,0,0,0,0,0,0,0,0,0,0,0,0,7909.7099609375,-4598.669921875,710.0079956054688,0.6060130000114441,0,'Artorius the Doombringer - home back to his spawn (winterspring.cpp:254)'),
(6180044,0,1,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius the Doombringer - gone, no Cleaner (winterspring.cpp:321, :278)'),
(6180045,0,0,34,0,0,0,0,0,0,0,0,0,0,0,0,7909.7099609375,-4598.669921875,710.0079956054688,0.6060130000114441,0,'Artorius - dead: home back to his spawn, where he comes back (winterspring.cpp:249)');
DELETE FROM `gossip_menu` WHERE (`entry`=6180001 AND `text_id`=3758) OR (`entry`=6180002 AND `text_id`=3759) OR (`entry`=6180003 AND `text_id`=3760) OR (`entry`=6180004 AND `text_id`=3761) OR (`entry`=6180005 AND `text_id`=3762) OR (`entry`=6180006 AND `text_id`=3763) OR (`entry`=6180007 AND `text_id`=3854) OR (`entry`=6180008 AND `text_id`=3375) OR (`entry`=6180008 AND `text_id`=3377) OR (`entry`=6180009 AND `text_id`=7045);
INSERT INTO `gossip_menu` (`entry`,`text_id`,`script_id`,`condition_id`) VALUES
(6180001,3758,0,0),
(6180002,3759,0,0),
(6180003,3760,0,0),
(6180004,3761,0,0),
(6180005,3762,0,0),
(6180006,3763,0,0),
(6180007,3854,0,0),
(6180008,3375,0,0),
(6180008,3377,0,6180012),
(6180009,7045,0,0);
DELETE FROM `gossip_menu_option` WHERE (`menu_id`=6180001 AND `id`=0) OR (`menu_id`=6180002 AND `id`=0) OR (`menu_id`=6180003 AND `id`=0) OR (`menu_id`=6180004 AND `id`=0) OR (`menu_id`=6180005 AND `id`=0) OR (`menu_id`=6180006 AND `id`=0) OR (`menu_id`=6180007 AND `id`=0) OR (`menu_id`=6180008 AND `id`=0) OR (`menu_id`=6180009 AND `id`=0);
INSERT INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
(6180001,0,0,'Talk to me',0,1,1,6180002,0,0,0,0,NULL,0,6180010),
(6180002,0,0,'What do you do here?',0,1,1,6180003,0,0,0,0,NULL,0,0),
(6180003,0,0,'I can help you',0,1,1,6180004,0,0,0,0,NULL,0,0),
(6180004,0,0,'What deal?',0,1,1,6180005,0,0,0,0,NULL,0,0),
(6180005,0,0,'Then what happened?',0,1,1,6180006,0,0,0,0,NULL,0,0),
(6180006,0,0,'He is not safe, i\'ll make sure of that.',0,1,1,-1,0,6180030,0,0,NULL,0,0),
(6180007,0,1,'I want to browse your goods.',3370,3,4,0,0,0,0,0,NULL,0,6180011),
(6180008,0,0,'I\'d like you to make me a new Cache of Mau\'ari please.',0,1,1,-1,0,6180031,0,0,NULL,0,6180027),
(6180009,0,0,'Show me your real face, demon.',0,1,1,-1,0,6180032,0,0,NULL,0,6180019);
DELETE FROM `gossip_scripts` WHERE `id` IN (6180030,6180031,6180032);
INSERT INTO `gossip_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(6180030,0,0,7,5126,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Lorax - 5126 done for the player, no distance (winterspring.cpp:79)'),
(6180031,0,0,15,16351,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Witch Doctor Mau\'ari - casts Cache of Mau\'ari on the player (winterspring.cpp:135)'),
(6180032,0,0,2,147,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius - no npc flags (winterspring.cpp:232)'),
(6180032,0,1,20,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius - stops on his path (winterspring.cpp:230-231)'),
(6180032,5,0,1,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius - roars after 5 s (winterspring.cpp:299)'),
(6180032,10,0,27,14535,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius - becomes the Doombringer after 10 s (winterspring.cpp:220)'),
(6180032,10,1,34,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius the Doombringer - home on the spot (winterspring.cpp:221)'),
(6180032,10,2,67,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius the Doombringer - idle from now on (winterspring.cpp:222-223)'),
(6180032,10,3,115,6180044,1200000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius the Doombringer - his 20 min despawn starts (winterspring.cpp:207-208)');
UPDATE `creature_template` SET `gossip_menu_id`=6180001 WHERE `entry` IN (10918) AND `gossip_menu_id`=0;
UPDATE `creature_template` SET `gossip_menu_id`=6180007 WHERE `entry` IN (10618) AND `gossip_menu_id`=0;
UPDATE `creature_template` SET `gossip_menu_id`=6180008 WHERE `entry` IN (10307) AND `gossip_menu_id`=0;
UPDATE `creature_template` SET `gossip_menu_id`=6180009 WHERE `entry` IN (14531) AND `gossip_menu_id`=0;
DELETE FROM `conditions` WHERE `condition_entry` IN (6180010,6180011,6180013,6180014,6180015,6180017,6180018,6180019,6180020,6180021,6180022,6180025,6180026,6180027);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(6180010,9,5126,1,0,0,0),
(6180011,5,589,4,0,0,0),
(6180013,1016,14535,0,0,0,0),
(6180014,9,7636,1,0,0,0),
(6180015,15,60,1,0,0,0),
(6180017,2,51636,1,0,0,0),
(6180018,-1,6180015,96,6180017,0,0),
(6180019,-2,6180014,6180018,0,0,0),
(6180020,-1,11000085,96,0,0,1),
(6180021,1038,24,2,0,0,0),
(6180022,1076,2,40,0,35,0),
(6180025,-1,6180013,999,0,0,0),
(6180026,23,12384,1,0,0,1),
(6180027,-1,6180012,6180026,0,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (6180040,6180041,6180042,6180043,6180044,6180045);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(6180040,14531,6180020,4,0,100,0,0,0,0,0,6180040,0,0,'Artorius - attacked by anyone but a player hunter: The Cleaner, then gone'),
(6180041,14531,6180022,0,0,100,129,0,0,1000,1000,6180040,0,0,'Artorius - two fighting players within 40 yd: The Cleaner, then gone'),
(6180042,14531,6180013,0,0,100,137,5000,8000,15000,20000,6180042,0,0,'Artorius the Doombringer - Demonic Frenzy at 5-8 s, then 15-20 s'),
(6180043,14531,6180013,0,0,100,129,7500,7500,7500,7500,6180043,0,0,'Artorius the Doombringer - Demonic Doom every 7.5 s'),
(6180044,14531,6180025,38,0,100,128,0,0,0,0,6180044,0,0,'Artorius the Doombringer - 20 min after the change, out of combat: gone'),
(6180045,14531,0,6,0,100,0,0,0,0,0,6180045,0,0,'Artorius - dies: home back to his spawn');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (6180040,6180042,6180043,6180044,6180045);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(6180040,0,0,34,0,0,0,0,0,0,0,0,0,0,0,0,7909.7099609375,-4598.669921875,710.0079956054688,0.6060130000114441,0,'Artorius - home back to his spawn (winterspring.cpp:254)'),
(6180040,0,1,10,14503,1200000,0,0,0,0,0,0,262144,0,0,1,0,0,0,0,0,'Artorius - The Cleaner on his spot, timed or dead 20 min, attacks the invoker or victim (winterspring.cpp:258-271)'),
(6180040,0,2,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius - gone, back at his respawn time (winterspring.cpp:278)'),
(6180042,0,0,15,23257,0,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Artorius the Doombringer - Demonic Frenzy on himself (winterspring.cpp:335)'),
(6180043,0,0,15,23298,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,6180021,'Artorius the Doombringer - Demonic Doom on his victim within 25 yd (winterspring.cpp:346-347)'),
(6180044,0,0,34,0,0,0,0,0,0,0,0,0,0,0,0,7909.7099609375,-4598.669921875,710.0079956054688,0.6060130000114441,0,'Artorius the Doombringer - home back to his spawn (winterspring.cpp:254)'),
(6180044,0,1,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius the Doombringer - gone, no Cleaner (winterspring.cpp:321, :278)'),
(6180045,0,0,34,0,0,0,0,0,0,0,0,0,0,0,0,7909.7099609375,-4598.669921875,710.0079956054688,0.6060130000114441,0,'Artorius - dead: home back to his spawn, where he comes back (winterspring.cpp:249)');
DELETE FROM `gossip_menu` WHERE (`entry`=6180001 AND `text_id`=3758) OR (`entry`=6180002 AND `text_id`=3759) OR (`entry`=6180003 AND `text_id`=3760) OR (`entry`=6180004 AND `text_id`=3761) OR (`entry`=6180005 AND `text_id`=3762) OR (`entry`=6180006 AND `text_id`=3763) OR (`entry`=6180007 AND `text_id`=3854) OR (`entry`=6180008 AND `text_id`=3375) OR (`entry`=6180008 AND `text_id`=3377) OR (`entry`=6180009 AND `text_id`=7045);
INSERT INTO `gossip_menu` (`entry`,`text_id`,`script_id`,`condition_id`) VALUES
(6180001,3758,0,0),
(6180002,3759,0,0),
(6180003,3760,0,0),
(6180004,3761,0,0),
(6180005,3762,0,0),
(6180006,3763,0,0),
(6180007,3854,0,0),
(6180008,3375,0,0),
(6180008,3377,0,6180012),
(6180009,7045,0,0);
DELETE FROM `gossip_menu_option` WHERE (`menu_id`=6180001 AND `id`=0) OR (`menu_id`=6180002 AND `id`=0) OR (`menu_id`=6180003 AND `id`=0) OR (`menu_id`=6180004 AND `id`=0) OR (`menu_id`=6180005 AND `id`=0) OR (`menu_id`=6180006 AND `id`=0) OR (`menu_id`=6180007 AND `id`=0) OR (`menu_id`=6180008 AND `id`=0) OR (`menu_id`=6180009 AND `id`=0);
INSERT INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
(6180001,0,0,'Talk to me',0,1,1,6180002,0,0,0,0,NULL,0,6180010),
(6180002,0,0,'What do you do here?',0,1,1,6180003,0,0,0,0,NULL,0,0),
(6180003,0,0,'I can help you',0,1,1,6180004,0,0,0,0,NULL,0,0),
(6180004,0,0,'What deal?',0,1,1,6180005,0,0,0,0,NULL,0,0),
(6180005,0,0,'Then what happened?',0,1,1,6180006,0,0,0,0,NULL,0,0),
(6180006,0,0,'He is not safe, i\'ll make sure of that.',0,1,1,-1,0,6180030,0,0,NULL,0,0),
(6180007,0,1,'I want to browse your goods.',3370,3,4,0,0,0,0,0,NULL,0,6180011),
(6180008,0,0,'I\'d like you to make me a new Cache of Mau\'ari please.',0,1,1,-1,0,6180031,0,0,NULL,0,6180027),
(6180009,0,0,'Show me your real face, demon.',0,1,1,-1,0,6180032,0,0,NULL,0,6180019);
DELETE FROM `gossip_scripts` WHERE `id` IN (6180030,6180031,6180032);
INSERT INTO `gossip_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(6180030,0,0,7,5126,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Lorax - 5126 done for the player, no distance (winterspring.cpp:79)'),
(6180031,0,0,15,16351,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Witch Doctor Mau\'ari - casts Cache of Mau\'ari on the player (winterspring.cpp:135)'),
(6180032,0,0,2,147,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius - no npc flags (winterspring.cpp:232)'),
(6180032,0,1,20,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius - stops on his path (winterspring.cpp:230-231)'),
(6180032,5,0,1,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius - roars after 5 s (winterspring.cpp:299)'),
(6180032,10,0,27,14535,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius - becomes the Doombringer after 10 s (winterspring.cpp:220)'),
(6180032,10,1,34,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius the Doombringer - home on the spot (winterspring.cpp:221)'),
(6180032,10,2,67,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius the Doombringer - idle from now on (winterspring.cpp:222-223)'),
(6180032,10,3,115,6180044,1200000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius the Doombringer - his 20 min despawn starts (winterspring.cpp:207-208)');
UPDATE `creature_template` SET `gossip_menu_id`=6180001 WHERE `entry` IN (10918) AND `gossip_menu_id`=0;
UPDATE `creature_template` SET `gossip_menu_id`=6180007 WHERE `entry` IN (10618) AND `gossip_menu_id`=0;
UPDATE `creature_template` SET `gossip_menu_id`=6180008 WHERE `entry` IN (10307) AND `gossip_menu_id`=0;
UPDATE `creature_template` SET `gossip_menu_id`=6180009 WHERE `entry` IN (14531) AND `gossip_menu_id`=0;
DELETE FROM `conditions` WHERE `condition_entry` IN (6180010,6180011,6180013,6180014,6180015,6180017,6180018,6180019,6180020,6180021,6180022,6180025,6180026,6180027);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(6180010,9,5126,1,0,0,0),
(6180011,5,589,4,0,0,0),
(6180013,1016,14535,0,0,0,0),
(6180014,9,7636,1,0,0,0),
(6180015,15,60,1,0,0,0),
(6180017,2,51636,1,0,0,0),
(6180018,-1,6180015,96,6180017,0,0),
(6180019,-2,6180014,6180018,0,0,0),
(6180020,-1,11000085,96,0,0,1),
(6180021,1038,24,2,0,0,0),
(6180022,1076,2,40,0,35,0),
(6180025,-1,6180013,999,0,0,0),
(6180026,23,12384,1,0,0,1),
(6180027,-1,6180012,6180026,0,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (6180040,6180041,6180042,6180043,6180044,6180045);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(6180040,14531,6180020,4,0,100,0,0,0,0,0,6180040,0,0,'Artorius - attacked by anyone but a player hunter: The Cleaner, then gone'),
(6180041,14531,6180022,0,0,100,129,0,0,1000,1000,6180040,0,0,'Artorius - two fighting players within 40 yd: The Cleaner, then gone'),
(6180042,14531,6180013,0,0,100,137,5000,8000,15000,20000,6180042,0,0,'Artorius the Doombringer - Demonic Frenzy at 5-8 s, then 15-20 s'),
(6180043,14531,6180013,0,0,100,129,7500,7500,7500,7500,6180043,0,0,'Artorius the Doombringer - Demonic Doom every 7.5 s'),
(6180044,14531,6180025,38,0,100,128,0,0,0,0,6180044,0,0,'Artorius the Doombringer - 20 min after the change, out of combat: gone'),
(6180045,14531,0,6,0,100,0,0,0,0,0,6180045,0,0,'Artorius - dies: home back to his spawn');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (6180040,6180042,6180043,6180044,6180045);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(6180040,0,0,34,0,0,0,0,0,0,0,0,0,0,0,0,7909.7099609375,-4598.669921875,710.0079956054688,0.6060130000114441,0,'Artorius - home back to his spawn (winterspring.cpp:254)'),
(6180040,0,1,10,14503,1200000,0,0,0,0,0,0,262144,0,0,1,0,0,0,0,0,'Artorius - The Cleaner on his spot, timed or dead 20 min, attacks the invoker or victim (winterspring.cpp:258-271)'),
(6180040,0,2,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius - gone, back at his respawn time (winterspring.cpp:278)'),
(6180042,0,0,15,23257,0,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Artorius the Doombringer - Demonic Frenzy on himself (winterspring.cpp:335)'),
(6180043,0,0,15,23298,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,6180021,'Artorius the Doombringer - Demonic Doom on his victim within 25 yd (winterspring.cpp:346-347)'),
(6180044,0,0,34,0,0,0,0,0,0,0,0,0,0,0,0,7909.7099609375,-4598.669921875,710.0079956054688,0.6060130000114441,0,'Artorius the Doombringer - home back to his spawn (winterspring.cpp:254)'),
(6180044,0,1,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius the Doombringer - gone, no Cleaner (winterspring.cpp:321, :278)'),
(6180045,0,0,34,0,0,0,0,0,0,0,0,0,0,0,0,7909.7099609375,-4598.669921875,710.0079956054688,0.6060130000114441,0,'Artorius - dead: home back to his spawn, where he comes back (winterspring.cpp:249)');
DELETE FROM `gossip_menu` WHERE (`entry`=6180001 AND `text_id`=3758) OR (`entry`=6180002 AND `text_id`=3759) OR (`entry`=6180003 AND `text_id`=3760) OR (`entry`=6180004 AND `text_id`=3761) OR (`entry`=6180005 AND `text_id`=3762) OR (`entry`=6180006 AND `text_id`=3763) OR (`entry`=6180007 AND `text_id`=3854) OR (`entry`=6180008 AND `text_id`=3375) OR (`entry`=6180008 AND `text_id`=3377) OR (`entry`=6180009 AND `text_id`=7045);
INSERT INTO `gossip_menu` (`entry`,`text_id`,`script_id`,`condition_id`) VALUES
(6180001,3758,0,0),
(6180002,3759,0,0),
(6180003,3760,0,0),
(6180004,3761,0,0),
(6180005,3762,0,0),
(6180006,3763,0,0),
(6180007,3854,0,0),
(6180008,3375,0,0),
(6180008,3377,0,6180012),
(6180009,7045,0,0);
DELETE FROM `gossip_menu_option` WHERE (`menu_id`=6180001 AND `id`=0) OR (`menu_id`=6180002 AND `id`=0) OR (`menu_id`=6180003 AND `id`=0) OR (`menu_id`=6180004 AND `id`=0) OR (`menu_id`=6180005 AND `id`=0) OR (`menu_id`=6180006 AND `id`=0) OR (`menu_id`=6180007 AND `id`=0) OR (`menu_id`=6180008 AND `id`=0) OR (`menu_id`=6180009 AND `id`=0);
INSERT INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
(6180001,0,0,'Talk to me',0,1,1,6180002,0,0,0,0,NULL,0,6180010),
(6180002,0,0,'What do you do here?',0,1,1,6180003,0,0,0,0,NULL,0,0),
(6180003,0,0,'I can help you',0,1,1,6180004,0,0,0,0,NULL,0,0),
(6180004,0,0,'What deal?',0,1,1,6180005,0,0,0,0,NULL,0,0),
(6180005,0,0,'Then what happened?',0,1,1,6180006,0,0,0,0,NULL,0,0),
(6180006,0,0,'He is not safe, i\'ll make sure of that.',0,1,1,-1,0,6180030,0,0,NULL,0,0),
(6180007,0,1,'I want to browse your goods.',3370,3,4,0,0,0,0,0,NULL,0,6180011),
(6180008,0,0,'I\'d like you to make me a new Cache of Mau\'ari please.',0,1,1,-1,0,6180031,0,0,NULL,0,6180027),
(6180009,0,0,'Show me your real face, demon.',0,1,1,-1,0,6180032,0,0,NULL,0,6180019);
DELETE FROM `gossip_scripts` WHERE `id` IN (6180030,6180031,6180032);
INSERT INTO `gossip_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(6180030,0,0,7,5126,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Lorax - 5126 done for the player, no distance (winterspring.cpp:79)'),
(6180031,0,0,15,16351,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Witch Doctor Mau\'ari - casts Cache of Mau\'ari on the player (winterspring.cpp:135)'),
(6180032,0,0,2,147,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius - no npc flags (winterspring.cpp:232)'),
(6180032,0,1,20,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius - stops on his path (winterspring.cpp:230-231)'),
(6180032,5,0,1,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius - roars after 5 s (winterspring.cpp:299)'),
(6180032,10,0,27,14535,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius - becomes the Doombringer after 10 s (winterspring.cpp:220)'),
(6180032,10,1,34,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius the Doombringer - home on the spot (winterspring.cpp:221)'),
(6180032,10,2,67,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius the Doombringer - idle from now on (winterspring.cpp:222-223)'),
(6180032,10,3,115,6180044,1200000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius the Doombringer - his 20 min despawn starts (winterspring.cpp:207-208)');
UPDATE `creature_template` SET `gossip_menu_id`=6180001 WHERE `entry` IN (10918) AND `gossip_menu_id`=0;
UPDATE `creature_template` SET `gossip_menu_id`=6180007 WHERE `entry` IN (10618) AND `gossip_menu_id`=0;
UPDATE `creature_template` SET `gossip_menu_id`=6180008 WHERE `entry` IN (10307) AND `gossip_menu_id`=0;
UPDATE `creature_template` SET `gossip_menu_id`=6180009 WHERE `entry` IN (14531) AND `gossip_menu_id`=0;
DELETE FROM `conditions` WHERE `condition_entry` IN (6180010,6180011,6180013,6180014,6180015,6180017,6180018,6180019,6180020,6180021,6180022,6180025,6180026,6180027);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(6180010,9,5126,1,0,0,0),
(6180011,5,589,4,0,0,0),
(6180013,1016,14535,0,0,0,0),
(6180014,9,7636,1,0,0,0),
(6180015,15,60,1,0,0,0),
(6180017,2,51636,1,0,0,0),
(6180018,-1,6180015,96,6180017,0,0),
(6180019,-2,6180014,6180018,0,0,0),
(6180020,-1,11000085,96,0,0,1),
(6180021,1038,24,2,0,0,0),
(6180022,1076,2,40,0,35,0),
(6180025,-1,6180013,999,0,0,0),
(6180026,23,12384,1,0,0,1),
(6180027,-1,6180012,6180026,0,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (6180040,6180041,6180042,6180043,6180044,6180045);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(6180040,14531,6180020,4,0,100,0,0,0,0,0,6180040,0,0,'Artorius - attacked by anyone but a player hunter: The Cleaner, then gone'),
(6180041,14531,6180022,0,0,100,129,0,0,1000,1000,6180040,0,0,'Artorius - two fighting players within 40 yd: The Cleaner, then gone'),
(6180042,14531,6180013,0,0,100,137,5000,8000,15000,20000,6180042,0,0,'Artorius the Doombringer - Demonic Frenzy at 5-8 s, then 15-20 s'),
(6180043,14531,6180013,0,0,100,129,7500,7500,7500,7500,6180043,0,0,'Artorius the Doombringer - Demonic Doom every 7.5 s'),
(6180044,14531,6180025,38,0,100,128,0,0,0,0,6180044,0,0,'Artorius the Doombringer - 20 min after the change, out of combat: gone'),
(6180045,14531,0,6,0,100,0,0,0,0,0,6180045,0,0,'Artorius - dies: home back to his spawn');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (6180040,6180042,6180043,6180044,6180045);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(6180040,0,0,34,0,0,0,0,0,0,0,0,0,0,0,0,7909.7099609375,-4598.669921875,710.0079956054688,0.6060130000114441,0,'Artorius - home back to his spawn (winterspring.cpp:254)'),
(6180040,0,1,10,14503,1200000,0,0,0,0,0,0,262144,0,0,1,0,0,0,0,0,'Artorius - The Cleaner on his spot, timed or dead 20 min, attacks the invoker or victim (winterspring.cpp:258-271)'),
(6180040,0,2,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius - gone, back at his respawn time (winterspring.cpp:278)'),
(6180042,0,0,15,23257,0,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Artorius the Doombringer - Demonic Frenzy on himself (winterspring.cpp:335)'),
(6180043,0,0,15,23298,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,6180021,'Artorius the Doombringer - Demonic Doom on his victim within 25 yd (winterspring.cpp:346-347)'),
(6180044,0,0,34,0,0,0,0,0,0,0,0,0,0,0,0,7909.7099609375,-4598.669921875,710.0079956054688,0.6060130000114441,0,'Artorius the Doombringer - home back to his spawn (winterspring.cpp:254)'),
(6180044,0,1,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius the Doombringer - gone, no Cleaner (winterspring.cpp:321, :278)'),
(6180045,0,0,34,0,0,0,0,0,0,0,0,0,0,0,0,7909.7099609375,-4598.669921875,710.0079956054688,0.6060130000114441,0,'Artorius - dead: home back to his spawn, where he comes back (winterspring.cpp:249)');
DELETE FROM `gossip_menu` WHERE (`entry`=6180001 AND `text_id`=3758) OR (`entry`=6180002 AND `text_id`=3759) OR (`entry`=6180003 AND `text_id`=3760) OR (`entry`=6180004 AND `text_id`=3761) OR (`entry`=6180005 AND `text_id`=3762) OR (`entry`=6180006 AND `text_id`=3763) OR (`entry`=6180007 AND `text_id`=3854) OR (`entry`=6180008 AND `text_id`=3375) OR (`entry`=6180008 AND `text_id`=3377) OR (`entry`=6180009 AND `text_id`=7045);
INSERT INTO `gossip_menu` (`entry`,`text_id`,`script_id`,`condition_id`) VALUES
(6180001,3758,0,0),
(6180002,3759,0,0),
(6180003,3760,0,0),
(6180004,3761,0,0),
(6180005,3762,0,0),
(6180006,3763,0,0),
(6180007,3854,0,0),
(6180008,3375,0,0),
(6180008,3377,0,6180012),
(6180009,7045,0,0);
DELETE FROM `gossip_menu_option` WHERE (`menu_id`=6180001 AND `id`=0) OR (`menu_id`=6180002 AND `id`=0) OR (`menu_id`=6180003 AND `id`=0) OR (`menu_id`=6180004 AND `id`=0) OR (`menu_id`=6180005 AND `id`=0) OR (`menu_id`=6180006 AND `id`=0) OR (`menu_id`=6180007 AND `id`=0) OR (`menu_id`=6180008 AND `id`=0) OR (`menu_id`=6180009 AND `id`=0);
INSERT INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
(6180001,0,0,'Talk to me',0,1,1,6180002,0,0,0,0,NULL,0,6180010),
(6180002,0,0,'What do you do here?',0,1,1,6180003,0,0,0,0,NULL,0,0),
(6180003,0,0,'I can help you',0,1,1,6180004,0,0,0,0,NULL,0,0),
(6180004,0,0,'What deal?',0,1,1,6180005,0,0,0,0,NULL,0,0),
(6180005,0,0,'Then what happened?',0,1,1,6180006,0,0,0,0,NULL,0,0),
(6180006,0,0,'He is not safe, i\'ll make sure of that.',0,1,1,-1,0,6180030,0,0,NULL,0,0),
(6180007,0,1,'I want to browse your goods.',3370,3,4,0,0,0,0,0,NULL,0,6180011),
(6180008,0,0,'I\'d like you to make me a new Cache of Mau\'ari please.',0,1,1,-1,0,6180031,0,0,NULL,0,6180027),
(6180009,0,0,'Show me your real face, demon.',0,1,1,-1,0,6180032,0,0,NULL,0,6180019);
DELETE FROM `gossip_scripts` WHERE `id` IN (6180030,6180031,6180032);
INSERT INTO `gossip_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(6180030,0,0,7,5126,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Lorax - 5126 done for the player, no distance (winterspring.cpp:79)'),
(6180031,0,0,15,16351,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Witch Doctor Mau\'ari - casts Cache of Mau\'ari on the player (winterspring.cpp:135)'),
(6180032,0,0,2,147,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius - no npc flags (winterspring.cpp:232)'),
(6180032,0,1,20,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius - stops on his path (winterspring.cpp:230-231)'),
(6180032,5,0,1,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius - roars after 5 s (winterspring.cpp:299)'),
(6180032,10,0,27,14535,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius - becomes the Doombringer after 10 s (winterspring.cpp:220)'),
(6180032,10,1,34,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius the Doombringer - home on the spot (winterspring.cpp:221)'),
(6180032,10,2,67,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius the Doombringer - idle from now on (winterspring.cpp:222-223)'),
(6180032,10,3,115,6180044,1200000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius the Doombringer - his 20 min despawn starts (winterspring.cpp:207-208)');
UPDATE `creature_template` SET `gossip_menu_id`=6180001 WHERE `entry` IN (10918) AND `gossip_menu_id`=0;
UPDATE `creature_template` SET `gossip_menu_id`=6180007 WHERE `entry` IN (10618) AND `gossip_menu_id`=0;
UPDATE `creature_template` SET `gossip_menu_id`=6180008 WHERE `entry` IN (10307) AND `gossip_menu_id`=0;
UPDATE `creature_template` SET `gossip_menu_id`=6180009 WHERE `entry` IN (14531) AND `gossip_menu_id`=0;
DELETE FROM `conditions` WHERE `condition_entry` IN (6180010,6180011,6180013,6180014,6180015,6180017,6180018,6180019,6180020,6180021,6180022,6180025,6180026,6180027);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(6180010,9,5126,1,0,0,0),
(6180011,5,589,4,0,0,0),
(6180013,1016,14535,0,0,0,0),
(6180014,9,7636,1,0,0,0),
(6180015,15,60,1,0,0,0),
(6180017,2,51636,1,0,0,0),
(6180018,-1,6180015,96,6180017,0,0),
(6180019,-2,6180014,6180018,0,0,0),
(6180020,-1,11000085,96,0,0,1),
(6180021,1038,24,2,0,0,0),
(6180022,1076,2,40,0,35,0),
(6180025,-1,6180013,999,0,0,0),
(6180026,23,12384,1,0,0,1),
(6180027,-1,6180012,6180026,0,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (6180040,6180041,6180042,6180043,6180044,6180045);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(6180040,14531,6180020,4,0,100,0,0,0,0,0,6180040,0,0,'Artorius - attacked by anyone but a player hunter: The Cleaner, then gone'),
(6180041,14531,6180022,0,0,100,129,0,0,1000,1000,6180040,0,0,'Artorius - two fighting players within 40 yd: The Cleaner, then gone'),
(6180042,14531,6180013,0,0,100,137,5000,8000,15000,20000,6180042,0,0,'Artorius the Doombringer - Demonic Frenzy at 5-8 s, then 15-20 s'),
(6180043,14531,6180013,0,0,100,129,7500,7500,7500,7500,6180043,0,0,'Artorius the Doombringer - Demonic Doom every 7.5 s'),
(6180044,14531,6180025,38,0,100,128,0,0,0,0,6180044,0,0,'Artorius the Doombringer - 20 min after the change, out of combat: gone'),
(6180045,14531,0,6,0,100,0,0,0,0,0,6180045,0,0,'Artorius - dies: home back to his spawn');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (6180040,6180042,6180043,6180044,6180045);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(6180040,0,0,34,0,0,0,0,0,0,0,0,0,0,0,0,7909.7099609375,-4598.669921875,710.0079956054688,0.6060130000114441,0,'Artorius - home back to his spawn (winterspring.cpp:254)'),
(6180040,0,1,10,14503,1200000,0,0,0,0,0,0,262144,0,0,1,0,0,0,0,0,'Artorius - The Cleaner on his spot, timed or dead 20 min, attacks the invoker or victim (winterspring.cpp:258-271)'),
(6180040,0,2,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius - gone, back at his respawn time (winterspring.cpp:278)'),
(6180042,0,0,15,23257,0,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Artorius the Doombringer - Demonic Frenzy on himself (winterspring.cpp:335)'),
(6180043,0,0,15,23298,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,6180021,'Artorius the Doombringer - Demonic Doom on his victim within 25 yd (winterspring.cpp:346-347)'),
(6180044,0,0,34,0,0,0,0,0,0,0,0,0,0,0,0,7909.7099609375,-4598.669921875,710.0079956054688,0.6060130000114441,0,'Artorius the Doombringer - home back to his spawn (winterspring.cpp:254)'),
(6180044,0,1,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius the Doombringer - gone, no Cleaner (winterspring.cpp:321, :278)'),
(6180045,0,0,34,0,0,0,0,0,0,0,0,0,0,0,0,7909.7099609375,-4598.669921875,710.0079956054688,0.6060130000114441,0,'Artorius - dead: home back to his spawn, where he comes back (winterspring.cpp:249)');
DELETE FROM `gossip_menu` WHERE (`entry`=6180001 AND `text_id`=3758) OR (`entry`=6180002 AND `text_id`=3759) OR (`entry`=6180003 AND `text_id`=3760) OR (`entry`=6180004 AND `text_id`=3761) OR (`entry`=6180005 AND `text_id`=3762) OR (`entry`=6180006 AND `text_id`=3763) OR (`entry`=6180007 AND `text_id`=3854) OR (`entry`=6180008 AND `text_id`=3375) OR (`entry`=6180008 AND `text_id`=3377) OR (`entry`=6180009 AND `text_id`=7045);
INSERT INTO `gossip_menu` (`entry`,`text_id`,`script_id`,`condition_id`) VALUES
(6180001,3758,0,0),
(6180002,3759,0,0),
(6180003,3760,0,0),
(6180004,3761,0,0),
(6180005,3762,0,0),
(6180006,3763,0,0),
(6180007,3854,0,0),
(6180008,3375,0,0),
(6180008,3377,0,6180012),
(6180009,7045,0,0);
DELETE FROM `gossip_menu_option` WHERE (`menu_id`=6180001 AND `id`=0) OR (`menu_id`=6180002 AND `id`=0) OR (`menu_id`=6180003 AND `id`=0) OR (`menu_id`=6180004 AND `id`=0) OR (`menu_id`=6180005 AND `id`=0) OR (`menu_id`=6180006 AND `id`=0) OR (`menu_id`=6180007 AND `id`=0) OR (`menu_id`=6180008 AND `id`=0) OR (`menu_id`=6180009 AND `id`=0);
INSERT INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
(6180001,0,0,'Talk to me',0,1,1,6180002,0,0,0,0,NULL,0,6180010),
(6180002,0,0,'What do you do here?',0,1,1,6180003,0,0,0,0,NULL,0,0),
(6180003,0,0,'I can help you',0,1,1,6180004,0,0,0,0,NULL,0,0),
(6180004,0,0,'What deal?',0,1,1,6180005,0,0,0,0,NULL,0,0),
(6180005,0,0,'Then what happened?',0,1,1,6180006,0,0,0,0,NULL,0,0),
(6180006,0,0,'He is not safe, i\'ll make sure of that.',0,1,1,-1,0,6180030,0,0,NULL,0,0),
(6180007,0,1,'I want to browse your goods.',3370,3,4,0,0,0,0,0,NULL,0,6180011),
(6180008,0,0,'I\'d like you to make me a new Cache of Mau\'ari please.',0,1,1,-1,0,6180031,0,0,NULL,0,6180027),
(6180009,0,0,'Show me your real face, demon.',0,1,1,-1,0,6180032,0,0,NULL,0,6180019);
DELETE FROM `gossip_scripts` WHERE `id` IN (6180030,6180031,6180032);
INSERT INTO `gossip_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(6180030,0,0,7,5126,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Lorax - 5126 done for the player, no distance (winterspring.cpp:79)'),
(6180031,0,0,15,16351,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Witch Doctor Mau\'ari - casts Cache of Mau\'ari on the player (winterspring.cpp:135)'),
(6180032,0,0,2,147,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius - no npc flags (winterspring.cpp:232)'),
(6180032,0,1,20,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius - stops on his path (winterspring.cpp:230-231)'),
(6180032,5,0,1,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius - roars after 5 s (winterspring.cpp:299)'),
(6180032,10,0,27,14535,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius - becomes the Doombringer after 10 s (winterspring.cpp:220)'),
(6180032,10,1,34,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius the Doombringer - home on the spot (winterspring.cpp:221)'),
(6180032,10,2,67,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius the Doombringer - idle from now on (winterspring.cpp:222-223)'),
(6180032,10,3,115,6180044,1200000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius the Doombringer - his 20 min despawn starts (winterspring.cpp:207-208)');
UPDATE `creature_template` SET `gossip_menu_id`=6180001 WHERE `entry` IN (10918) AND `gossip_menu_id`=0;
UPDATE `creature_template` SET `gossip_menu_id`=6180007 WHERE `entry` IN (10618) AND `gossip_menu_id`=0;
UPDATE `creature_template` SET `gossip_menu_id`=6180008 WHERE `entry` IN (10307) AND `gossip_menu_id`=0;
UPDATE `creature_template` SET `gossip_menu_id`=6180009 WHERE `entry` IN (14531) AND `gossip_menu_id`=0;
DELETE FROM `conditions` WHERE `condition_entry` IN (6180010,6180011,6180013,6180014,6180015,6180017,6180018,6180019,6180020,6180021,6180022,6180025,6180026,6180027);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(6180010,9,5126,1,0,0,0),
(6180011,5,589,4,0,0,0),
(6180013,1016,14535,0,0,0,0),
(6180014,9,7636,1,0,0,0),
(6180015,15,60,1,0,0,0),
(6180017,2,51636,1,0,0,0),
(6180018,-1,6180015,96,6180017,0,0),
(6180019,-2,6180014,6180018,0,0,0),
(6180020,-1,11000085,96,0,0,1),
(6180021,1038,24,2,0,0,0),
(6180022,1076,2,40,0,35,0),
(6180025,-1,6180013,999,0,0,0),
(6180026,23,12384,1,0,0,1),
(6180027,-1,6180012,6180026,0,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (6180040,6180041,6180042,6180043,6180044,6180045);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(6180040,14531,6180020,4,0,100,0,0,0,0,0,6180040,0,0,'Artorius - attacked by anyone but a player hunter: The Cleaner, then gone'),
(6180041,14531,6180022,0,0,100,129,0,0,1000,1000,6180040,0,0,'Artorius - two fighting players within 40 yd: The Cleaner, then gone'),
(6180042,14531,6180013,0,0,100,137,5000,8000,15000,20000,6180042,0,0,'Artorius the Doombringer - Demonic Frenzy at 5-8 s, then 15-20 s'),
(6180043,14531,6180013,0,0,100,129,7500,7500,7500,7500,6180043,0,0,'Artorius the Doombringer - Demonic Doom every 7.5 s'),
(6180044,14531,6180025,38,0,100,128,0,0,0,0,6180044,0,0,'Artorius the Doombringer - 20 min after the change, out of combat: gone'),
(6180045,14531,0,6,0,100,0,0,0,0,0,6180045,0,0,'Artorius - dies: home back to his spawn');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (6180040,6180042,6180043,6180044,6180045);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(6180040,0,0,34,0,0,0,0,0,0,0,0,0,0,0,0,7909.7099609375,-4598.669921875,710.0079956054688,0.6060130000114441,0,'Artorius - home back to his spawn (winterspring.cpp:254)'),
(6180040,0,1,10,14503,1200000,0,0,0,0,0,0,262144,0,0,1,0,0,0,0,0,'Artorius - The Cleaner on his spot, timed or dead 20 min, attacks the invoker or victim (winterspring.cpp:258-271)'),
(6180040,0,2,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius - gone, back at his respawn time (winterspring.cpp:278)'),
(6180042,0,0,15,23257,0,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Artorius the Doombringer - Demonic Frenzy on himself (winterspring.cpp:335)'),
(6180043,0,0,15,23298,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,6180021,'Artorius the Doombringer - Demonic Doom on his victim within 25 yd (winterspring.cpp:346-347)'),
(6180044,0,0,34,0,0,0,0,0,0,0,0,0,0,0,0,7909.7099609375,-4598.669921875,710.0079956054688,0.6060130000114441,0,'Artorius the Doombringer - home back to his spawn (winterspring.cpp:254)'),
(6180044,0,1,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius the Doombringer - gone, no Cleaner (winterspring.cpp:321, :278)'),
(6180045,0,0,34,0,0,0,0,0,0,0,0,0,0,0,0,7909.7099609375,-4598.669921875,710.0079956054688,0.6060130000114441,0,'Artorius - dead: home back to his spawn, where he comes back (winterspring.cpp:249)');
DELETE FROM `gossip_menu` WHERE (`entry`=6180001 AND `text_id`=3758) OR (`entry`=6180002 AND `text_id`=3759) OR (`entry`=6180003 AND `text_id`=3760) OR (`entry`=6180004 AND `text_id`=3761) OR (`entry`=6180005 AND `text_id`=3762) OR (`entry`=6180006 AND `text_id`=3763) OR (`entry`=6180007 AND `text_id`=3854) OR (`entry`=6180008 AND `text_id`=3375) OR (`entry`=6180008 AND `text_id`=3377) OR (`entry`=6180009 AND `text_id`=7045);
INSERT INTO `gossip_menu` (`entry`,`text_id`,`script_id`,`condition_id`) VALUES
(6180001,3758,0,0),
(6180002,3759,0,0),
(6180003,3760,0,0),
(6180004,3761,0,0),
(6180005,3762,0,0),
(6180006,3763,0,0),
(6180007,3854,0,0),
(6180008,3375,0,0),
(6180008,3377,0,6180012),
(6180009,7045,0,0);
DELETE FROM `gossip_menu_option` WHERE (`menu_id`=6180001 AND `id`=0) OR (`menu_id`=6180002 AND `id`=0) OR (`menu_id`=6180003 AND `id`=0) OR (`menu_id`=6180004 AND `id`=0) OR (`menu_id`=6180005 AND `id`=0) OR (`menu_id`=6180006 AND `id`=0) OR (`menu_id`=6180007 AND `id`=0) OR (`menu_id`=6180008 AND `id`=0) OR (`menu_id`=6180009 AND `id`=0);
INSERT INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
(6180001,0,0,'Talk to me',0,1,1,6180002,0,0,0,0,NULL,0,6180010),
(6180002,0,0,'What do you do here?',0,1,1,6180003,0,0,0,0,NULL,0,0),
(6180003,0,0,'I can help you',0,1,1,6180004,0,0,0,0,NULL,0,0),
(6180004,0,0,'What deal?',0,1,1,6180005,0,0,0,0,NULL,0,0),
(6180005,0,0,'Then what happened?',0,1,1,6180006,0,0,0,0,NULL,0,0),
(6180006,0,0,'He is not safe, i\'ll make sure of that.',0,1,1,-1,0,6180030,0,0,NULL,0,0),
(6180007,0,1,'I want to browse your goods.',3370,3,4,0,0,0,0,0,NULL,0,6180011),
(6180008,0,0,'I\'d like you to make me a new Cache of Mau\'ari please.',0,1,1,-1,0,6180031,0,0,NULL,0,6180027),
(6180009,0,0,'Show me your real face, demon.',0,1,1,-1,0,6180032,0,0,NULL,0,6180019);
DELETE FROM `gossip_scripts` WHERE `id` IN (6180030,6180031,6180032);
INSERT INTO `gossip_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(6180030,0,0,7,5126,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Lorax - 5126 done for the player, no distance (winterspring.cpp:79)'),
(6180031,0,0,15,16351,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Witch Doctor Mau\'ari - casts Cache of Mau\'ari on the player (winterspring.cpp:135)'),
(6180032,0,0,2,147,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius - no npc flags (winterspring.cpp:232)'),
(6180032,0,1,20,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius - stops on his path (winterspring.cpp:230-231)'),
(6180032,5,0,1,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius - roars after 5 s (winterspring.cpp:299)'),
(6180032,10,0,27,14535,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius - becomes the Doombringer after 10 s (winterspring.cpp:220)'),
(6180032,10,1,34,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius the Doombringer - home on the spot (winterspring.cpp:221)'),
(6180032,10,2,67,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius the Doombringer - idle from now on (winterspring.cpp:222-223)'),
(6180032,10,3,115,6180044,1200000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius the Doombringer - his 20 min despawn starts (winterspring.cpp:207-208)');
UPDATE `creature_template` SET `gossip_menu_id`=6180001 WHERE `entry` IN (10918) AND `gossip_menu_id`=0;
UPDATE `creature_template` SET `gossip_menu_id`=6180007 WHERE `entry` IN (10618) AND `gossip_menu_id`=0;
UPDATE `creature_template` SET `gossip_menu_id`=6180008 WHERE `entry` IN (10307) AND `gossip_menu_id`=0;
UPDATE `creature_template` SET `gossip_menu_id`=6180009 WHERE `entry` IN (14531) AND `gossip_menu_id`=0;
DELETE FROM `conditions` WHERE `condition_entry` IN (6180010,6180011,6180013,6180014,6180015,6180017,6180018,6180019,6180020,6180021,6180022,6180025,6180026,6180027);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(6180010,9,5126,1,0,0,0),
(6180011,5,589,4,0,0,0),
(6180013,1016,14535,0,0,0,0),
(6180014,9,7636,1,0,0,0),
(6180015,15,60,1,0,0,0),
(6180017,2,51636,1,0,0,0),
(6180018,-1,6180015,96,6180017,0,0),
(6180019,-2,6180014,6180018,0,0,0),
(6180020,-1,11000085,96,0,0,1),
(6180021,1038,24,2,0,0,0),
(6180022,1076,2,40,0,35,0),
(6180025,-1,6180013,999,0,0,0),
(6180026,23,12384,1,0,0,1),
(6180027,-1,6180012,6180026,0,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (6180040,6180041,6180042,6180043,6180044,6180045);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(6180040,14531,6180020,4,0,100,0,0,0,0,0,6180040,0,0,'Artorius - attacked by anyone but a player hunter: The Cleaner, then gone'),
(6180041,14531,6180022,0,0,100,129,0,0,1000,1000,6180040,0,0,'Artorius - two fighting players within 40 yd: The Cleaner, then gone'),
(6180042,14531,6180013,0,0,100,137,5000,8000,15000,20000,6180042,0,0,'Artorius the Doombringer - Demonic Frenzy at 5-8 s, then 15-20 s'),
(6180043,14531,6180013,0,0,100,129,7500,7500,7500,7500,6180043,0,0,'Artorius the Doombringer - Demonic Doom every 7.5 s'),
(6180044,14531,6180025,38,0,100,128,0,0,0,0,6180044,0,0,'Artorius the Doombringer - 20 min after the change, out of combat: gone'),
(6180045,14531,0,6,0,100,0,0,0,0,0,6180045,0,0,'Artorius - dies: home back to his spawn');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (6180040,6180042,6180043,6180044,6180045);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(6180040,0,0,34,0,0,0,0,0,0,0,0,0,0,0,0,7909.7099609375,-4598.669921875,710.0079956054688,0.6060130000114441,0,'Artorius - home back to his spawn (winterspring.cpp:254)'),
(6180040,0,1,10,14503,1200000,0,0,0,0,0,0,262144,0,0,1,0,0,0,0,0,'Artorius - The Cleaner on his spot, timed or dead 20 min, attacks the invoker or victim (winterspring.cpp:258-271)'),
(6180040,0,2,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius - gone, back at his respawn time (winterspring.cpp:278)'),
(6180042,0,0,15,23257,0,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Artorius the Doombringer - Demonic Frenzy on himself (winterspring.cpp:335)'),
(6180043,0,0,15,23298,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,6180021,'Artorius the Doombringer - Demonic Doom on his victim within 25 yd (winterspring.cpp:346-347)'),
(6180044,0,0,34,0,0,0,0,0,0,0,0,0,0,0,0,7909.7099609375,-4598.669921875,710.0079956054688,0.6060130000114441,0,'Artorius the Doombringer - home back to his spawn (winterspring.cpp:254)'),
(6180044,0,1,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius the Doombringer - gone, no Cleaner (winterspring.cpp:321, :278)'),
(6180045,0,0,34,0,0,0,0,0,0,0,0,0,0,0,0,7909.7099609375,-4598.669921875,710.0079956054688,0.6060130000114441,0,'Artorius - dead: home back to his spawn, where he comes back (winterspring.cpp:249)');
DELETE FROM `gossip_menu` WHERE (`entry`=6180001 AND `text_id`=3758) OR (`entry`=6180002 AND `text_id`=3759) OR (`entry`=6180003 AND `text_id`=3760) OR (`entry`=6180004 AND `text_id`=3761) OR (`entry`=6180005 AND `text_id`=3762) OR (`entry`=6180006 AND `text_id`=3763) OR (`entry`=6180007 AND `text_id`=3854) OR (`entry`=6180008 AND `text_id`=3375) OR (`entry`=6180008 AND `text_id`=3377) OR (`entry`=6180009 AND `text_id`=7045);
INSERT INTO `gossip_menu` (`entry`,`text_id`,`script_id`,`condition_id`) VALUES
(6180001,3758,0,0),
(6180002,3759,0,0),
(6180003,3760,0,0),
(6180004,3761,0,0),
(6180005,3762,0,0),
(6180006,3763,0,0),
(6180007,3854,0,0),
(6180008,3375,0,0),
(6180008,3377,0,6180012),
(6180009,7045,0,0);
DELETE FROM `gossip_menu_option` WHERE (`menu_id`=6180001 AND `id`=0) OR (`menu_id`=6180002 AND `id`=0) OR (`menu_id`=6180003 AND `id`=0) OR (`menu_id`=6180004 AND `id`=0) OR (`menu_id`=6180005 AND `id`=0) OR (`menu_id`=6180006 AND `id`=0) OR (`menu_id`=6180007 AND `id`=0) OR (`menu_id`=6180008 AND `id`=0) OR (`menu_id`=6180009 AND `id`=0);
INSERT INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
(6180001,0,0,'Talk to me',0,1,1,6180002,0,0,0,0,NULL,0,6180010),
(6180002,0,0,'What do you do here?',0,1,1,6180003,0,0,0,0,NULL,0,0),
(6180003,0,0,'I can help you',0,1,1,6180004,0,0,0,0,NULL,0,0),
(6180004,0,0,'What deal?',0,1,1,6180005,0,0,0,0,NULL,0,0),
(6180005,0,0,'Then what happened?',0,1,1,6180006,0,0,0,0,NULL,0,0),
(6180006,0,0,'He is not safe, i\'ll make sure of that.',0,1,1,-1,0,6180030,0,0,NULL,0,0),
(6180007,0,1,'I want to browse your goods.',3370,3,4,0,0,0,0,0,NULL,0,6180011),
(6180008,0,0,'I\'d like you to make me a new Cache of Mau\'ari please.',0,1,1,-1,0,6180031,0,0,NULL,0,6180027),
(6180009,0,0,'Show me your real face, demon.',0,1,1,-1,0,6180032,0,0,NULL,0,6180019);
DELETE FROM `gossip_scripts` WHERE `id` IN (6180030,6180031,6180032);
INSERT INTO `gossip_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(6180030,0,0,7,5126,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Lorax - 5126 done for the player, no distance (winterspring.cpp:79)'),
(6180031,0,0,15,16351,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Witch Doctor Mau\'ari - casts Cache of Mau\'ari on the player (winterspring.cpp:135)'),
(6180032,0,0,2,147,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius - no npc flags (winterspring.cpp:232)'),
(6180032,0,1,20,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius - stops on his path (winterspring.cpp:230-231)'),
(6180032,5,0,1,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius - roars after 5 s (winterspring.cpp:299)'),
(6180032,10,0,27,14535,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius - becomes the Doombringer after 10 s (winterspring.cpp:220)'),
(6180032,10,1,34,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius the Doombringer - home on the spot (winterspring.cpp:221)'),
(6180032,10,2,67,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius the Doombringer - idle from now on (winterspring.cpp:222-223)'),
(6180032,10,3,115,6180044,1200000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Artorius the Doombringer - his 20 min despawn starts (winterspring.cpp:207-208)');
UPDATE `creature_template` SET `gossip_menu_id`=6180001 WHERE `entry` IN (10918) AND `gossip_menu_id`=0;
UPDATE `creature_template` SET `gossip_menu_id`=6180007 WHERE `entry` IN (10618) AND `gossip_menu_id`=0;
UPDATE `creature_template` SET `gossip_menu_id`=6180008 WHERE `entry` IN (10307) AND `gossip_menu_id`=0;
UPDATE `creature_template` SET `gossip_menu_id`=6180009 WHERE `entry` IN (14531) AND `gossip_menu_id`=0;
