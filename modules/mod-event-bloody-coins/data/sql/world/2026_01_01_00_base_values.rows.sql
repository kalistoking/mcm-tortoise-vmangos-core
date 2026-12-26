-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
DELETE FROM `broadcast_text` WHERE `entry` IN (5501631);
INSERT INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
(5501631,'Not enough Bloody Coins.','Not enough Bloody Coins.',0,0,0,0,0,0,0,0,0);
DELETE FROM `conditions` WHERE `condition_entry` IN (5501603,5501604,5501605,5501606);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5501603,2,50015,1,0,0,0),
(5501604,2,50015,3,0,0,0),
(5501605,2,50015,1,0,0,1),
(5501606,2,50015,3,0,0,1);
DELETE FROM `gossip_menu` WHERE (`entry`=5501601 AND `text_id`=90316) OR (`entry`=5501602 AND `text_id`=90004);
INSERT INTO `gossip_menu` (`entry`,`text_id`,`script_id`,`condition_id`) VALUES
(5501601,90316,0,0),
(5501602,90004,0,0);
DELETE FROM `gossip_menu_option` WHERE (`menu_id`=5501601 AND `id`=0) OR (`menu_id`=5501601 AND `id`=1) OR (`menu_id`=5501601 AND `id`=2) OR (`menu_id`=5501601 AND `id`=3) OR (`menu_id`=5501601 AND `id`=4) OR (`menu_id`=5501601 AND `id`=5) OR (`menu_id`=5501602 AND `id`=0);
INSERT INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
(5501601,0,3,'Speed (15 seconds): 1 Bloody Coin',0,1,1,0,0,5501611,0,0,'',0,0),
(5501601,1,3,'Stamina (30 minutes): 3 Bloody Coins',0,1,1,0,0,5501612,0,0,'',0,0),
(5501601,2,3,'Intellect (30 minutes): 3 Bloody Coins',0,1,1,0,0,5501613,0,0,'',0,0),
(5501601,3,3,'Agility (30 minutes): 3 Bloody Coins',0,1,1,0,0,5501614,0,0,'',0,0),
(5501601,4,3,'Strength (30 minutes): 3 Bloody Coins',0,1,1,0,0,5501615,0,0,'',0,0),
(5501601,5,3,'Spirit (30 minutes): 3 Bloody Coins',0,1,1,0,0,5501616,0,0,'',0,0),
(5501602,0,0,'Take me to the arena!',0,1,1,0,0,5501621,0,0,'',0,0);
DELETE FROM `gossip_scripts` WHERE `id` IN (5501611,5501612,5501613,5501614,5501615,5501616,5501621);
INSERT INTO `gossip_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5501611,0,0,0,11,0,0,0,0,0,0,0,5501631,0,0,0,0,0,0,0,5501605,'Trixy Gollavix - Speed: no coin, the notification to the player'),
(5501611,0,1,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5501605,'Trixy Gollavix - Speed: no coin, the window closes'),
(5501611,0,2,32,5501603,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Speed: no coin, nothing more'),
(5501611,0,3,40,50015,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Speed: 1 Bloody Coin taken'),
(5501611,0,4,15,14867,6,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Speed: Trixy casts her visual on herself'),
(5501611,0,5,15,2379,2,0,0,0,0,0,5,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Speed: the player casts the buff on himself'),
(5501611,0,6,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Speed: the window closes'),
(5501612,0,0,0,11,0,0,0,0,0,0,0,5501631,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Stamina: fewer than 3 coins, the notification to the player'),
(5501612,0,1,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Stamina: fewer than 3 coins, the window closes'),
(5501612,0,2,32,5501604,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Stamina: fewer than 3 coins, nothing more'),
(5501612,0,3,40,50015,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Stamina: 3 Bloody Coins taken'),
(5501612,0,4,15,14867,6,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Stamina: Trixy casts her visual on herself'),
(5501612,0,5,15,12178,2,0,0,0,0,0,5,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Stamina: the player casts the buff on himself'),
(5501612,0,6,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Stamina: the window closes'),
(5501613,0,0,0,11,0,0,0,0,0,0,0,5501631,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Intellect: fewer than 3 coins, the notification to the player'),
(5501613,0,1,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Intellect: fewer than 3 coins, the window closes'),
(5501613,0,2,32,5501604,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Intellect: fewer than 3 coins, nothing more'),
(5501613,0,3,40,50015,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Intellect: 3 Bloody Coins taken'),
(5501613,0,4,15,14867,6,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Intellect: Trixy casts her visual on herself'),
(5501613,0,5,15,12176,2,0,0,0,0,0,5,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Intellect: the player casts the buff on himself'),
(5501613,0,6,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Intellect: the window closes'),
(5501614,0,0,0,11,0,0,0,0,0,0,0,5501631,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Agility: fewer than 3 coins, the notification to the player'),
(5501614,0,1,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Agility: fewer than 3 coins, the window closes'),
(5501614,0,2,32,5501604,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Agility: fewer than 3 coins, nothing more'),
(5501614,0,3,40,50015,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Agility: 3 Bloody Coins taken'),
(5501614,0,4,15,14867,6,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Agility: Trixy casts her visual on herself'),
(5501614,0,5,15,12174,2,0,0,0,0,0,5,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Agility: the player casts the buff on himself'),
(5501614,0,6,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Agility: the window closes'),
(5501615,0,0,0,11,0,0,0,0,0,0,0,5501631,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Strength: fewer than 3 coins, the notification to the player'),
(5501615,0,1,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Strength: fewer than 3 coins, the window closes'),
(5501615,0,2,32,5501604,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Strength: fewer than 3 coins, nothing more'),
(5501615,0,3,40,50015,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Strength: 3 Bloody Coins taken'),
(5501615,0,4,15,14867,6,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Strength: Trixy casts her visual on herself'),
(5501615,0,5,15,12179,2,0,0,0,0,0,5,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Strength: the player casts the buff on himself'),
(5501615,0,6,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Strength: the window closes'),
(5501616,0,0,0,11,0,0,0,0,0,0,0,5501631,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Spirit: fewer than 3 coins, the notification to the player'),
(5501616,0,1,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Spirit: fewer than 3 coins, the window closes'),
(5501616,0,2,32,5501604,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Spirit: fewer than 3 coins, nothing more'),
(5501616,0,3,40,50015,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Spirit: 3 Bloody Coins taken'),
(5501616,0,4,15,14867,6,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Spirit: Trixy casts her visual on herself'),
(5501616,0,5,15,12177,2,0,0,0,0,0,5,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Spirit: the player casts the buff on himself'),
(5501616,0,6,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Spirit: the window closes'),
(5501621,0,0,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Fight Promoter - the window closes'),
(5501621,0,1,6,0,0,0,0,0,0,0,1,0,0,0,0,-13233.0595703125,218.7136688232422,31.868228912353516,1.0795249938964844,0,'Fight Promoter - the player goes to the Gurubashi Arena');
UPDATE `creature_template` SET `gossip_menu_id`=5501601 WHERE `entry` IN (50015) AND `gossip_menu_id`=0;
UPDATE `creature_template` SET `gossip_menu_id`=5501602 WHERE `entry` IN (80926,80927) AND `gossip_menu_id`=0;
DELETE FROM `broadcast_text` WHERE `entry` IN (5501631);
INSERT INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
(5501631,'Not enough Bloody Coins.','Not enough Bloody Coins.',0,0,0,0,0,0,0,0,0);
DELETE FROM `conditions` WHERE `condition_entry` IN (5501603,5501604,5501605,5501606);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5501603,2,50015,1,0,0,0),
(5501604,2,50015,3,0,0,0),
(5501605,2,50015,1,0,0,1),
(5501606,2,50015,3,0,0,1);
DELETE FROM `gossip_menu` WHERE (`entry`=5501601 AND `text_id`=90316) OR (`entry`=5501602 AND `text_id`=90004);
INSERT INTO `gossip_menu` (`entry`,`text_id`,`script_id`,`condition_id`) VALUES
(5501601,90316,0,0),
(5501602,90004,0,0);
DELETE FROM `gossip_menu_option` WHERE (`menu_id`=5501601 AND `id`=0) OR (`menu_id`=5501601 AND `id`=1) OR (`menu_id`=5501601 AND `id`=2) OR (`menu_id`=5501601 AND `id`=3) OR (`menu_id`=5501601 AND `id`=4) OR (`menu_id`=5501601 AND `id`=5) OR (`menu_id`=5501602 AND `id`=0);
INSERT INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
(5501601,0,3,'Speed (15 seconds): 1 Bloody Coin',0,1,1,0,0,5501611,0,0,'',0,0),
(5501601,1,3,'Stamina (30 minutes): 3 Bloody Coins',0,1,1,0,0,5501612,0,0,'',0,0),
(5501601,2,3,'Intellect (30 minutes): 3 Bloody Coins',0,1,1,0,0,5501613,0,0,'',0,0),
(5501601,3,3,'Agility (30 minutes): 3 Bloody Coins',0,1,1,0,0,5501614,0,0,'',0,0),
(5501601,4,3,'Strength (30 minutes): 3 Bloody Coins',0,1,1,0,0,5501615,0,0,'',0,0),
(5501601,5,3,'Spirit (30 minutes): 3 Bloody Coins',0,1,1,0,0,5501616,0,0,'',0,0),
(5501602,0,0,'Take me to the arena!',0,1,1,0,0,5501621,0,0,'',0,0);
DELETE FROM `gossip_scripts` WHERE `id` IN (5501611,5501612,5501613,5501614,5501615,5501616,5501621);
INSERT INTO `gossip_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5501611,0,0,0,11,0,0,0,0,0,0,0,5501631,0,0,0,0,0,0,0,5501605,'Trixy Gollavix - Speed: no coin, the notification to the player'),
(5501611,0,1,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5501605,'Trixy Gollavix - Speed: no coin, the window closes'),
(5501611,0,2,32,5501603,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Speed: no coin, nothing more'),
(5501611,0,3,40,50015,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Speed: 1 Bloody Coin taken'),
(5501611,0,4,15,14867,6,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Speed: Trixy casts her visual on herself'),
(5501611,0,5,15,2379,2,0,0,0,0,0,5,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Speed: the player casts the buff on himself'),
(5501611,0,6,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Speed: the window closes'),
(5501612,0,0,0,11,0,0,0,0,0,0,0,5501631,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Stamina: fewer than 3 coins, the notification to the player'),
(5501612,0,1,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Stamina: fewer than 3 coins, the window closes'),
(5501612,0,2,32,5501604,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Stamina: fewer than 3 coins, nothing more'),
(5501612,0,3,40,50015,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Stamina: 3 Bloody Coins taken'),
(5501612,0,4,15,14867,6,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Stamina: Trixy casts her visual on herself'),
(5501612,0,5,15,12178,2,0,0,0,0,0,5,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Stamina: the player casts the buff on himself'),
(5501612,0,6,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Stamina: the window closes'),
(5501613,0,0,0,11,0,0,0,0,0,0,0,5501631,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Intellect: fewer than 3 coins, the notification to the player'),
(5501613,0,1,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Intellect: fewer than 3 coins, the window closes'),
(5501613,0,2,32,5501604,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Intellect: fewer than 3 coins, nothing more'),
(5501613,0,3,40,50015,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Intellect: 3 Bloody Coins taken'),
(5501613,0,4,15,14867,6,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Intellect: Trixy casts her visual on herself'),
(5501613,0,5,15,12176,2,0,0,0,0,0,5,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Intellect: the player casts the buff on himself'),
(5501613,0,6,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Intellect: the window closes'),
(5501614,0,0,0,11,0,0,0,0,0,0,0,5501631,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Agility: fewer than 3 coins, the notification to the player'),
(5501614,0,1,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Agility: fewer than 3 coins, the window closes'),
(5501614,0,2,32,5501604,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Agility: fewer than 3 coins, nothing more'),
(5501614,0,3,40,50015,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Agility: 3 Bloody Coins taken'),
(5501614,0,4,15,14867,6,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Agility: Trixy casts her visual on herself'),
(5501614,0,5,15,12174,2,0,0,0,0,0,5,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Agility: the player casts the buff on himself'),
(5501614,0,6,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Agility: the window closes'),
(5501615,0,0,0,11,0,0,0,0,0,0,0,5501631,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Strength: fewer than 3 coins, the notification to the player'),
(5501615,0,1,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Strength: fewer than 3 coins, the window closes'),
(5501615,0,2,32,5501604,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Strength: fewer than 3 coins, nothing more'),
(5501615,0,3,40,50015,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Strength: 3 Bloody Coins taken'),
(5501615,0,4,15,14867,6,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Strength: Trixy casts her visual on herself'),
(5501615,0,5,15,12179,2,0,0,0,0,0,5,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Strength: the player casts the buff on himself'),
(5501615,0,6,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Strength: the window closes'),
(5501616,0,0,0,11,0,0,0,0,0,0,0,5501631,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Spirit: fewer than 3 coins, the notification to the player'),
(5501616,0,1,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Spirit: fewer than 3 coins, the window closes'),
(5501616,0,2,32,5501604,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Spirit: fewer than 3 coins, nothing more'),
(5501616,0,3,40,50015,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Spirit: 3 Bloody Coins taken'),
(5501616,0,4,15,14867,6,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Spirit: Trixy casts her visual on herself'),
(5501616,0,5,15,12177,2,0,0,0,0,0,5,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Spirit: the player casts the buff on himself'),
(5501616,0,6,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Spirit: the window closes'),
(5501621,0,0,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Fight Promoter - the window closes'),
(5501621,0,1,6,0,0,0,0,0,0,0,1,0,0,0,0,-13233.0595703125,218.7136688232422,31.868228912353516,1.0795249938964844,0,'Fight Promoter - the player goes to the Gurubashi Arena');
UPDATE `creature_template` SET `gossip_menu_id`=5501601 WHERE `entry` IN (50015) AND `gossip_menu_id`=0;
UPDATE `creature_template` SET `gossip_menu_id`=5501602 WHERE `entry` IN (80926,80927) AND `gossip_menu_id`=0;
DELETE FROM `broadcast_text` WHERE `entry` IN (5501631);
INSERT INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
(5501631,'Not enough Bloody Coins.','Not enough Bloody Coins.',0,0,0,0,0,0,0,0,0);
DELETE FROM `conditions` WHERE `condition_entry` IN (5501603,5501604,5501605,5501606);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5501603,2,50015,1,0,0,0),
(5501604,2,50015,3,0,0,0),
(5501605,2,50015,1,0,0,1),
(5501606,2,50015,3,0,0,1);
DELETE FROM `gossip_menu` WHERE (`entry`=5501601 AND `text_id`=90316) OR (`entry`=5501602 AND `text_id`=90004);
INSERT INTO `gossip_menu` (`entry`,`text_id`,`script_id`,`condition_id`) VALUES
(5501601,90316,0,0),
(5501602,90004,0,0);
DELETE FROM `gossip_menu_option` WHERE (`menu_id`=5501601 AND `id`=0) OR (`menu_id`=5501601 AND `id`=1) OR (`menu_id`=5501601 AND `id`=2) OR (`menu_id`=5501601 AND `id`=3) OR (`menu_id`=5501601 AND `id`=4) OR (`menu_id`=5501601 AND `id`=5) OR (`menu_id`=5501602 AND `id`=0);
INSERT INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
(5501601,0,3,'Speed (15 seconds): 1 Bloody Coin',0,1,1,0,0,5501611,0,0,'',0,0),
(5501601,1,3,'Stamina (30 minutes): 3 Bloody Coins',0,1,1,0,0,5501612,0,0,'',0,0),
(5501601,2,3,'Intellect (30 minutes): 3 Bloody Coins',0,1,1,0,0,5501613,0,0,'',0,0),
(5501601,3,3,'Agility (30 minutes): 3 Bloody Coins',0,1,1,0,0,5501614,0,0,'',0,0),
(5501601,4,3,'Strength (30 minutes): 3 Bloody Coins',0,1,1,0,0,5501615,0,0,'',0,0),
(5501601,5,3,'Spirit (30 minutes): 3 Bloody Coins',0,1,1,0,0,5501616,0,0,'',0,0),
(5501602,0,0,'Take me to the arena!',0,1,1,0,0,5501621,0,0,'',0,0);
DELETE FROM `gossip_scripts` WHERE `id` IN (5501611,5501612,5501613,5501614,5501615,5501616,5501621);
INSERT INTO `gossip_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5501611,0,0,0,11,0,0,0,0,0,0,0,5501631,0,0,0,0,0,0,0,5501605,'Trixy Gollavix - Speed: no coin, the notification to the player'),
(5501611,0,1,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5501605,'Trixy Gollavix - Speed: no coin, the window closes'),
(5501611,0,2,32,5501603,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Speed: no coin, nothing more'),
(5501611,0,3,40,50015,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Speed: 1 Bloody Coin taken'),
(5501611,0,4,15,14867,6,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Speed: Trixy casts her visual on herself'),
(5501611,0,5,15,2379,2,0,0,0,0,0,5,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Speed: the player casts the buff on himself'),
(5501611,0,6,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Speed: the window closes'),
(5501612,0,0,0,11,0,0,0,0,0,0,0,5501631,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Stamina: fewer than 3 coins, the notification to the player'),
(5501612,0,1,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Stamina: fewer than 3 coins, the window closes'),
(5501612,0,2,32,5501604,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Stamina: fewer than 3 coins, nothing more'),
(5501612,0,3,40,50015,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Stamina: 3 Bloody Coins taken'),
(5501612,0,4,15,14867,6,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Stamina: Trixy casts her visual on herself'),
(5501612,0,5,15,12178,2,0,0,0,0,0,5,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Stamina: the player casts the buff on himself'),
(5501612,0,6,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Stamina: the window closes'),
(5501613,0,0,0,11,0,0,0,0,0,0,0,5501631,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Intellect: fewer than 3 coins, the notification to the player'),
(5501613,0,1,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Intellect: fewer than 3 coins, the window closes'),
(5501613,0,2,32,5501604,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Intellect: fewer than 3 coins, nothing more'),
(5501613,0,3,40,50015,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Intellect: 3 Bloody Coins taken'),
(5501613,0,4,15,14867,6,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Intellect: Trixy casts her visual on herself'),
(5501613,0,5,15,12176,2,0,0,0,0,0,5,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Intellect: the player casts the buff on himself'),
(5501613,0,6,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Intellect: the window closes'),
(5501614,0,0,0,11,0,0,0,0,0,0,0,5501631,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Agility: fewer than 3 coins, the notification to the player'),
(5501614,0,1,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Agility: fewer than 3 coins, the window closes'),
(5501614,0,2,32,5501604,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Agility: fewer than 3 coins, nothing more'),
(5501614,0,3,40,50015,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Agility: 3 Bloody Coins taken'),
(5501614,0,4,15,14867,6,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Agility: Trixy casts her visual on herself'),
(5501614,0,5,15,12174,2,0,0,0,0,0,5,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Agility: the player casts the buff on himself'),
(5501614,0,6,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Agility: the window closes'),
(5501615,0,0,0,11,0,0,0,0,0,0,0,5501631,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Strength: fewer than 3 coins, the notification to the player'),
(5501615,0,1,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Strength: fewer than 3 coins, the window closes'),
(5501615,0,2,32,5501604,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Strength: fewer than 3 coins, nothing more'),
(5501615,0,3,40,50015,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Strength: 3 Bloody Coins taken'),
(5501615,0,4,15,14867,6,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Strength: Trixy casts her visual on herself'),
(5501615,0,5,15,12179,2,0,0,0,0,0,5,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Strength: the player casts the buff on himself'),
(5501615,0,6,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Strength: the window closes'),
(5501616,0,0,0,11,0,0,0,0,0,0,0,5501631,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Spirit: fewer than 3 coins, the notification to the player'),
(5501616,0,1,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Spirit: fewer than 3 coins, the window closes'),
(5501616,0,2,32,5501604,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Spirit: fewer than 3 coins, nothing more'),
(5501616,0,3,40,50015,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Spirit: 3 Bloody Coins taken'),
(5501616,0,4,15,14867,6,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Spirit: Trixy casts her visual on herself'),
(5501616,0,5,15,12177,2,0,0,0,0,0,5,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Spirit: the player casts the buff on himself'),
(5501616,0,6,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Spirit: the window closes'),
(5501621,0,0,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Fight Promoter - the window closes'),
(5501621,0,1,6,0,0,0,0,0,0,0,1,0,0,0,0,-13233.0595703125,218.7136688232422,31.868228912353516,1.0795249938964844,0,'Fight Promoter - the player goes to the Gurubashi Arena');
UPDATE `creature_template` SET `gossip_menu_id`=5501601 WHERE `entry` IN (50015) AND `gossip_menu_id`=0;
UPDATE `creature_template` SET `gossip_menu_id`=5501602 WHERE `entry` IN (80926,80927) AND `gossip_menu_id`=0;
DELETE FROM `broadcast_text` WHERE `entry` IN (5501631);
INSERT INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
(5501631,'Not enough Bloody Coins.','Not enough Bloody Coins.',0,0,0,0,0,0,0,0,0);
DELETE FROM `conditions` WHERE `condition_entry` IN (5501603,5501604,5501605,5501606);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5501603,2,50015,1,0,0,0),
(5501604,2,50015,3,0,0,0),
(5501605,2,50015,1,0,0,1),
(5501606,2,50015,3,0,0,1);
DELETE FROM `gossip_menu` WHERE (`entry`=5501601 AND `text_id`=90316) OR (`entry`=5501602 AND `text_id`=90004);
INSERT INTO `gossip_menu` (`entry`,`text_id`,`script_id`,`condition_id`) VALUES
(5501601,90316,0,0),
(5501602,90004,0,0);
DELETE FROM `gossip_menu_option` WHERE (`menu_id`=5501601 AND `id`=0) OR (`menu_id`=5501601 AND `id`=1) OR (`menu_id`=5501601 AND `id`=2) OR (`menu_id`=5501601 AND `id`=3) OR (`menu_id`=5501601 AND `id`=4) OR (`menu_id`=5501601 AND `id`=5) OR (`menu_id`=5501602 AND `id`=0);
INSERT INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
(5501601,0,3,'Speed (15 seconds): 1 Bloody Coin',0,1,1,0,0,5501611,0,0,'',0,0),
(5501601,1,3,'Stamina (30 minutes): 3 Bloody Coins',0,1,1,0,0,5501612,0,0,'',0,0),
(5501601,2,3,'Intellect (30 minutes): 3 Bloody Coins',0,1,1,0,0,5501613,0,0,'',0,0),
(5501601,3,3,'Agility (30 minutes): 3 Bloody Coins',0,1,1,0,0,5501614,0,0,'',0,0),
(5501601,4,3,'Strength (30 minutes): 3 Bloody Coins',0,1,1,0,0,5501615,0,0,'',0,0),
(5501601,5,3,'Spirit (30 minutes): 3 Bloody Coins',0,1,1,0,0,5501616,0,0,'',0,0),
(5501602,0,0,'Take me to the arena!',0,1,1,0,0,5501621,0,0,'',0,0);
DELETE FROM `gossip_scripts` WHERE `id` IN (5501611,5501612,5501613,5501614,5501615,5501616,5501621);
INSERT INTO `gossip_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5501611,0,0,0,11,0,0,0,0,0,0,0,5501631,0,0,0,0,0,0,0,5501605,'Trixy Gollavix - Speed: no coin, the notification to the player'),
(5501611,0,1,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5501605,'Trixy Gollavix - Speed: no coin, the window closes'),
(5501611,0,2,32,5501603,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Speed: no coin, nothing more'),
(5501611,0,3,40,50015,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Speed: 1 Bloody Coin taken'),
(5501611,0,4,15,14867,6,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Speed: Trixy casts her visual on herself'),
(5501611,0,5,15,2379,2,0,0,0,0,0,5,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Speed: the player casts the buff on himself'),
(5501611,0,6,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Speed: the window closes'),
(5501612,0,0,0,11,0,0,0,0,0,0,0,5501631,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Stamina: fewer than 3 coins, the notification to the player'),
(5501612,0,1,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Stamina: fewer than 3 coins, the window closes'),
(5501612,0,2,32,5501604,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Stamina: fewer than 3 coins, nothing more'),
(5501612,0,3,40,50015,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Stamina: 3 Bloody Coins taken'),
(5501612,0,4,15,14867,6,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Stamina: Trixy casts her visual on herself'),
(5501612,0,5,15,12178,2,0,0,0,0,0,5,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Stamina: the player casts the buff on himself'),
(5501612,0,6,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Stamina: the window closes'),
(5501613,0,0,0,11,0,0,0,0,0,0,0,5501631,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Intellect: fewer than 3 coins, the notification to the player'),
(5501613,0,1,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Intellect: fewer than 3 coins, the window closes'),
(5501613,0,2,32,5501604,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Intellect: fewer than 3 coins, nothing more'),
(5501613,0,3,40,50015,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Intellect: 3 Bloody Coins taken'),
(5501613,0,4,15,14867,6,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Intellect: Trixy casts her visual on herself'),
(5501613,0,5,15,12176,2,0,0,0,0,0,5,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Intellect: the player casts the buff on himself'),
(5501613,0,6,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Intellect: the window closes'),
(5501614,0,0,0,11,0,0,0,0,0,0,0,5501631,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Agility: fewer than 3 coins, the notification to the player'),
(5501614,0,1,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Agility: fewer than 3 coins, the window closes'),
(5501614,0,2,32,5501604,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Agility: fewer than 3 coins, nothing more'),
(5501614,0,3,40,50015,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Agility: 3 Bloody Coins taken'),
(5501614,0,4,15,14867,6,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Agility: Trixy casts her visual on herself'),
(5501614,0,5,15,12174,2,0,0,0,0,0,5,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Agility: the player casts the buff on himself'),
(5501614,0,6,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Agility: the window closes'),
(5501615,0,0,0,11,0,0,0,0,0,0,0,5501631,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Strength: fewer than 3 coins, the notification to the player'),
(5501615,0,1,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Strength: fewer than 3 coins, the window closes'),
(5501615,0,2,32,5501604,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Strength: fewer than 3 coins, nothing more'),
(5501615,0,3,40,50015,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Strength: 3 Bloody Coins taken'),
(5501615,0,4,15,14867,6,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Strength: Trixy casts her visual on herself'),
(5501615,0,5,15,12179,2,0,0,0,0,0,5,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Strength: the player casts the buff on himself'),
(5501615,0,6,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Strength: the window closes'),
(5501616,0,0,0,11,0,0,0,0,0,0,0,5501631,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Spirit: fewer than 3 coins, the notification to the player'),
(5501616,0,1,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Spirit: fewer than 3 coins, the window closes'),
(5501616,0,2,32,5501604,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Spirit: fewer than 3 coins, nothing more'),
(5501616,0,3,40,50015,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Spirit: 3 Bloody Coins taken'),
(5501616,0,4,15,14867,6,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Spirit: Trixy casts her visual on herself'),
(5501616,0,5,15,12177,2,0,0,0,0,0,5,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Spirit: the player casts the buff on himself'),
(5501616,0,6,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Spirit: the window closes'),
(5501621,0,0,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Fight Promoter - the window closes'),
(5501621,0,1,6,0,0,0,0,0,0,0,1,0,0,0,0,-13233.0595703125,218.7136688232422,31.868228912353516,1.0795249938964844,0,'Fight Promoter - the player goes to the Gurubashi Arena');
UPDATE `creature_template` SET `gossip_menu_id`=5501601 WHERE `entry` IN (50015) AND `gossip_menu_id`=0;
UPDATE `creature_template` SET `gossip_menu_id`=5501602 WHERE `entry` IN (80926,80927) AND `gossip_menu_id`=0;
DELETE FROM `broadcast_text` WHERE `entry` IN (5501631);
INSERT INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
(5501631,'Not enough Bloody Coins.','Not enough Bloody Coins.',0,0,0,0,0,0,0,0,0);
DELETE FROM `conditions` WHERE `condition_entry` IN (5501603,5501604,5501605,5501606);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5501603,2,50015,1,0,0,0),
(5501604,2,50015,3,0,0,0),
(5501605,2,50015,1,0,0,1),
(5501606,2,50015,3,0,0,1);
DELETE FROM `gossip_menu` WHERE (`entry`=5501601 AND `text_id`=90316) OR (`entry`=5501602 AND `text_id`=90004);
INSERT INTO `gossip_menu` (`entry`,`text_id`,`script_id`,`condition_id`) VALUES
(5501601,90316,0,0),
(5501602,90004,0,0);
DELETE FROM `gossip_menu_option` WHERE (`menu_id`=5501601 AND `id`=0) OR (`menu_id`=5501601 AND `id`=1) OR (`menu_id`=5501601 AND `id`=2) OR (`menu_id`=5501601 AND `id`=3) OR (`menu_id`=5501601 AND `id`=4) OR (`menu_id`=5501601 AND `id`=5) OR (`menu_id`=5501602 AND `id`=0);
INSERT INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
(5501601,0,3,'Speed (15 seconds): 1 Bloody Coin',0,1,1,0,0,5501611,0,0,'',0,0),
(5501601,1,3,'Stamina (30 minutes): 3 Bloody Coins',0,1,1,0,0,5501612,0,0,'',0,0),
(5501601,2,3,'Intellect (30 minutes): 3 Bloody Coins',0,1,1,0,0,5501613,0,0,'',0,0),
(5501601,3,3,'Agility (30 minutes): 3 Bloody Coins',0,1,1,0,0,5501614,0,0,'',0,0),
(5501601,4,3,'Strength (30 minutes): 3 Bloody Coins',0,1,1,0,0,5501615,0,0,'',0,0),
(5501601,5,3,'Spirit (30 minutes): 3 Bloody Coins',0,1,1,0,0,5501616,0,0,'',0,0),
(5501602,0,0,'Take me to the arena!',0,1,1,0,0,5501621,0,0,'',0,0);
DELETE FROM `gossip_scripts` WHERE `id` IN (5501611,5501612,5501613,5501614,5501615,5501616,5501621);
INSERT INTO `gossip_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5501611,0,0,0,11,0,0,0,0,0,0,0,5501631,0,0,0,0,0,0,0,5501605,'Trixy Gollavix - Speed: no coin, the notification to the player'),
(5501611,0,1,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5501605,'Trixy Gollavix - Speed: no coin, the window closes'),
(5501611,0,2,32,5501603,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Speed: no coin, nothing more'),
(5501611,0,3,40,50015,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Speed: 1 Bloody Coin taken'),
(5501611,0,4,15,14867,6,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Speed: Trixy casts her visual on herself'),
(5501611,0,5,15,2379,2,0,0,0,0,0,5,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Speed: the player casts the buff on himself'),
(5501611,0,6,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Speed: the window closes'),
(5501612,0,0,0,11,0,0,0,0,0,0,0,5501631,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Stamina: fewer than 3 coins, the notification to the player'),
(5501612,0,1,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Stamina: fewer than 3 coins, the window closes'),
(5501612,0,2,32,5501604,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Stamina: fewer than 3 coins, nothing more'),
(5501612,0,3,40,50015,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Stamina: 3 Bloody Coins taken'),
(5501612,0,4,15,14867,6,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Stamina: Trixy casts her visual on herself'),
(5501612,0,5,15,12178,2,0,0,0,0,0,5,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Stamina: the player casts the buff on himself'),
(5501612,0,6,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Stamina: the window closes'),
(5501613,0,0,0,11,0,0,0,0,0,0,0,5501631,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Intellect: fewer than 3 coins, the notification to the player'),
(5501613,0,1,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Intellect: fewer than 3 coins, the window closes'),
(5501613,0,2,32,5501604,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Intellect: fewer than 3 coins, nothing more'),
(5501613,0,3,40,50015,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Intellect: 3 Bloody Coins taken'),
(5501613,0,4,15,14867,6,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Intellect: Trixy casts her visual on herself'),
(5501613,0,5,15,12176,2,0,0,0,0,0,5,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Intellect: the player casts the buff on himself'),
(5501613,0,6,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Intellect: the window closes'),
(5501614,0,0,0,11,0,0,0,0,0,0,0,5501631,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Agility: fewer than 3 coins, the notification to the player'),
(5501614,0,1,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Agility: fewer than 3 coins, the window closes'),
(5501614,0,2,32,5501604,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Agility: fewer than 3 coins, nothing more'),
(5501614,0,3,40,50015,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Agility: 3 Bloody Coins taken'),
(5501614,0,4,15,14867,6,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Agility: Trixy casts her visual on herself'),
(5501614,0,5,15,12174,2,0,0,0,0,0,5,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Agility: the player casts the buff on himself'),
(5501614,0,6,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Agility: the window closes'),
(5501615,0,0,0,11,0,0,0,0,0,0,0,5501631,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Strength: fewer than 3 coins, the notification to the player'),
(5501615,0,1,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Strength: fewer than 3 coins, the window closes'),
(5501615,0,2,32,5501604,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Strength: fewer than 3 coins, nothing more'),
(5501615,0,3,40,50015,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Strength: 3 Bloody Coins taken'),
(5501615,0,4,15,14867,6,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Strength: Trixy casts her visual on herself'),
(5501615,0,5,15,12179,2,0,0,0,0,0,5,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Strength: the player casts the buff on himself'),
(5501615,0,6,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Strength: the window closes'),
(5501616,0,0,0,11,0,0,0,0,0,0,0,5501631,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Spirit: fewer than 3 coins, the notification to the player'),
(5501616,0,1,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Spirit: fewer than 3 coins, the window closes'),
(5501616,0,2,32,5501604,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Spirit: fewer than 3 coins, nothing more'),
(5501616,0,3,40,50015,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Spirit: 3 Bloody Coins taken'),
(5501616,0,4,15,14867,6,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Spirit: Trixy casts her visual on herself'),
(5501616,0,5,15,12177,2,0,0,0,0,0,5,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Spirit: the player casts the buff on himself'),
(5501616,0,6,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Spirit: the window closes'),
(5501621,0,0,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Fight Promoter - the window closes'),
(5501621,0,1,6,0,0,0,0,0,0,0,1,0,0,0,0,-13233.0595703125,218.7136688232422,31.868228912353516,1.0795249938964844,0,'Fight Promoter - the player goes to the Gurubashi Arena');
UPDATE `creature_template` SET `gossip_menu_id`=5501601 WHERE `entry` IN (50015) AND `gossip_menu_id`=0;
UPDATE `creature_template` SET `gossip_menu_id`=5501602 WHERE `entry` IN (80926,80927) AND `gossip_menu_id`=0;
DELETE FROM `broadcast_text` WHERE `entry` IN (5501631);
INSERT INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
(5501631,'Not enough Bloody Coins.','Not enough Bloody Coins.',0,0,0,0,0,0,0,0,0);
DELETE FROM `conditions` WHERE `condition_entry` IN (5501603,5501604,5501605,5501606);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5501603,2,50015,1,0,0,0),
(5501604,2,50015,3,0,0,0),
(5501605,2,50015,1,0,0,1),
(5501606,2,50015,3,0,0,1);
DELETE FROM `gossip_menu` WHERE (`entry`=5501601 AND `text_id`=90316) OR (`entry`=5501602 AND `text_id`=90004);
INSERT INTO `gossip_menu` (`entry`,`text_id`,`script_id`,`condition_id`) VALUES
(5501601,90316,0,0),
(5501602,90004,0,0);
DELETE FROM `gossip_menu_option` WHERE (`menu_id`=5501601 AND `id`=0) OR (`menu_id`=5501601 AND `id`=1) OR (`menu_id`=5501601 AND `id`=2) OR (`menu_id`=5501601 AND `id`=3) OR (`menu_id`=5501601 AND `id`=4) OR (`menu_id`=5501601 AND `id`=5) OR (`menu_id`=5501602 AND `id`=0);
INSERT INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
(5501601,0,3,'Speed (15 seconds): 1 Bloody Coin',0,1,1,0,0,5501611,0,0,'',0,0),
(5501601,1,3,'Stamina (30 minutes): 3 Bloody Coins',0,1,1,0,0,5501612,0,0,'',0,0),
(5501601,2,3,'Intellect (30 minutes): 3 Bloody Coins',0,1,1,0,0,5501613,0,0,'',0,0),
(5501601,3,3,'Agility (30 minutes): 3 Bloody Coins',0,1,1,0,0,5501614,0,0,'',0,0),
(5501601,4,3,'Strength (30 minutes): 3 Bloody Coins',0,1,1,0,0,5501615,0,0,'',0,0),
(5501601,5,3,'Spirit (30 minutes): 3 Bloody Coins',0,1,1,0,0,5501616,0,0,'',0,0),
(5501602,0,0,'Take me to the arena!',0,1,1,0,0,5501621,0,0,'',0,0);
DELETE FROM `gossip_scripts` WHERE `id` IN (5501611,5501612,5501613,5501614,5501615,5501616,5501621);
INSERT INTO `gossip_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5501611,0,0,0,11,0,0,0,0,0,0,0,5501631,0,0,0,0,0,0,0,5501605,'Trixy Gollavix - Speed: no coin, the notification to the player'),
(5501611,0,1,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5501605,'Trixy Gollavix - Speed: no coin, the window closes'),
(5501611,0,2,32,5501603,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Speed: no coin, nothing more'),
(5501611,0,3,40,50015,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Speed: 1 Bloody Coin taken'),
(5501611,0,4,15,14867,6,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Speed: Trixy casts her visual on herself'),
(5501611,0,5,15,2379,2,0,0,0,0,0,5,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Speed: the player casts the buff on himself'),
(5501611,0,6,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Speed: the window closes'),
(5501612,0,0,0,11,0,0,0,0,0,0,0,5501631,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Stamina: fewer than 3 coins, the notification to the player'),
(5501612,0,1,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Stamina: fewer than 3 coins, the window closes'),
(5501612,0,2,32,5501604,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Stamina: fewer than 3 coins, nothing more'),
(5501612,0,3,40,50015,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Stamina: 3 Bloody Coins taken'),
(5501612,0,4,15,14867,6,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Stamina: Trixy casts her visual on herself'),
(5501612,0,5,15,12178,2,0,0,0,0,0,5,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Stamina: the player casts the buff on himself'),
(5501612,0,6,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Stamina: the window closes'),
(5501613,0,0,0,11,0,0,0,0,0,0,0,5501631,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Intellect: fewer than 3 coins, the notification to the player'),
(5501613,0,1,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Intellect: fewer than 3 coins, the window closes'),
(5501613,0,2,32,5501604,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Intellect: fewer than 3 coins, nothing more'),
(5501613,0,3,40,50015,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Intellect: 3 Bloody Coins taken'),
(5501613,0,4,15,14867,6,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Intellect: Trixy casts her visual on herself'),
(5501613,0,5,15,12176,2,0,0,0,0,0,5,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Intellect: the player casts the buff on himself'),
(5501613,0,6,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Intellect: the window closes'),
(5501614,0,0,0,11,0,0,0,0,0,0,0,5501631,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Agility: fewer than 3 coins, the notification to the player'),
(5501614,0,1,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Agility: fewer than 3 coins, the window closes'),
(5501614,0,2,32,5501604,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Agility: fewer than 3 coins, nothing more'),
(5501614,0,3,40,50015,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Agility: 3 Bloody Coins taken'),
(5501614,0,4,15,14867,6,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Agility: Trixy casts her visual on herself'),
(5501614,0,5,15,12174,2,0,0,0,0,0,5,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Agility: the player casts the buff on himself'),
(5501614,0,6,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Agility: the window closes'),
(5501615,0,0,0,11,0,0,0,0,0,0,0,5501631,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Strength: fewer than 3 coins, the notification to the player'),
(5501615,0,1,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Strength: fewer than 3 coins, the window closes'),
(5501615,0,2,32,5501604,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Strength: fewer than 3 coins, nothing more'),
(5501615,0,3,40,50015,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Strength: 3 Bloody Coins taken'),
(5501615,0,4,15,14867,6,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Strength: Trixy casts her visual on herself'),
(5501615,0,5,15,12179,2,0,0,0,0,0,5,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Strength: the player casts the buff on himself'),
(5501615,0,6,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Strength: the window closes'),
(5501616,0,0,0,11,0,0,0,0,0,0,0,5501631,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Spirit: fewer than 3 coins, the notification to the player'),
(5501616,0,1,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Spirit: fewer than 3 coins, the window closes'),
(5501616,0,2,32,5501604,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Spirit: fewer than 3 coins, nothing more'),
(5501616,0,3,40,50015,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Spirit: 3 Bloody Coins taken'),
(5501616,0,4,15,14867,6,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Spirit: Trixy casts her visual on herself'),
(5501616,0,5,15,12177,2,0,0,0,0,0,5,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Spirit: the player casts the buff on himself'),
(5501616,0,6,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Spirit: the window closes'),
(5501621,0,0,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Fight Promoter - the window closes'),
(5501621,0,1,6,0,0,0,0,0,0,0,1,0,0,0,0,-13233.0595703125,218.7136688232422,31.868228912353516,1.0795249938964844,0,'Fight Promoter - the player goes to the Gurubashi Arena');
UPDATE `creature_template` SET `gossip_menu_id`=5501601 WHERE `entry` IN (50015) AND `gossip_menu_id`=0;
UPDATE `creature_template` SET `gossip_menu_id`=5501602 WHERE `entry` IN (80926,80927) AND `gossip_menu_id`=0;
DELETE FROM `broadcast_text` WHERE `entry` IN (5501631);
INSERT INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
(5501631,'Not enough Bloody Coins.','Not enough Bloody Coins.',0,0,0,0,0,0,0,0,0);
DELETE FROM `conditions` WHERE `condition_entry` IN (5501603,5501604,5501605,5501606);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5501603,2,50015,1,0,0,0),
(5501604,2,50015,3,0,0,0),
(5501605,2,50015,1,0,0,1),
(5501606,2,50015,3,0,0,1);
DELETE FROM `gossip_menu` WHERE (`entry`=5501601 AND `text_id`=90316) OR (`entry`=5501602 AND `text_id`=90004);
INSERT INTO `gossip_menu` (`entry`,`text_id`,`script_id`,`condition_id`) VALUES
(5501601,90316,0,0),
(5501602,90004,0,0);
DELETE FROM `gossip_menu_option` WHERE (`menu_id`=5501601 AND `id`=0) OR (`menu_id`=5501601 AND `id`=1) OR (`menu_id`=5501601 AND `id`=2) OR (`menu_id`=5501601 AND `id`=3) OR (`menu_id`=5501601 AND `id`=4) OR (`menu_id`=5501601 AND `id`=5) OR (`menu_id`=5501602 AND `id`=0);
INSERT INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
(5501601,0,3,'Speed (15 seconds): 1 Bloody Coin',0,1,1,0,0,5501611,0,0,'',0,0),
(5501601,1,3,'Stamina (30 minutes): 3 Bloody Coins',0,1,1,0,0,5501612,0,0,'',0,0),
(5501601,2,3,'Intellect (30 minutes): 3 Bloody Coins',0,1,1,0,0,5501613,0,0,'',0,0),
(5501601,3,3,'Agility (30 minutes): 3 Bloody Coins',0,1,1,0,0,5501614,0,0,'',0,0),
(5501601,4,3,'Strength (30 minutes): 3 Bloody Coins',0,1,1,0,0,5501615,0,0,'',0,0),
(5501601,5,3,'Spirit (30 minutes): 3 Bloody Coins',0,1,1,0,0,5501616,0,0,'',0,0),
(5501602,0,0,'Take me to the arena!',0,1,1,0,0,5501621,0,0,'',0,0);
DELETE FROM `gossip_scripts` WHERE `id` IN (5501611,5501612,5501613,5501614,5501615,5501616,5501621);
INSERT INTO `gossip_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5501611,0,0,0,11,0,0,0,0,0,0,0,5501631,0,0,0,0,0,0,0,5501605,'Trixy Gollavix - Speed: no coin, the notification to the player'),
(5501611,0,1,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5501605,'Trixy Gollavix - Speed: no coin, the window closes'),
(5501611,0,2,32,5501603,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Speed: no coin, nothing more'),
(5501611,0,3,40,50015,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Speed: 1 Bloody Coin taken'),
(5501611,0,4,15,14867,6,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Speed: Trixy casts her visual on herself'),
(5501611,0,5,15,2379,2,0,0,0,0,0,5,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Speed: the player casts the buff on himself'),
(5501611,0,6,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Speed: the window closes'),
(5501612,0,0,0,11,0,0,0,0,0,0,0,5501631,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Stamina: fewer than 3 coins, the notification to the player'),
(5501612,0,1,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Stamina: fewer than 3 coins, the window closes'),
(5501612,0,2,32,5501604,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Stamina: fewer than 3 coins, nothing more'),
(5501612,0,3,40,50015,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Stamina: 3 Bloody Coins taken'),
(5501612,0,4,15,14867,6,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Stamina: Trixy casts her visual on herself'),
(5501612,0,5,15,12178,2,0,0,0,0,0,5,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Stamina: the player casts the buff on himself'),
(5501612,0,6,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Stamina: the window closes'),
(5501613,0,0,0,11,0,0,0,0,0,0,0,5501631,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Intellect: fewer than 3 coins, the notification to the player'),
(5501613,0,1,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Intellect: fewer than 3 coins, the window closes'),
(5501613,0,2,32,5501604,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Intellect: fewer than 3 coins, nothing more'),
(5501613,0,3,40,50015,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Intellect: 3 Bloody Coins taken'),
(5501613,0,4,15,14867,6,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Intellect: Trixy casts her visual on herself'),
(5501613,0,5,15,12176,2,0,0,0,0,0,5,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Intellect: the player casts the buff on himself'),
(5501613,0,6,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Intellect: the window closes'),
(5501614,0,0,0,11,0,0,0,0,0,0,0,5501631,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Agility: fewer than 3 coins, the notification to the player'),
(5501614,0,1,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Agility: fewer than 3 coins, the window closes'),
(5501614,0,2,32,5501604,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Agility: fewer than 3 coins, nothing more'),
(5501614,0,3,40,50015,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Agility: 3 Bloody Coins taken'),
(5501614,0,4,15,14867,6,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Agility: Trixy casts her visual on herself'),
(5501614,0,5,15,12174,2,0,0,0,0,0,5,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Agility: the player casts the buff on himself'),
(5501614,0,6,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Agility: the window closes'),
(5501615,0,0,0,11,0,0,0,0,0,0,0,5501631,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Strength: fewer than 3 coins, the notification to the player'),
(5501615,0,1,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Strength: fewer than 3 coins, the window closes'),
(5501615,0,2,32,5501604,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Strength: fewer than 3 coins, nothing more'),
(5501615,0,3,40,50015,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Strength: 3 Bloody Coins taken'),
(5501615,0,4,15,14867,6,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Strength: Trixy casts her visual on herself'),
(5501615,0,5,15,12179,2,0,0,0,0,0,5,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Strength: the player casts the buff on himself'),
(5501615,0,6,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Strength: the window closes'),
(5501616,0,0,0,11,0,0,0,0,0,0,0,5501631,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Spirit: fewer than 3 coins, the notification to the player'),
(5501616,0,1,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5501606,'Trixy Gollavix - Spirit: fewer than 3 coins, the window closes'),
(5501616,0,2,32,5501604,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Spirit: fewer than 3 coins, nothing more'),
(5501616,0,3,40,50015,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Spirit: 3 Bloody Coins taken'),
(5501616,0,4,15,14867,6,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Spirit: Trixy casts her visual on herself'),
(5501616,0,5,15,12177,2,0,0,0,0,0,5,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Spirit: the player casts the buff on himself'),
(5501616,0,6,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Trixy Gollavix - Spirit: the window closes'),
(5501621,0,0,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Fight Promoter - the window closes'),
(5501621,0,1,6,0,0,0,0,0,0,0,1,0,0,0,0,-13233.0595703125,218.7136688232422,31.868228912353516,1.0795249938964844,0,'Fight Promoter - the player goes to the Gurubashi Arena');
UPDATE `creature_template` SET `gossip_menu_id`=5501601 WHERE `entry` IN (50015) AND `gossip_menu_id`=0;
UPDATE `creature_template` SET `gossip_menu_id`=5501602 WHERE `entry` IN (80926,80927) AND `gossip_menu_id`=0;
