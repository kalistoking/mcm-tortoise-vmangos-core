-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
DELETE FROM `creature_ai_events` WHERE `id`=1557107;
DELETE FROM `creature_ai_events` WHERE `id`=1557105;
DELETE FROM `creature_ai_events` WHERE `id`=1557106;
DELETE FROM `creature_ai_events` WHERE `id`=1557104;
DELETE FROM `creature_ai_events` WHERE `id`=1557103;
DELETE FROM `creature_ai_events` WHERE `id`=1557102;
DELETE FROM `creature_ai_events` WHERE `id`=1557101;
DELETE FROM `creature_ai_scripts` WHERE `id`=1557101;
DELETE FROM `creature_ai_scripts` WHERE `id`=1557102;
DELETE FROM `creature_ai_scripts` WHERE `id`=1557103;
DELETE FROM `creature_ai_scripts` WHERE `id`=1557104;
DELETE FROM `creature_ai_scripts` WHERE `id`=1557105;
DELETE FROM `creature_ai_scripts` WHERE `id`=1557106;
DELETE FROM `creature_ai_scripts` WHERE `id`=1557107;
DELETE FROM `conditions` WHERE `condition_entry` IN (1557176,1557177,1557178,1557179,1557180,1557181,1557182,1557183,1557184,1557185,1557186,531333,778306,778307);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(1557176,1071,0,4,0,0,2),
(1557177,1071,0,5,0,0,2),
(1557178,1071,0,6,0,0,2),
(1557179,1071,0,7,0,0,2),
(1557180,1071,0,8,0,0,2),
(1557181,1071,0,9,0,0,2),
(1557182,1071,0,10,0,0,2),
(1557183,1071,0,11,0,0,2),
(1557184,1071,0,12,0,0,2),
(1557185,1071,0,13,0,0,2),
(1557186,1071,0,14,0,0,2),
(531333,1071,0,3,0,0,2),
(778306,9,2744,1,0,0,0),
(778307,9,3141,1,0,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (1557111,1557112,1557113,1557114,1557115,1557116,1557117,1557118,1557119,1557120,1557121,1557122,1557131,1557132,1557133,1557134,1557135,1557136,1557137,1557138,1557139,1557140,1557141,1557142,1557143,1557144,1557151,1557152,1557153,1557154,1557155,1557156,1557157,1557158,1557159,1557160,1557161,1557162,1557163,1557164);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(1557111,15571,0,2,2,100,0,19,0,0,0,1557111,0,0,'Maws - below 20 %: phase two'),
(1557112,15571,0,0,0,100,129,20000,120000,20000,120000,1557112,0,0,'Maws - phase one: Rampage at 20-120 s; the time left runs on into phase two'),
(1557113,15571,0,0,1,100,129,12000,12000,12000,12000,1557113,0,0,'Maws - phase two: Rampage every 12 s'),
(1557114,15571,0,0,0,100,129,25000,25000,25000,25000,1557114,0,0,'Maws - phase one: Frenzy every 25 s; the time left runs on into phase two'),
(1557115,15571,0,0,1,100,129,15000,15000,15000,15000,1557115,0,0,'Maws - phase two: Frenzy every 15 s'),
(1557116,15571,0,0,1,100,129,15000,15000,15000,15000,1557116,0,0,'Maws - phase two: Dark Water every 15 s'),
(1557117,15571,0,0,0,100,1,30000,30000,30000,30000,1557117,0,0,'Maws - 30 s without damage taken: his reset'),
(1557118,15571,0,37,0,100,1,100,0,0,0,1557118,0,0,'Maws - a hit taken: the anti-kite timer back to 30 s'),
(1557119,15571,0,6,0,100,0,0,0,0,0,1557119,0,0,'Maws - death: the world text'),
(1557120,15571,0,11,0,100,1,0,0,0,0,1557120,0,0,'Maws - summoned: the patrol starts (point 2)'),
(1557121,15571,0,7,0,100,0,0,0,0,0,1557121,0,0,'Maws - evade: to the last point, not home'),
(1557122,15571,0,30,0,100,0,0,0,0,0,1557122,0,0,'Maws - out of combat: phase one again'),
(1557131,15571,0,29,0,100,1,9,1,0,0,1557131,0,0,'Maws - point 1: the last point'),
(1557132,15571,0,29,0,100,1,9,2,0,0,1557132,0,0,'Maws - point 2: the last point'),
(1557133,15571,0,29,0,100,1,9,3,0,0,1557133,0,0,'Maws - point 3: the last point'),
(1557134,15571,0,29,0,100,1,9,4,0,0,1557134,0,0,'Maws - point 4: the last point'),
(1557135,15571,0,29,0,100,1,9,5,0,0,1557135,0,0,'Maws - point 5: the last point'),
(1557136,15571,0,29,0,100,1,9,6,0,0,1557136,0,0,'Maws - point 6: the last point'),
(1557137,15571,0,29,0,100,1,9,7,0,0,1557137,0,0,'Maws - point 7: the last point'),
(1557138,15571,0,29,0,100,1,9,8,0,0,1557138,0,0,'Maws - point 8: the last point'),
(1557139,15571,0,29,0,100,1,9,9,0,0,1557139,0,0,'Maws - point 9: the last point'),
(1557140,15571,0,29,0,100,1,9,10,0,0,1557140,0,0,'Maws - point 10: the last point'),
(1557141,15571,0,29,0,100,1,9,11,0,0,1557141,0,0,'Maws - point 11: the last point'),
(1557142,15571,0,29,0,100,1,9,12,0,0,1557142,0,0,'Maws - point 12: the last point'),
(1557143,15571,0,29,0,100,1,9,13,0,0,1557143,0,0,'Maws - point 13: the last point'),
(1557144,15571,0,29,0,100,1,9,14,0,0,1557144,0,0,'Maws - point 14: the last point'),
(1557151,15571,999,29,0,100,1,9,1,0,0,1557151,0,0,'Maws - point 1 out of combat: on to point 2'),
(1557152,15571,999,29,0,100,1,9,2,0,0,1557152,0,0,'Maws - point 2 out of combat: on to point 3'),
(1557153,15571,999,29,0,100,1,9,3,0,0,1557153,0,0,'Maws - point 3 out of combat: on to point 4'),
(1557154,15571,999,29,0,100,1,9,4,0,0,1557154,0,0,'Maws - point 4 out of combat: on to point 5'),
(1557155,15571,999,29,0,100,1,9,5,0,0,1557155,0,0,'Maws - point 5 out of combat: on to point 6'),
(1557156,15571,999,29,0,100,1,9,6,0,0,1557156,0,0,'Maws - point 6 out of combat: on to point 7'),
(1557157,15571,999,29,0,100,1,9,7,0,0,1557157,0,0,'Maws - point 7 out of combat: on to point 8'),
(1557158,15571,999,29,0,100,1,9,8,0,0,1557158,0,0,'Maws - point 8 out of combat: on to point 9'),
(1557159,15571,999,29,0,100,1,9,9,0,0,1557159,0,0,'Maws - point 9 out of combat: on to point 10'),
(1557160,15571,999,29,0,100,1,9,10,0,0,1557160,0,0,'Maws - point 10 out of combat: on to point 11'),
(1557161,15571,999,29,0,100,1,9,11,0,0,1557161,0,0,'Maws - point 11 out of combat: on to point 12'),
(1557162,15571,999,29,0,100,1,9,12,0,0,1557162,0,0,'Maws - point 12 out of combat: on to point 13'),
(1557163,15571,999,29,0,100,1,9,13,0,0,1557163,0,0,'Maws - point 13 out of combat: on to point 14'),
(1557164,15571,999,29,0,100,1,9,14,0,0,1557164,0,0,'Maws - point 14 out of combat: on to point 1');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (1557111,1557112,1557113,1557114,1557115,1557116,1557117,1557118,1557119,1557120,1557121,1557122,1557131,1557132,1557133,1557134,1557135,1557136,1557137,1557138,1557139,1557140,1557141,1557142,1557143,1557144,1557151,1557152,1557153,1557154,1557155,1557156,1557157,1557158,1557159,1557160,1557161,1557162,1557163,1557164);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1557111,0,0,44,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Maws - phase two'),
(1557112,0,0,15,25744,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,'Maws - Rampage on his victim'),
(1557112,0,1,115,1557113,12000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Maws - Rampage: a phase-two Rampage is 12 s after this one'),
(1557113,0,0,15,25744,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,'Maws - Rampage on his victim'),
(1557113,0,1,115,1557112,0,0,0,0,0,0,0,0,0,3,0,0,0,0,0,0,'Maws - Rampage: the phase-one timer stops in phase two'),
(1557114,0,0,15,19812,0,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Maws - Frenzy on himself'),
(1557114,0,1,115,1557115,15000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Maws - Frenzy: a phase-two Frenzy is 15 s after this one'),
(1557115,0,0,15,19812,0,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Maws - Frenzy on himself'),
(1557115,0,1,115,1557114,0,0,0,0,0,0,0,0,0,3,0,0,0,0,0,0,'Maws - Frenzy: the phase-one timer stops in phase two'),
(1557116,0,0,15,25743,0,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Maws - Dark Water on himself'),
(1557117,0,0,14,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Maws - every aura off (RemoveAllAuras)'),
(1557117,0,1,73,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Maws - combat and threat off, no evade, no heal'),
(1557117,0,2,39,1557170,0,0,0,0,0,0,4,100,0,0,0,0,0,0,0,0,'Maws - to the last point'),
(1557118,0,0,115,1557117,30000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Maws - anti-kite in 30 s'),
(1557119,0,0,0,8,0,0,0,0,0,0,0,11160,0,0,0,0,0,0,0,0,'Maws - "The beast returns from whence it came. ..." to every player'),
(1557120,0,0,39,1557170,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'Maws - to the last point'),
(1557121,0,0,39,1557170,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'Maws - to the last point'),
(1557122,0,0,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Maws - phase one'),
(1557131,0,0,114,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Maws - last point 1 (object data 0)'),
(1557132,0,0,114,0,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Maws - last point 2 (object data 0)'),
(1557133,0,0,114,0,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Maws - last point 3 (object data 0)'),
(1557134,0,0,114,0,4,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Maws - last point 4 (object data 0)'),
(1557135,0,0,114,0,5,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Maws - last point 5 (object data 0)'),
(1557136,0,0,114,0,6,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Maws - last point 6 (object data 0)'),
(1557137,0,0,114,0,7,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Maws - last point 7 (object data 0)'),
(1557138,0,0,114,0,8,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Maws - last point 8 (object data 0)'),
(1557139,0,0,114,0,9,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Maws - last point 9 (object data 0)'),
(1557140,0,0,114,0,10,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Maws - last point 10 (object data 0)'),
(1557141,0,0,114,0,11,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Maws - last point 11 (object data 0)'),
(1557142,0,0,114,0,12,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Maws - last point 12 (object data 0)'),
(1557143,0,0,114,0,13,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Maws - last point 13 (object data 0)'),
(1557144,0,0,114,0,14,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Maws - last point 14 (object data 0)'),
(1557151,0,0,3,0,0,0,2,0,0,0,0,2,0,0,0,3569.4912109375,-6601.53466796875,-7.5,0,0,'Maws - on to point 2'),
(1557152,0,0,3,0,0,0,2,0,0,0,0,3,0,0,0,3567.581787109375,-6601.53466796875,-7.5,0,0,'Maws - on to point 3'),
(1557153,0,0,3,0,0,0,2,0,0,0,0,4,0,0,0,3556.08984375,-6580.33740234375,-7.5,0,0,'Maws - on to point 4'),
(1557154,0,0,3,0,0,0,2,0,0,0,0,5,0,0,0,3535.92919921875,-6566.02978515625,-7.5,0,0,'Maws - on to point 5'),
(1557155,0,0,3,0,0,0,2,0,0,0,0,6,0,0,0,3512.707275390625,-6560.1181640625,-7.5,0,0,'Maws - on to point 6'),
(1557156,0,0,3,0,0,0,2,0,0,0,0,7,0,0,0,3481.14111328125,-6564.09326171875,-7.5,0,0,'Maws - on to point 7'),
(1557157,0,0,3,0,0,0,2,0,0,0,0,8,0,0,0,3471.087158203125,-6577.64013671875,-7.5,0,0,'Maws - on to point 8'),
(1557158,0,0,3,0,0,0,2,0,0,0,0,9,0,0,0,3457.58984375,-6601.10595703125,-7.5,0,0,'Maws - on to point 9'),
(1557159,0,0,3,0,0,0,2,0,0,0,0,10,0,0,0,3455.857666015625,-6626.8408203125,-7.5,0,0,'Maws - on to point 10'),
(1557160,0,0,3,0,0,0,2,0,0,0,0,11,0,0,0,3464.808837890625,-6650.07861328125,-7.5,0,0,'Maws - on to point 11'),
(1557161,0,0,3,0,0,0,2,0,0,0,0,12,0,0,0,3482.84423828125,-6667.3173828125,-7.5,0,0,'Maws - on to point 12'),
(1557162,0,0,3,0,0,0,2,0,0,0,0,13,0,0,0,3506.620361328125,-6675.02001953125,-7.5,0,0,'Maws - on to point 13'),
(1557163,0,0,3,0,0,0,2,0,0,0,0,14,0,0,0,3525.413330078125,-6673.9052734375,-7.5,0,0,'Maws - on to point 14'),
(1557164,0,0,3,0,0,0,2,0,0,0,0,1,0,0,0,3561.72509765625,-6647.20361328125,-7.5,0,0,'Maws - on to point 1');
DELETE FROM `generic_scripts` WHERE `id` IN (1557170);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1557170,0,0,3,0,0,0,2,0,0,0,16,2,0,0,0,3569.489990234375,-6601.52978515625,-7.5,0,329152,'Maws - no point reached yet: to point 2'),
(1557170,0,1,3,0,0,0,2,0,0,0,16,1,0,0,0,3561.72998046875,-6647.2001953125,-7.5,0,409407,'Maws - back to point 1, the last one'),
(1557170,0,2,3,0,0,0,2,0,0,0,16,2,0,0,0,3569.489990234375,-6601.52978515625,-7.5,0,531332,'Maws - back to point 2, the last one'),
(1557170,0,3,3,0,0,0,2,0,0,0,16,3,0,0,0,3567.580078125,-6601.52978515625,-7.5,0,531333,'Maws - back to point 3, the last one'),
(1557170,0,4,3,0,0,0,2,0,0,0,16,4,0,0,0,3556.090087890625,-6580.33984375,-7.5,0,1557176,'Maws - back to point 4, the last one'),
(1557170,0,5,3,0,0,0,2,0,0,0,16,5,0,0,0,3535.929931640625,-6566.02978515625,-7.5,0,1557177,'Maws - back to point 5, the last one'),
(1557170,0,6,3,0,0,0,2,0,0,0,16,6,0,0,0,3512.7099609375,-6560.1201171875,-7.5,0,1557178,'Maws - back to point 6, the last one'),
(1557170,0,7,3,0,0,0,2,0,0,0,16,7,0,0,0,3481.139892578125,-6564.08984375,-7.5,0,1557179,'Maws - back to point 7, the last one'),
(1557170,0,8,3,0,0,0,2,0,0,0,16,8,0,0,0,3471.090087890625,-6577.64013671875,-7.5,0,1557180,'Maws - back to point 8, the last one'),
(1557170,0,9,3,0,0,0,2,0,0,0,16,9,0,0,0,3457.590087890625,-6601.10986328125,-7.5,0,1557181,'Maws - back to point 9, the last one'),
(1557170,0,10,3,0,0,0,2,0,0,0,16,10,0,0,0,3455.860107421875,-6626.83984375,-7.5,0,1557182,'Maws - back to point 10, the last one'),
(1557170,0,11,3,0,0,0,2,0,0,0,16,11,0,0,0,3464.81005859375,-6650.080078125,-7.5,0,1557183,'Maws - back to point 11, the last one'),
(1557170,0,12,3,0,0,0,2,0,0,0,16,12,0,0,0,3482.840087890625,-6667.31982421875,-7.5,0,1557184,'Maws - back to point 12, the last one'),
(1557170,0,13,3,0,0,0,2,0,0,0,16,13,0,0,0,3506.6201171875,-6675.02001953125,-7.5,0,1557185,'Maws - back to point 13, the last one'),
(1557170,0,14,3,0,0,0,2,0,0,0,16,14,0,0,0,3525.409912109375,-6673.91015625,-7.5,0,1557186,'Maws - back to point 14, the last one');
DELETE FROM `gossip_menu` WHERE (`entry`=778300 AND `text_id`=1796) OR (`entry`=778301 AND `text_id`=1813) OR (`entry`=778302 AND `text_id`=1814) OR (`entry`=778303 AND `text_id`=1815) OR (`entry`=778304 AND `text_id`=1816) OR (`entry`=778305 AND `text_id`=1817);
INSERT INTO `gossip_menu` (`entry`,`text_id`,`script_id`,`condition_id`) VALUES
(778300,1796,0,0),
(778301,1813,0,0),
(778302,1814,0,0),
(778303,1815,0,0),
(778304,1816,0,0),
(778305,1817,0,0);
DELETE FROM `gossip_menu_option` WHERE (`menu_id`=778300 AND `id`=0) OR (`menu_id`=778300 AND `id`=1) OR (`menu_id`=778301 AND `id`=0) OR (`menu_id`=778302 AND `id`=0) OR (`menu_id`=778303 AND `id`=0) OR (`menu_id`=778304 AND `id`=0) OR (`menu_id`=778305 AND `id`=0);
INSERT INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
(778300,0,0,'Can you help me?',0,1,1,-1,0,778301,0,0,'',0,778306),
(778300,1,0,'Tell me your story',0,1,1,778301,0,0,0,0,'',0,778307),
(778301,0,0,'Please continue',0,1,1,778302,0,0,0,0,'',0,0),
(778302,0,0,'I do not understand',0,1,1,778303,0,0,0,0,'',0,0),
(778303,0,0,'Indeed',0,1,1,778304,0,0,0,0,'',0,0),
(778304,0,0,'I will do this with or without your help, Loramus',0,1,1,778305,0,0,0,0,'',0,0),
(778305,0,0,'Yes',0,1,1,-1,0,778302,0,0,'',0,0);
DELETE FROM `gossip_scripts` WHERE `id` IN (778301,778302);
INSERT INTO `gossip_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(778301,0,0,7,2744,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Loramus Thalipedes - The Demon Hunter (2744) complete for the player'),
(778302,0,0,7,3141,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Loramus Thalipedes - Loramus (3141) complete for the player');
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (15571) AND `ai_name`='';
UPDATE `creature_template` SET `gossip_menu_id`=778300 WHERE `entry` IN (7783) AND `gossip_menu_id`=0;
DELETE FROM `generic_scripts` WHERE `id` IN (9026802,9026803,9026804,9026805,9026806);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(9026802,5,1,15,6924,2,0,0,0,0,0,4,0,0,0,0,0,0,0,0,1000,'Spitelash - Remove Polymorph 6924 on itself, triggered (the C++ "visual explosion": its spell go shows on a sheep too)'),
(9026802,5,2,10,16479,12000,0,0,0,0,0,0,589824,9026806,-1,1,8,0,0,0,1000,'Spitelash - a Polymorph Clone within 8 yd, 12 s (1 of 2 always)'),
(9026802,5,3,10,16479,12000,0,0,0,0,0,0,589824,9026806,-1,1,8,0,0,0,1000,'Spitelash - a Polymorph Clone within 8 yd, 12 s (2 of 2 always)'),
(9026802,5,4,39,9026803,9026804,9026805,0,0,0,0,0,25,25,25,0,0,0,0,0,1000,'Spitelash - 0 to 3 more clones, 25% each (the C++ 2 + rand()%4 summons: 2, 3, 4 or 5)'),
(9026802,5,5,18,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1000,'Spitelash - gone on its next update after the summons (the C++ ForcedDespawn on the next UpdateAI, 1 ms, not 0: 0 kills it before the 3rd-5th clones, queued after this step)'),
(9026802,6,6,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Spitelash - phase 0 for its next life, after the despawn, no alive condition (EventAI keeps the phase over a respawn, the C++ Reset clears spellhit on respawn)'),
(9026803,0,0,10,16479,12000,0,0,0,0,0,0,589824,9026806,-1,1,8,0,0,0,1000,'Spitelash - a Polymorph Clone (3 of 5)'),
(9026804,0,0,10,16479,12000,0,0,0,0,0,0,589824,9026806,-1,1,8,0,0,0,1000,'Spitelash - a Polymorph Clone (3 of 5)'),
(9026804,0,1,10,16479,12000,0,0,0,0,0,0,589824,9026806,-1,1,8,0,0,0,1000,'Spitelash - a Polymorph Clone (4 of 5)'),
(9026805,0,0,10,16479,12000,0,0,0,0,0,0,589824,9026806,-1,1,8,0,0,0,1000,'Spitelash - a Polymorph Clone (3 of 5)'),
(9026805,0,1,10,16479,12000,0,0,0,0,0,0,589824,9026806,-1,1,8,0,0,0,1000,'Spitelash - a Polymorph Clone (4 of 5)'),
(9026805,0,2,10,16479,12000,0,0,0,0,0,0,589824,9026806,-1,1,8,0,0,0,1000,'Spitelash - a Polymorph Clone (5 of 5)'),
(9026806,0,0,34,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Polymorph Clone - home where it stands (SetHomePosition at its position)'),
(9026806,0,1,67,1,0,55,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Polymorph Clone - default movement random, wander 55 yd');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (9026120);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(9026120,0,1,44,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Spitelash - phase 1 (the C++ spellhit flag)'),
(9026120,0,2,39,9026802,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'Spitelash - the tail in 5 s');
DELETE FROM `creature_ai_events` WHERE `id` IN (9026120,9026121,9026122,9026123,9026124,9026125,9026126,9026127,9026128,9026129,9026130,9026131,9026132,9026133,9026134,9026135,9026136,9026137,9026138,9026139,9026140,9026141,9026142,9026143,9026144,9026145,9026146,9026147);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(9026120,6190,9026802,8,2,100,1,118,-1,0,0,9026120,0,0,'Spitelash Warrior - hit by Polymorph Rank 1 (118) from a player on quest 9364: sheep, tail in 5 s (phase 1)'),
(9026121,6190,9026802,8,2,100,1,12824,-1,0,0,9026120,0,0,'Spitelash Warrior - hit by Polymorph Rank 2 (12824) from a player on quest 9364: sheep, tail in 5 s (phase 1)'),
(9026122,6190,9026802,8,2,100,1,12825,-1,0,0,9026120,0,0,'Spitelash Warrior - hit by Polymorph Rank 3 (12825) from a player on quest 9364: sheep, tail in 5 s (phase 1)'),
(9026123,6190,9026802,8,2,100,1,12826,-1,0,0,9026120,0,0,'Spitelash Warrior - hit by Polymorph Rank 4 (12826) from a player on quest 9364: sheep, tail in 5 s (phase 1)'),
(9026124,6193,9026802,8,2,100,1,118,-1,0,0,9026120,0,0,'Spitelash Screamer - hit by Polymorph Rank 1 (118) from a player on quest 9364: sheep, tail in 5 s (phase 1)'),
(9026125,6193,9026802,8,2,100,1,12824,-1,0,0,9026120,0,0,'Spitelash Screamer - hit by Polymorph Rank 2 (12824) from a player on quest 9364: sheep, tail in 5 s (phase 1)'),
(9026126,6193,9026802,8,2,100,1,12825,-1,0,0,9026120,0,0,'Spitelash Screamer - hit by Polymorph Rank 3 (12825) from a player on quest 9364: sheep, tail in 5 s (phase 1)'),
(9026127,6193,9026802,8,2,100,1,12826,-1,0,0,9026120,0,0,'Spitelash Screamer - hit by Polymorph Rank 4 (12826) from a player on quest 9364: sheep, tail in 5 s (phase 1)'),
(9026128,6194,9026802,8,2,100,1,118,-1,0,0,9026120,0,0,'Spitelash Serpent Guard - hit by Polymorph Rank 1 (118) from a player on quest 9364: sheep, tail in 5 s (phase 1)'),
(9026129,6194,9026802,8,2,100,1,12824,-1,0,0,9026120,0,0,'Spitelash Serpent Guard - hit by Polymorph Rank 2 (12824) from a player on quest 9364: sheep, tail in 5 s (phase 1)'),
(9026130,6194,9026802,8,2,100,1,12825,-1,0,0,9026120,0,0,'Spitelash Serpent Guard - hit by Polymorph Rank 3 (12825) from a player on quest 9364: sheep, tail in 5 s (phase 1)'),
(9026131,6194,9026802,8,2,100,1,12826,-1,0,0,9026120,0,0,'Spitelash Serpent Guard - hit by Polymorph Rank 4 (12826) from a player on quest 9364: sheep, tail in 5 s (phase 1)'),
(9026132,6195,9026802,8,2,100,1,118,-1,0,0,9026120,0,0,'Spitelash Siren - hit by Polymorph Rank 1 (118) from a player on quest 9364: sheep, tail in 5 s (phase 1)'),
(9026133,6195,9026802,8,2,100,1,12824,-1,0,0,9026120,0,0,'Spitelash Siren - hit by Polymorph Rank 2 (12824) from a player on quest 9364: sheep, tail in 5 s (phase 1)'),
(9026134,6195,9026802,8,2,100,1,12825,-1,0,0,9026120,0,0,'Spitelash Siren - hit by Polymorph Rank 3 (12825) from a player on quest 9364: sheep, tail in 5 s (phase 1)'),
(9026135,6195,9026802,8,2,100,1,12826,-1,0,0,9026120,0,0,'Spitelash Siren - hit by Polymorph Rank 4 (12826) from a player on quest 9364: sheep, tail in 5 s (phase 1)'),
(9026136,6196,9026802,8,2,100,1,118,-1,0,0,9026120,0,0,'Spitelash Myrmidon - hit by Polymorph Rank 1 (118) from a player on quest 9364: sheep, tail in 5 s (phase 1)'),
(9026137,6196,9026802,8,2,100,1,12824,-1,0,0,9026120,0,0,'Spitelash Myrmidon - hit by Polymorph Rank 2 (12824) from a player on quest 9364: sheep, tail in 5 s (phase 1)'),
(9026138,6196,9026802,8,2,100,1,12825,-1,0,0,9026120,0,0,'Spitelash Myrmidon - hit by Polymorph Rank 3 (12825) from a player on quest 9364: sheep, tail in 5 s (phase 1)'),
(9026139,6196,9026802,8,2,100,1,12826,-1,0,0,9026120,0,0,'Spitelash Myrmidon - hit by Polymorph Rank 4 (12826) from a player on quest 9364: sheep, tail in 5 s (phase 1)'),
(9026140,7885,9026802,8,2,100,1,118,-1,0,0,9026120,0,0,'Spitelash Battlemaster - hit by Polymorph Rank 1 (118) from a player on quest 9364: sheep, tail in 5 s (phase 1)'),
(9026141,7885,9026802,8,2,100,1,12824,-1,0,0,9026120,0,0,'Spitelash Battlemaster - hit by Polymorph Rank 2 (12824) from a player on quest 9364: sheep, tail in 5 s (phase 1)'),
(9026142,7885,9026802,8,2,100,1,12825,-1,0,0,9026120,0,0,'Spitelash Battlemaster - hit by Polymorph Rank 3 (12825) from a player on quest 9364: sheep, tail in 5 s (phase 1)'),
(9026143,7885,9026802,8,2,100,1,12826,-1,0,0,9026120,0,0,'Spitelash Battlemaster - hit by Polymorph Rank 4 (12826) from a player on quest 9364: sheep, tail in 5 s (phase 1)'),
(9026144,7886,9026802,8,2,100,1,118,-1,0,0,9026120,0,0,'Spitelash Enchantress - hit by Polymorph Rank 1 (118) from a player on quest 9364: sheep, tail in 5 s (phase 1)'),
(9026145,7886,9026802,8,2,100,1,12824,-1,0,0,9026120,0,0,'Spitelash Enchantress - hit by Polymorph Rank 2 (12824) from a player on quest 9364: sheep, tail in 5 s (phase 1)'),
(9026146,7886,9026802,8,2,100,1,12825,-1,0,0,9026120,0,0,'Spitelash Enchantress - hit by Polymorph Rank 3 (12825) from a player on quest 9364: sheep, tail in 5 s (phase 1)'),
(9026147,7886,9026802,8,2,100,1,12826,-1,0,0,9026120,0,0,'Spitelash Enchantress - hit by Polymorph Rank 4 (12826) from a player on quest 9364: sheep, tail in 5 s (phase 1)');
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (6190,6193,6194,6195,6196,7885,7886) AND `ai_name`='';
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(9026802,9,9364,1,0,0,0);
