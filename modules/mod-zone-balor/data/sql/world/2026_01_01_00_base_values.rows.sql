-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
UPDATE `gameobject_template` SET `data3`=4169810 WHERE `entry`=2020178;
UPDATE `gameobject_template` SET `data3`=4169811 WHERE `entry`=2020179;
UPDATE `gameobject_template` SET `data3`=4169812 WHERE `entry`=2020180;
DELETE FROM `broadcast_text` WHERE `entry` IN (4169802);
INSERT INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
(4169802,'<Place the explosives.>','<Place the explosives.>',0,0,0,0,0,0,0,0,0);
DELETE FROM `conditions` WHERE `condition_entry` IN (4169830);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(4169830,9,41698,1,0,0,0);
DELETE FROM `gossip_menu` WHERE (`entry`=4169810 AND `text_id`=4169801) OR (`entry`=4169811 AND `text_id`=4169801) OR (`entry`=4169812 AND `text_id`=4169801);
INSERT INTO `gossip_menu` (`entry`,`text_id`,`script_id`,`condition_id`) VALUES
(4169810,4169801,0,4169830),
(4169811,4169801,0,4169830),
(4169812,4169801,0,4169830);
DELETE FROM `gossip_menu_option` WHERE (`menu_id`=4169810 AND `id`=0) OR (`menu_id`=4169811 AND `id`=0) OR (`menu_id`=4169812 AND `id`=0);
INSERT INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
(4169810,0,7,'<Place the explosives.>',4169802,1,1,-1,0,4169820,0,0,'',0,4169830),
(4169811,0,7,'<Place the explosives.>',4169802,1,1,-1,0,4169821,0,0,'',0,4169830),
(4169812,0,7,'<Place the explosives.>',4169802,1,1,-1,0,4169822,0,0,'',0,4169830);
DELETE FROM `gossip_scripts` WHERE `id` IN (4169820,4169821,4169822);
INSERT INTO `gossip_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(4169820,0,0,8,60075,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Unremarkable Barrel - Place the explosives: kill credit 60075 for the player, quest 41698 (explosive placed at the forge)'),
(4169821,0,0,8,60076,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Unremarkable Crate - Place the explosives: kill credit 60076 for the player, quest 41698 (explosive placed at the watchtower)'),
(4169822,0,0,8,60077,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Unremarkable Box - Place the explosives: kill credit 60077 for the player, quest 41698 (explosive placed at the outer wall)');
