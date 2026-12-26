-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
DELETE FROM `conditions` WHERE `condition_entry` IN (305201);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(305201,8,770,0,0,0,1);
DELETE FROM `creature_ai_events` WHERE `id` IN (298301);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(298301,2983,0,11,0,100,0,0,0,0,0,298301,0,0,'The Plains Vision - spawned: walks the path to Seer Wiserunner');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (298301);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(298301,0,0,60,2,0,2500,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'The Plains Vision - starts its path in 2.5 s, no repeat');
DELETE FROM `creature_movement_scripts` WHERE `id` IN (298301);
INSERT INTO `creature_movement_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(298301,0,0,18,5000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'The Plains Vision - gone 5 s after it reaches Seer Wiserunner');
DELETE FROM `creature_movement_template` WHERE (`entry`=2983 AND `point`=1) OR (`entry`=2983 AND `point`=10) OR (`entry`=2983 AND `point`=11) OR (`entry`=2983 AND `point`=12) OR (`entry`=2983 AND `point`=13) OR (`entry`=2983 AND `point`=14) OR (`entry`=2983 AND `point`=15) OR (`entry`=2983 AND `point`=16) OR (`entry`=2983 AND `point`=17) OR (`entry`=2983 AND `point`=18) OR (`entry`=2983 AND `point`=19) OR (`entry`=2983 AND `point`=2) OR (`entry`=2983 AND `point`=3) OR (`entry`=2983 AND `point`=4) OR (`entry`=2983 AND `point`=5) OR (`entry`=2983 AND `point`=6) OR (`entry`=2983 AND `point`=7) OR (`entry`=2983 AND `point`=8) OR (`entry`=2983 AND `point`=9);
INSERT INTO `creature_movement_template` (`entry`,`point`,`position_x`,`position_y`,`position_z`,`orientation`,`waittime`,`wander_distance`,`script_id`,`path_id`) VALUES
(2983,1,-2237.219970703125,-402.2070007324219,-9.4241304397583,100,10000,0,0,0),
(2983,10,-1828.6300048828125,-30.08139991760254,-11.940400123596191,100,0,0,0,0),
(2983,11,-1796.6600341796875,26.339399337768555,-3.1810901165008545,100,0,0,0,0),
(2983,12,-1742.1800537109375,113.84600067138672,-3.63277006149292,100,0,0,0,0),
(2983,13,-1641.27001953125,185.45199584960938,1.494670033454895,100,0,0,0,0),
(2983,14,-1565.8699951171875,246.90699768066406,5.766900062561035,100,0,0,0,0),
(2983,15,-1550.530029296875,270.84100341796875,16.53730010986328,100,0,0,0,0),
(2983,16,-1536.8800048828125,315.9440002441406,49.003501892089844,100,0,0,0,0),
(2983,17,-1528.780029296875,327.114990234375,59.4182014465332,100,0,0,0,0),
(2983,18,-1520.9100341796875,337.1940002441406,63.81129837036133,100,0,0,0,0),
(2983,19,-1516.1700439453125,350.14599609375,62.56740188598633,100,5000,0,298301,0),
(2983,2,-2177.18994140625,-454.18499755859375,-5.912189960479736,100,0,0,0,0),
(2983,3,-2122.68994140625,-446.4330139160156,-9.261460304260254,100,0,0,0,0),
(2983,4,-2102.449951171875,-423.8999938964844,-5.378920078277588,100,0,0,0,0),
(2983,5,-2052.260009765625,-354.83599853515625,-5.336209774017334,100,0,0,0,0),
(2983,6,-2030.6199951171875,-315.1189880371094,-9.386730194091797,100,0,0,0,0),
(2983,7,-2002.5699462890625,-247.98500061035156,-10.834099769592285,100,0,0,0,0),
(2983,8,-1946.969970703125,-155.27999877929688,-11.312700271606445,100,0,0,0,0),
(2983,9,-1894.8199462890625,-90.15170288085938,-11.300299644470215,100,0,0,0,0);
DELETE FROM `gossip_menu` WHERE (`entry`=305201 AND `text_id`=522) OR (`entry`=305202 AND `text_id`=523);
INSERT INTO `gossip_menu` (`entry`,`text_id`,`script_id`,`condition_id`) VALUES
(305201,522,0,0),
(305202,523,0,0);
DELETE FROM `gossip_menu_option` WHERE (`menu_id`=305201 AND `id`=0);
INSERT INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
(305201,0,0,'Tell me a story, Skorn.',2469,1,1,305202,0,0,0,0,'',0,305201);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (2983) AND `ai_name`='';
UPDATE `creature_template` SET `gossip_menu_id`=305201 WHERE `entry` IN (3052) AND `gossip_menu_id`=0;
DELETE FROM `conditions` WHERE `condition_entry` IN (305201);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(305201,8,770,0,0,0,1);
DELETE FROM `creature_ai_events` WHERE `id` IN (298301);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(298301,2983,0,11,0,100,0,0,0,0,0,298301,0,0,'The Plains Vision - spawned: walks the path to Seer Wiserunner');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (298301);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(298301,0,0,60,2,0,2500,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'The Plains Vision - starts its path in 2.5 s, no repeat');
DELETE FROM `creature_movement_scripts` WHERE `id` IN (298301);
INSERT INTO `creature_movement_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(298301,0,0,18,5000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'The Plains Vision - gone 5 s after it reaches Seer Wiserunner');
DELETE FROM `creature_movement_template` WHERE (`entry`=2983 AND `point`=1) OR (`entry`=2983 AND `point`=10) OR (`entry`=2983 AND `point`=11) OR (`entry`=2983 AND `point`=12) OR (`entry`=2983 AND `point`=13) OR (`entry`=2983 AND `point`=14) OR (`entry`=2983 AND `point`=15) OR (`entry`=2983 AND `point`=16) OR (`entry`=2983 AND `point`=17) OR (`entry`=2983 AND `point`=18) OR (`entry`=2983 AND `point`=19) OR (`entry`=2983 AND `point`=2) OR (`entry`=2983 AND `point`=3) OR (`entry`=2983 AND `point`=4) OR (`entry`=2983 AND `point`=5) OR (`entry`=2983 AND `point`=6) OR (`entry`=2983 AND `point`=7) OR (`entry`=2983 AND `point`=8) OR (`entry`=2983 AND `point`=9);
INSERT INTO `creature_movement_template` (`entry`,`point`,`position_x`,`position_y`,`position_z`,`orientation`,`waittime`,`wander_distance`,`script_id`,`path_id`) VALUES
(2983,1,-2237.219970703125,-402.2070007324219,-9.4241304397583,100,10000,0,0,0),
(2983,10,-1828.6300048828125,-30.08139991760254,-11.940400123596191,100,0,0,0,0),
(2983,11,-1796.6600341796875,26.339399337768555,-3.1810901165008545,100,0,0,0,0),
(2983,12,-1742.1800537109375,113.84600067138672,-3.63277006149292,100,0,0,0,0),
(2983,13,-1641.27001953125,185.45199584960938,1.494670033454895,100,0,0,0,0),
(2983,14,-1565.8699951171875,246.90699768066406,5.766900062561035,100,0,0,0,0),
(2983,15,-1550.530029296875,270.84100341796875,16.53730010986328,100,0,0,0,0),
(2983,16,-1536.8800048828125,315.9440002441406,49.003501892089844,100,0,0,0,0),
(2983,17,-1528.780029296875,327.114990234375,59.4182014465332,100,0,0,0,0),
(2983,18,-1520.9100341796875,337.1940002441406,63.81129837036133,100,0,0,0,0),
(2983,19,-1516.1700439453125,350.14599609375,62.56740188598633,100,5000,0,298301,0),
(2983,2,-2177.18994140625,-454.18499755859375,-5.912189960479736,100,0,0,0,0),
(2983,3,-2122.68994140625,-446.4330139160156,-9.261460304260254,100,0,0,0,0),
(2983,4,-2102.449951171875,-423.8999938964844,-5.378920078277588,100,0,0,0,0),
(2983,5,-2052.260009765625,-354.83599853515625,-5.336209774017334,100,0,0,0,0),
(2983,6,-2030.6199951171875,-315.1189880371094,-9.386730194091797,100,0,0,0,0),
(2983,7,-2002.5699462890625,-247.98500061035156,-10.834099769592285,100,0,0,0,0),
(2983,8,-1946.969970703125,-155.27999877929688,-11.312700271606445,100,0,0,0,0),
(2983,9,-1894.8199462890625,-90.15170288085938,-11.300299644470215,100,0,0,0,0);
DELETE FROM `gossip_menu` WHERE (`entry`=305201 AND `text_id`=522) OR (`entry`=305202 AND `text_id`=523);
INSERT INTO `gossip_menu` (`entry`,`text_id`,`script_id`,`condition_id`) VALUES
(305201,522,0,0),
(305202,523,0,0);
DELETE FROM `gossip_menu_option` WHERE (`menu_id`=305201 AND `id`=0);
INSERT INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
(305201,0,0,'Tell me a story, Skorn.',2469,1,1,305202,0,0,0,0,'',0,305201);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (2983) AND `ai_name`='';
UPDATE `creature_template` SET `gossip_menu_id`=305201 WHERE `entry` IN (3052) AND `gossip_menu_id`=0;
DELETE FROM `conditions` WHERE `condition_entry` IN (305201);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(305201,8,770,0,0,0,1);
DELETE FROM `creature_ai_events` WHERE `id` IN (298301);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(298301,2983,0,11,0,100,0,0,0,0,0,298301,0,0,'The Plains Vision - spawned: walks the path to Seer Wiserunner');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (298301);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(298301,0,0,60,2,0,2500,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'The Plains Vision - starts its path in 2.5 s, no repeat');
DELETE FROM `creature_movement_scripts` WHERE `id` IN (298301);
INSERT INTO `creature_movement_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(298301,0,0,18,5000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'The Plains Vision - gone 5 s after it reaches Seer Wiserunner');
DELETE FROM `creature_movement_template` WHERE (`entry`=2983 AND `point`=1) OR (`entry`=2983 AND `point`=10) OR (`entry`=2983 AND `point`=11) OR (`entry`=2983 AND `point`=12) OR (`entry`=2983 AND `point`=13) OR (`entry`=2983 AND `point`=14) OR (`entry`=2983 AND `point`=15) OR (`entry`=2983 AND `point`=16) OR (`entry`=2983 AND `point`=17) OR (`entry`=2983 AND `point`=18) OR (`entry`=2983 AND `point`=19) OR (`entry`=2983 AND `point`=2) OR (`entry`=2983 AND `point`=3) OR (`entry`=2983 AND `point`=4) OR (`entry`=2983 AND `point`=5) OR (`entry`=2983 AND `point`=6) OR (`entry`=2983 AND `point`=7) OR (`entry`=2983 AND `point`=8) OR (`entry`=2983 AND `point`=9);
INSERT INTO `creature_movement_template` (`entry`,`point`,`position_x`,`position_y`,`position_z`,`orientation`,`waittime`,`wander_distance`,`script_id`,`path_id`) VALUES
(2983,1,-2237.219970703125,-402.2070007324219,-9.4241304397583,100,10000,0,0,0),
(2983,10,-1828.6300048828125,-30.08139991760254,-11.940400123596191,100,0,0,0,0),
(2983,11,-1796.6600341796875,26.339399337768555,-3.1810901165008545,100,0,0,0,0),
(2983,12,-1742.1800537109375,113.84600067138672,-3.63277006149292,100,0,0,0,0),
(2983,13,-1641.27001953125,185.45199584960938,1.494670033454895,100,0,0,0,0),
(2983,14,-1565.8699951171875,246.90699768066406,5.766900062561035,100,0,0,0,0),
(2983,15,-1550.530029296875,270.84100341796875,16.53730010986328,100,0,0,0,0),
(2983,16,-1536.8800048828125,315.9440002441406,49.003501892089844,100,0,0,0,0),
(2983,17,-1528.780029296875,327.114990234375,59.4182014465332,100,0,0,0,0),
(2983,18,-1520.9100341796875,337.1940002441406,63.81129837036133,100,0,0,0,0),
(2983,19,-1516.1700439453125,350.14599609375,62.56740188598633,100,5000,0,298301,0),
(2983,2,-2177.18994140625,-454.18499755859375,-5.912189960479736,100,0,0,0,0),
(2983,3,-2122.68994140625,-446.4330139160156,-9.261460304260254,100,0,0,0,0),
(2983,4,-2102.449951171875,-423.8999938964844,-5.378920078277588,100,0,0,0,0),
(2983,5,-2052.260009765625,-354.83599853515625,-5.336209774017334,100,0,0,0,0),
(2983,6,-2030.6199951171875,-315.1189880371094,-9.386730194091797,100,0,0,0,0),
(2983,7,-2002.5699462890625,-247.98500061035156,-10.834099769592285,100,0,0,0,0),
(2983,8,-1946.969970703125,-155.27999877929688,-11.312700271606445,100,0,0,0,0),
(2983,9,-1894.8199462890625,-90.15170288085938,-11.300299644470215,100,0,0,0,0);
DELETE FROM `gossip_menu` WHERE (`entry`=305201 AND `text_id`=522) OR (`entry`=305202 AND `text_id`=523);
INSERT INTO `gossip_menu` (`entry`,`text_id`,`script_id`,`condition_id`) VALUES
(305201,522,0,0),
(305202,523,0,0);
DELETE FROM `gossip_menu_option` WHERE (`menu_id`=305201 AND `id`=0);
INSERT INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
(305201,0,0,'Tell me a story, Skorn.',2469,1,1,305202,0,0,0,0,'',0,305201);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (2983) AND `ai_name`='';
UPDATE `creature_template` SET `gossip_menu_id`=305201 WHERE `entry` IN (3052) AND `gossip_menu_id`=0;
DELETE FROM `conditions` WHERE `condition_entry` IN (305201);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(305201,8,770,0,0,0,1);
DELETE FROM `creature_ai_events` WHERE `id` IN (298301);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(298301,2983,0,11,0,100,0,0,0,0,0,298301,0,0,'The Plains Vision - spawned: walks the path to Seer Wiserunner');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (298301);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(298301,0,0,60,2,0,2500,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'The Plains Vision - starts its path in 2.5 s, no repeat');
DELETE FROM `creature_movement_scripts` WHERE `id` IN (298301);
INSERT INTO `creature_movement_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(298301,0,0,18,5000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'The Plains Vision - gone 5 s after it reaches Seer Wiserunner');
DELETE FROM `creature_movement_template` WHERE (`entry`=2983 AND `point`=1) OR (`entry`=2983 AND `point`=10) OR (`entry`=2983 AND `point`=11) OR (`entry`=2983 AND `point`=12) OR (`entry`=2983 AND `point`=13) OR (`entry`=2983 AND `point`=14) OR (`entry`=2983 AND `point`=15) OR (`entry`=2983 AND `point`=16) OR (`entry`=2983 AND `point`=17) OR (`entry`=2983 AND `point`=18) OR (`entry`=2983 AND `point`=19) OR (`entry`=2983 AND `point`=2) OR (`entry`=2983 AND `point`=3) OR (`entry`=2983 AND `point`=4) OR (`entry`=2983 AND `point`=5) OR (`entry`=2983 AND `point`=6) OR (`entry`=2983 AND `point`=7) OR (`entry`=2983 AND `point`=8) OR (`entry`=2983 AND `point`=9);
INSERT INTO `creature_movement_template` (`entry`,`point`,`position_x`,`position_y`,`position_z`,`orientation`,`waittime`,`wander_distance`,`script_id`,`path_id`) VALUES
(2983,1,-2237.219970703125,-402.2070007324219,-9.4241304397583,100,10000,0,0,0),
(2983,10,-1828.6300048828125,-30.08139991760254,-11.940400123596191,100,0,0,0,0),
(2983,11,-1796.6600341796875,26.339399337768555,-3.1810901165008545,100,0,0,0,0),
(2983,12,-1742.1800537109375,113.84600067138672,-3.63277006149292,100,0,0,0,0),
(2983,13,-1641.27001953125,185.45199584960938,1.494670033454895,100,0,0,0,0),
(2983,14,-1565.8699951171875,246.90699768066406,5.766900062561035,100,0,0,0,0),
(2983,15,-1550.530029296875,270.84100341796875,16.53730010986328,100,0,0,0,0),
(2983,16,-1536.8800048828125,315.9440002441406,49.003501892089844,100,0,0,0,0),
(2983,17,-1528.780029296875,327.114990234375,59.4182014465332,100,0,0,0,0),
(2983,18,-1520.9100341796875,337.1940002441406,63.81129837036133,100,0,0,0,0),
(2983,19,-1516.1700439453125,350.14599609375,62.56740188598633,100,5000,0,298301,0),
(2983,2,-2177.18994140625,-454.18499755859375,-5.912189960479736,100,0,0,0,0),
(2983,3,-2122.68994140625,-446.4330139160156,-9.261460304260254,100,0,0,0,0),
(2983,4,-2102.449951171875,-423.8999938964844,-5.378920078277588,100,0,0,0,0),
(2983,5,-2052.260009765625,-354.83599853515625,-5.336209774017334,100,0,0,0,0),
(2983,6,-2030.6199951171875,-315.1189880371094,-9.386730194091797,100,0,0,0,0),
(2983,7,-2002.5699462890625,-247.98500061035156,-10.834099769592285,100,0,0,0,0),
(2983,8,-1946.969970703125,-155.27999877929688,-11.312700271606445,100,0,0,0,0),
(2983,9,-1894.8199462890625,-90.15170288085938,-11.300299644470215,100,0,0,0,0);
DELETE FROM `gossip_menu` WHERE (`entry`=305201 AND `text_id`=522) OR (`entry`=305202 AND `text_id`=523);
INSERT INTO `gossip_menu` (`entry`,`text_id`,`script_id`,`condition_id`) VALUES
(305201,522,0,0),
(305202,523,0,0);
DELETE FROM `gossip_menu_option` WHERE (`menu_id`=305201 AND `id`=0);
INSERT INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
(305201,0,0,'Tell me a story, Skorn.',2469,1,1,305202,0,0,0,0,'',0,305201);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (2983) AND `ai_name`='';
UPDATE `creature_template` SET `gossip_menu_id`=305201 WHERE `entry` IN (3052) AND `gossip_menu_id`=0;
DELETE FROM `conditions` WHERE `condition_entry` IN (305201);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(305201,8,770,0,0,0,1);
DELETE FROM `creature_ai_events` WHERE `id` IN (298301);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(298301,2983,0,11,0,100,0,0,0,0,0,298301,0,0,'The Plains Vision - spawned: walks the path to Seer Wiserunner');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (298301);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(298301,0,0,60,2,0,2500,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'The Plains Vision - starts its path in 2.5 s, no repeat');
DELETE FROM `creature_movement_scripts` WHERE `id` IN (298301);
INSERT INTO `creature_movement_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(298301,0,0,18,5000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'The Plains Vision - gone 5 s after it reaches Seer Wiserunner');
DELETE FROM `creature_movement_template` WHERE (`entry`=2983 AND `point`=1) OR (`entry`=2983 AND `point`=10) OR (`entry`=2983 AND `point`=11) OR (`entry`=2983 AND `point`=12) OR (`entry`=2983 AND `point`=13) OR (`entry`=2983 AND `point`=14) OR (`entry`=2983 AND `point`=15) OR (`entry`=2983 AND `point`=16) OR (`entry`=2983 AND `point`=17) OR (`entry`=2983 AND `point`=18) OR (`entry`=2983 AND `point`=19) OR (`entry`=2983 AND `point`=2) OR (`entry`=2983 AND `point`=3) OR (`entry`=2983 AND `point`=4) OR (`entry`=2983 AND `point`=5) OR (`entry`=2983 AND `point`=6) OR (`entry`=2983 AND `point`=7) OR (`entry`=2983 AND `point`=8) OR (`entry`=2983 AND `point`=9);
INSERT INTO `creature_movement_template` (`entry`,`point`,`position_x`,`position_y`,`position_z`,`orientation`,`waittime`,`wander_distance`,`script_id`,`path_id`) VALUES
(2983,1,-2237.219970703125,-402.2070007324219,-9.4241304397583,100,10000,0,0,0),
(2983,10,-1828.6300048828125,-30.08139991760254,-11.940400123596191,100,0,0,0,0),
(2983,11,-1796.6600341796875,26.339399337768555,-3.1810901165008545,100,0,0,0,0),
(2983,12,-1742.1800537109375,113.84600067138672,-3.63277006149292,100,0,0,0,0),
(2983,13,-1641.27001953125,185.45199584960938,1.494670033454895,100,0,0,0,0),
(2983,14,-1565.8699951171875,246.90699768066406,5.766900062561035,100,0,0,0,0),
(2983,15,-1550.530029296875,270.84100341796875,16.53730010986328,100,0,0,0,0),
(2983,16,-1536.8800048828125,315.9440002441406,49.003501892089844,100,0,0,0,0),
(2983,17,-1528.780029296875,327.114990234375,59.4182014465332,100,0,0,0,0),
(2983,18,-1520.9100341796875,337.1940002441406,63.81129837036133,100,0,0,0,0),
(2983,19,-1516.1700439453125,350.14599609375,62.56740188598633,100,5000,0,298301,0),
(2983,2,-2177.18994140625,-454.18499755859375,-5.912189960479736,100,0,0,0,0),
(2983,3,-2122.68994140625,-446.4330139160156,-9.261460304260254,100,0,0,0,0),
(2983,4,-2102.449951171875,-423.8999938964844,-5.378920078277588,100,0,0,0,0),
(2983,5,-2052.260009765625,-354.83599853515625,-5.336209774017334,100,0,0,0,0),
(2983,6,-2030.6199951171875,-315.1189880371094,-9.386730194091797,100,0,0,0,0),
(2983,7,-2002.5699462890625,-247.98500061035156,-10.834099769592285,100,0,0,0,0),
(2983,8,-1946.969970703125,-155.27999877929688,-11.312700271606445,100,0,0,0,0),
(2983,9,-1894.8199462890625,-90.15170288085938,-11.300299644470215,100,0,0,0,0);
DELETE FROM `gossip_menu` WHERE (`entry`=305201 AND `text_id`=522) OR (`entry`=305202 AND `text_id`=523);
INSERT INTO `gossip_menu` (`entry`,`text_id`,`script_id`,`condition_id`) VALUES
(305201,522,0,0),
(305202,523,0,0);
DELETE FROM `gossip_menu_option` WHERE (`menu_id`=305201 AND `id`=0);
INSERT INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
(305201,0,0,'Tell me a story, Skorn.',2469,1,1,305202,0,0,0,0,'',0,305201);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (2983) AND `ai_name`='';
UPDATE `creature_template` SET `gossip_menu_id`=305201 WHERE `entry` IN (3052) AND `gossip_menu_id`=0;
DELETE FROM `conditions` WHERE `condition_entry` IN (305201);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(305201,8,770,0,0,0,1);
DELETE FROM `creature_ai_events` WHERE `id` IN (298301);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(298301,2983,0,11,0,100,0,0,0,0,0,298301,0,0,'The Plains Vision - spawned: walks the path to Seer Wiserunner');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (298301);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(298301,0,0,60,2,0,2500,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'The Plains Vision - starts its path in 2.5 s, no repeat');
DELETE FROM `creature_movement_scripts` WHERE `id` IN (298301);
INSERT INTO `creature_movement_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(298301,0,0,18,5000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'The Plains Vision - gone 5 s after it reaches Seer Wiserunner');
DELETE FROM `creature_movement_template` WHERE (`entry`=2983 AND `point`=1) OR (`entry`=2983 AND `point`=10) OR (`entry`=2983 AND `point`=11) OR (`entry`=2983 AND `point`=12) OR (`entry`=2983 AND `point`=13) OR (`entry`=2983 AND `point`=14) OR (`entry`=2983 AND `point`=15) OR (`entry`=2983 AND `point`=16) OR (`entry`=2983 AND `point`=17) OR (`entry`=2983 AND `point`=18) OR (`entry`=2983 AND `point`=19) OR (`entry`=2983 AND `point`=2) OR (`entry`=2983 AND `point`=3) OR (`entry`=2983 AND `point`=4) OR (`entry`=2983 AND `point`=5) OR (`entry`=2983 AND `point`=6) OR (`entry`=2983 AND `point`=7) OR (`entry`=2983 AND `point`=8) OR (`entry`=2983 AND `point`=9);
INSERT INTO `creature_movement_template` (`entry`,`point`,`position_x`,`position_y`,`position_z`,`orientation`,`waittime`,`wander_distance`,`script_id`,`path_id`) VALUES
(2983,1,-2237.219970703125,-402.2070007324219,-9.4241304397583,100,10000,0,0,0),
(2983,10,-1828.6300048828125,-30.08139991760254,-11.940400123596191,100,0,0,0,0),
(2983,11,-1796.6600341796875,26.339399337768555,-3.1810901165008545,100,0,0,0,0),
(2983,12,-1742.1800537109375,113.84600067138672,-3.63277006149292,100,0,0,0,0),
(2983,13,-1641.27001953125,185.45199584960938,1.494670033454895,100,0,0,0,0),
(2983,14,-1565.8699951171875,246.90699768066406,5.766900062561035,100,0,0,0,0),
(2983,15,-1550.530029296875,270.84100341796875,16.53730010986328,100,0,0,0,0),
(2983,16,-1536.8800048828125,315.9440002441406,49.003501892089844,100,0,0,0,0),
(2983,17,-1528.780029296875,327.114990234375,59.4182014465332,100,0,0,0,0),
(2983,18,-1520.9100341796875,337.1940002441406,63.81129837036133,100,0,0,0,0),
(2983,19,-1516.1700439453125,350.14599609375,62.56740188598633,100,5000,0,298301,0),
(2983,2,-2177.18994140625,-454.18499755859375,-5.912189960479736,100,0,0,0,0),
(2983,3,-2122.68994140625,-446.4330139160156,-9.261460304260254,100,0,0,0,0),
(2983,4,-2102.449951171875,-423.8999938964844,-5.378920078277588,100,0,0,0,0),
(2983,5,-2052.260009765625,-354.83599853515625,-5.336209774017334,100,0,0,0,0),
(2983,6,-2030.6199951171875,-315.1189880371094,-9.386730194091797,100,0,0,0,0),
(2983,7,-2002.5699462890625,-247.98500061035156,-10.834099769592285,100,0,0,0,0),
(2983,8,-1946.969970703125,-155.27999877929688,-11.312700271606445,100,0,0,0,0),
(2983,9,-1894.8199462890625,-90.15170288085938,-11.300299644470215,100,0,0,0,0);
DELETE FROM `gossip_menu` WHERE (`entry`=305201 AND `text_id`=522) OR (`entry`=305202 AND `text_id`=523);
INSERT INTO `gossip_menu` (`entry`,`text_id`,`script_id`,`condition_id`) VALUES
(305201,522,0,0),
(305202,523,0,0);
DELETE FROM `gossip_menu_option` WHERE (`menu_id`=305201 AND `id`=0);
INSERT INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
(305201,0,0,'Tell me a story, Skorn.',2469,1,1,305202,0,0,0,0,'',0,305201);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (2983) AND `ai_name`='';
UPDATE `creature_template` SET `gossip_menu_id`=305201 WHERE `entry` IN (3052) AND `gossip_menu_id`=0;
DELETE FROM `conditions` WHERE `condition_entry` IN (305201);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(305201,8,770,0,0,0,1);
DELETE FROM `creature_ai_events` WHERE `id` IN (298301);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(298301,2983,0,11,0,100,0,0,0,0,0,298301,0,0,'The Plains Vision - spawned: walks the path to Seer Wiserunner');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (298301);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(298301,0,0,60,2,0,2500,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'The Plains Vision - starts its path in 2.5 s, no repeat');
DELETE FROM `creature_movement_scripts` WHERE `id` IN (298301);
INSERT INTO `creature_movement_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(298301,0,0,18,5000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'The Plains Vision - gone 5 s after it reaches Seer Wiserunner');
DELETE FROM `creature_movement_template` WHERE (`entry`=2983 AND `point`=1) OR (`entry`=2983 AND `point`=10) OR (`entry`=2983 AND `point`=11) OR (`entry`=2983 AND `point`=12) OR (`entry`=2983 AND `point`=13) OR (`entry`=2983 AND `point`=14) OR (`entry`=2983 AND `point`=15) OR (`entry`=2983 AND `point`=16) OR (`entry`=2983 AND `point`=17) OR (`entry`=2983 AND `point`=18) OR (`entry`=2983 AND `point`=19) OR (`entry`=2983 AND `point`=2) OR (`entry`=2983 AND `point`=3) OR (`entry`=2983 AND `point`=4) OR (`entry`=2983 AND `point`=5) OR (`entry`=2983 AND `point`=6) OR (`entry`=2983 AND `point`=7) OR (`entry`=2983 AND `point`=8) OR (`entry`=2983 AND `point`=9);
INSERT INTO `creature_movement_template` (`entry`,`point`,`position_x`,`position_y`,`position_z`,`orientation`,`waittime`,`wander_distance`,`script_id`,`path_id`) VALUES
(2983,1,-2237.219970703125,-402.2070007324219,-9.4241304397583,100,10000,0,0,0),
(2983,10,-1828.6300048828125,-30.08139991760254,-11.940400123596191,100,0,0,0,0),
(2983,11,-1796.6600341796875,26.339399337768555,-3.1810901165008545,100,0,0,0,0),
(2983,12,-1742.1800537109375,113.84600067138672,-3.63277006149292,100,0,0,0,0),
(2983,13,-1641.27001953125,185.45199584960938,1.494670033454895,100,0,0,0,0),
(2983,14,-1565.8699951171875,246.90699768066406,5.766900062561035,100,0,0,0,0),
(2983,15,-1550.530029296875,270.84100341796875,16.53730010986328,100,0,0,0,0),
(2983,16,-1536.8800048828125,315.9440002441406,49.003501892089844,100,0,0,0,0),
(2983,17,-1528.780029296875,327.114990234375,59.4182014465332,100,0,0,0,0),
(2983,18,-1520.9100341796875,337.1940002441406,63.81129837036133,100,0,0,0,0),
(2983,19,-1516.1700439453125,350.14599609375,62.56740188598633,100,5000,0,298301,0),
(2983,2,-2177.18994140625,-454.18499755859375,-5.912189960479736,100,0,0,0,0),
(2983,3,-2122.68994140625,-446.4330139160156,-9.261460304260254,100,0,0,0,0),
(2983,4,-2102.449951171875,-423.8999938964844,-5.378920078277588,100,0,0,0,0),
(2983,5,-2052.260009765625,-354.83599853515625,-5.336209774017334,100,0,0,0,0),
(2983,6,-2030.6199951171875,-315.1189880371094,-9.386730194091797,100,0,0,0,0),
(2983,7,-2002.5699462890625,-247.98500061035156,-10.834099769592285,100,0,0,0,0),
(2983,8,-1946.969970703125,-155.27999877929688,-11.312700271606445,100,0,0,0,0),
(2983,9,-1894.8199462890625,-90.15170288085938,-11.300299644470215,100,0,0,0,0);
DELETE FROM `gossip_menu` WHERE (`entry`=305201 AND `text_id`=522) OR (`entry`=305202 AND `text_id`=523);
INSERT INTO `gossip_menu` (`entry`,`text_id`,`script_id`,`condition_id`) VALUES
(305201,522,0,0),
(305202,523,0,0);
DELETE FROM `gossip_menu_option` WHERE (`menu_id`=305201 AND `id`=0);
INSERT INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
(305201,0,0,'Tell me a story, Skorn.',2469,1,1,305202,0,0,0,0,'',0,305201);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (2983) AND `ai_name`='';
UPDATE `creature_template` SET `gossip_menu_id`=305201 WHERE `entry` IN (3052) AND `gossip_menu_id`=0;
