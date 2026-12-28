-- Sayge (creature 14822) as rows: the fortune gossip, the eight buffs with their two hour cooldown and the
-- fortune, as npc_sayge does them in C++. Condition 230121 keeps the rows off while the script is loaded.
-- A scripted answer has no action_menu_id: its script casts first and then sends the next menu (command 186), in
-- the C++ order. The cooldown (command 57, datalong3 = 1) tells the client nothing, as the C++.
-- Needs mod-tortoise-db-scripts (condition types 1062 and 1114, commands 57 and 186).
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(230121,1062,0,0,0,0,3);

REPLACE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5504051,1114,23766,23767,23768,23769,0),
(5504052,1114,23735,23736,23737,23738,0),
(5504053,-2,5504051,5504052,0,0,0),
(5504054,-2,5504051,5504052,0,0,1),
(5504056,-1,230121,5504053,0,0,0),
(5504057,-1,230121,5504054,0,0,0);

DELETE FROM `gossip_menu` WHERE `entry` BETWEEN 5504001 AND 5504008;
INSERT INTO `gossip_menu` (`entry`,`text_id`,`script_id`,`condition_id`) VALUES
(5504001,7339,0,230121),
(5504001,7393,0,5504056),
(5504002,7340,0,230121),
(5504003,7341,0,230121),
(5504004,7361,0,230121),
(5504005,7362,0,230121),
(5504006,7363,0,230121),
(5504007,7364,0,230121),
(5504008,7365,0,230121);

DELETE FROM `gossip_menu_option` WHERE `menu_id` BETWEEN 5504001 AND 5504007;
INSERT INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
(5504001,0,0,'Yes',0,1,1,5504002,0,0,0,0,'',0,5504057),
(5504002,0,0,'Slay the Man',0,1,1,5504003,0,0,0,0,'',0,230121),
(5504002,1,0,'Turn him over to liege',0,1,1,5504004,0,0,0,0,'',0,230121),
(5504002,2,0,'Confiscate the corn',0,1,1,5504005,0,0,0,0,'',0,230121),
(5504002,3,0,'Let him go and have the corn',0,1,1,5504006,0,0,0,0,'',0,230121),
(5504003,0,0,'Execute your friend painfully',0,1,1,0,0,5504021,0,0,'',0,230121),
(5504003,1,0,'Execute your friend painlessly',0,1,1,0,0,5504022,0,0,'',0,230121),
(5504003,2,0,'Let your friend go',0,1,1,0,0,5504023,0,0,'',0,230121),
(5504004,0,0,'Confront the diplomat',0,1,1,0,0,5504024,0,0,'',0,230121),
(5504004,1,0,'Show not so quiet defiance',0,1,1,0,0,5504025,0,0,'',0,230121),
(5504004,2,0,'Remain quiet',0,1,1,0,0,5504026,0,0,'',0,230121),
(5504005,0,0,'Speak against your brother openly',0,1,1,0,0,5504027,0,0,'',0,230121),
(5504005,1,0,'Help your brother in',0,1,1,0,0,5504028,0,0,'',0,230121),
(5504005,2,0,'Keep your brother out without letting him know',0,1,1,0,0,5504029,0,0,'',0,230121),
(5504006,0,0,'Take credit, keep gold',0,1,1,0,0,5504030,0,0,'',0,230121),
(5504006,1,0,'Take credit, share the gold',0,1,1,0,0,5504031,0,0,'',0,230121),
(5504006,2,0,'Let the knight take credit',0,1,1,0,0,5504032,0,0,'',0,230121),
(5504007,0,0,'Thanks',0,1,1,0,0,5504033,0,0,'',0,230121);

DELETE FROM `gossip_scripts` WHERE `id` BETWEEN 5504021 AND 5504033;
INSERT INTO `gossip_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5504021,0,0,15,23768,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Sayge: the buff, cast on the player'),
(5504021,0,1,57,23768,7200,1,0,0,0,0,1,0,0,0,0,0,0,0,0,0,'Sayge: its two hour cooldown on the player'),
(5504021,0,2,186,5504007,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Sayge: the next menu, after the cast'),
(5504022,0,0,15,23769,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Sayge: the buff, cast on the player'),
(5504022,0,1,57,23769,7200,1,0,0,0,0,1,0,0,0,0,0,0,0,0,0,'Sayge: its two hour cooldown on the player'),
(5504022,0,2,186,5504007,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Sayge: the next menu, after the cast'),
(5504023,0,0,15,23767,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Sayge: the buff, cast on the player'),
(5504023,0,1,57,23767,7200,1,0,0,0,0,1,0,0,0,0,0,0,0,0,0,'Sayge: its two hour cooldown on the player'),
(5504023,0,2,186,5504007,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Sayge: the next menu, after the cast'),
(5504024,0,0,15,23738,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Sayge: the buff, cast on the player'),
(5504024,0,1,57,23738,7200,1,0,0,0,0,1,0,0,0,0,0,0,0,0,0,'Sayge: its two hour cooldown on the player'),
(5504024,0,2,186,5504007,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Sayge: the next menu, after the cast'),
(5504025,0,0,15,23766,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Sayge: the buff, cast on the player'),
(5504025,0,1,57,23766,7200,1,0,0,0,0,1,0,0,0,0,0,0,0,0,0,'Sayge: its two hour cooldown on the player'),
(5504025,0,2,186,5504007,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Sayge: the next menu, after the cast'),
(5504026,0,0,15,23769,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Sayge: the buff, cast on the player'),
(5504026,0,1,57,23769,7200,1,0,0,0,0,1,0,0,0,0,0,0,0,0,0,'Sayge: its two hour cooldown on the player'),
(5504026,0,2,186,5504007,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Sayge: the next menu, after the cast'),
(5504027,0,0,15,23737,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Sayge: the buff, cast on the player'),
(5504027,0,1,57,23737,7200,1,0,0,0,0,1,0,0,0,0,0,0,0,0,0,'Sayge: its two hour cooldown on the player'),
(5504027,0,2,186,5504007,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Sayge: the next menu, after the cast'),
(5504028,0,0,15,23735,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Sayge: the buff, cast on the player'),
(5504028,0,1,57,23735,7200,1,0,0,0,0,1,0,0,0,0,0,0,0,0,0,'Sayge: its two hour cooldown on the player'),
(5504028,0,2,186,5504007,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Sayge: the next menu, after the cast'),
(5504029,0,0,15,23736,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Sayge: the buff, cast on the player'),
(5504029,0,1,57,23736,7200,1,0,0,0,0,1,0,0,0,0,0,0,0,0,0,'Sayge: its two hour cooldown on the player'),
(5504029,0,2,186,5504007,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Sayge: the next menu, after the cast'),
(5504030,0,0,15,23766,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Sayge: the buff, cast on the player'),
(5504030,0,1,57,23766,7200,1,0,0,0,0,1,0,0,0,0,0,0,0,0,0,'Sayge: its two hour cooldown on the player'),
(5504030,0,2,186,5504007,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Sayge: the next menu, after the cast'),
(5504031,0,0,15,23738,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Sayge: the buff, cast on the player'),
(5504031,0,1,57,23738,7200,1,0,0,0,0,1,0,0,0,0,0,0,0,0,0,'Sayge: its two hour cooldown on the player'),
(5504031,0,2,186,5504007,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Sayge: the next menu, after the cast'),
(5504032,0,0,15,23767,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Sayge: the buff, cast on the player'),
(5504032,0,1,57,23767,7200,1,0,0,0,0,1,0,0,0,0,0,0,0,0,0,'Sayge: its two hour cooldown on the player'),
(5504032,0,2,186,5504007,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Sayge: the next menu, after the cast'),
(5504033,0,0,15,23765,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Sayge: the fortune, cast on the player'),
(5504033,0,1,186,5504008,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Sayge: the next menu, after the cast');

UPDATE `creature_template` SET `gossip_menu_id`=5504001 WHERE `entry`=14822;
