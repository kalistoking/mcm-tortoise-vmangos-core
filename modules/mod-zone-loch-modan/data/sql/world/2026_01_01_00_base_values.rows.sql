-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
DELETE FROM `conditions` WHERE `condition_entry` IN (3800004,3800005,3800006,3800007);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(3800004,36,3800020,0,0,0,0),
(3800005,36,3800040,0,0,0,0),
(3800006,-1,1000,999,230126,0,0),
(3800007,-2,230130,3800006,0,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (3800030,3800031,3800032,3800033,3800034,3800035);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(3800030,1379,3800004,29,0,100,1,2,18,0,0,3800030,0,0,'Miran - point 19 reached: 510 and the two raiders'),
(3800031,1379,3800004,29,0,100,1,2,22,0,0,3800031,0,0,'Miran - point 23 reached: 498, the group credit, the 30 s wait'),
(3800032,1379,3800004,29,0,100,1,2,23,0,0,3800032,0,0,'Miran - point 24 reached: the end of the path'),
(3800033,1379,3800004,1,0,100,1,1000,1000,1000,1000,3800033,0,0,'Miran - every second out of combat while he escorts: help the player'),
(3800034,1379,0,25,0,100,1,2149,0,0,0,3800034,0,0,'Miran - a raider he summoned died: 511 when none is left'),
(3800035,1380,3800005,6,0,100,0,0,0,0,0,3800035,0,0,'Saean - died while the ambush runs: it is over');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (3800030,3800031,3800032,3800033,3800034,3800035);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(3800030,0,0,0,0,0,0,0,0,0,0,0,510,0,0,0,0,0,0,0,0,'Miran - text 510 (loch_modan.cpp:81)'),
(3800030,0,1,10,2149,180000,0,0,0,0,0,0,0,3800011,8,3,-5691.93017578125,-3745.909912109375,319.15899658203125,2.2100000381469727,0,'Miran summons Dark Iron Raider 1, timed 180 s, it attacks him (loch_modan.cpp:82, :110)'),
(3800030,0,2,10,2149,180000,0,0,0,0,0,0,0,0,8,3,-5706.97998046875,-3745.389892578125,318.7279968261719,1.0399999618530273,0,'Miran summons Dark Iron Raider 2, timed 180 s, it attacks him (loch_modan.cpp:83, :110)'),
(3800031,0,0,0,0,0,0,0,0,0,0,0,498,0,0,0,0,0,0,0,0,'Miran - text 498 (loch_modan.cpp:86)'),
(3800031,0,1,7,309,0,2,0,3800020,0,23,16,0,0,0,0,0,0,0,0,0,'GroupEventHappens for the starter and the group at reward distance of him (loch_modan.cpp:87-88)'),
(3800031,0,2,39,3800012,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'the 30 s wait of point 23, out of combat (ScriptedEscortAI.cpp:248)'),
(3800032,0,0,39,3800013,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'the end of the path (ScriptedEscortAI.cpp:252-283)'),
(3800033,0,0,72,0,0,0,0,3800020,0,23,16,0,0,0,0,0,0,0,0,0,'attacks the player foe within 40 yd (ScriptedEscortAI.cpp:95-134, the player of the escort only)'),
(3800034,0,0,31,2149,60,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over while a living raider is within 60 yd of him (loch_modan.cpp:97-98, the dying one is dead already)'),
(3800034,0,1,0,0,0,0,0,0,0,0,0,511,0,0,0,0,0,0,0,0,'Miran - text 511 (loch_modan.cpp:99)'),
(3800035,0,0,62,3800040,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'the ambush is over, a new one can start (loch_modan.cpp:183-191)');
DELETE FROM `creature_movement_template` WHERE (`entry`=1379 AND `point`=1) OR (`entry`=1379 AND `point`=10) OR (`entry`=1379 AND `point`=11) OR (`entry`=1379 AND `point`=12) OR (`entry`=1379 AND `point`=13) OR (`entry`=1379 AND `point`=14) OR (`entry`=1379 AND `point`=15) OR (`entry`=1379 AND `point`=16) OR (`entry`=1379 AND `point`=17) OR (`entry`=1379 AND `point`=18) OR (`entry`=1379 AND `point`=19) OR (`entry`=1379 AND `point`=2) OR (`entry`=1379 AND `point`=20) OR (`entry`=1379 AND `point`=21) OR (`entry`=1379 AND `point`=22) OR (`entry`=1379 AND `point`=23) OR (`entry`=1379 AND `point`=24) OR (`entry`=1379 AND `point`=3) OR (`entry`=1379 AND `point`=4) OR (`entry`=1379 AND `point`=5) OR (`entry`=1379 AND `point`=6) OR (`entry`=1379 AND `point`=7) OR (`entry`=1379 AND `point`=8) OR (`entry`=1379 AND `point`=9);
INSERT INTO `creature_movement_template` (`entry`,`point`,`position_x`,`position_y`,`position_z`,`orientation`,`waittime`,`wander_distance`,`script_id`,`path_id`) VALUES
(1379,1,-5751.1201171875,-3441.010009765625,301.7430114746094,100,0,0,0,0),
(1379,10,-5677.0498046875,-3594.35009765625,311.5270080566406,100,0,0,0,0),
(1379,11,-5674.39013671875,-3605.18994140625,312.239013671875,100,0,0,0,0),
(1379,12,-5674.4501953125,-3614.389892578125,312.3370056152344,100,0,0,0,0),
(1379,13,-5673.0498046875,-3630.56005859375,311.1050109863281,100,0,0,0,0),
(1379,14,-5680.33984375,-3645.43994140625,315.18499755859375,100,0,0,0,0),
(1379,15,-5684.4599609375,-3650.050048828125,314.68701171875,100,0,0,0,0),
(1379,16,-5693.89990234375,-3674.139892578125,313.0299987792969,100,0,0,0,0),
(1379,17,-5701.43017578125,-3712.5400390625,313.9590148925781,100,0,0,0,0),
(1379,18,-5698.7900390625,-3720.8798828125,316.9429931640625,100,0,0,0,0),
(1379,19,-5699.9501953125,-3733.6298828125,318.59698486328125,100,0,0,0,0),
(1379,2,-5738.580078125,-3485.139892578125,302.4100036621094,100,0,0,0,0),
(1379,20,-5698.60986328125,-3754.739990234375,322.0469970703125,100,0,0,0,0),
(1379,21,-5688.68017578125,-3769,323.9570007324219,100,0,0,0,0),
(1379,22,-5688.14013671875,-3782.64990234375,322.6669921875,100,0,0,0,0),
(1379,23,-5699.22998046875,-3792.64990234375,322.447998046875,100,30000,0,0,0),
(1379,24,-5700.7998046875,-3792.780029296875,322.5880126953125,100,0,0,0,0),
(1379,3,-5721.6201171875,-3507.85009765625,304.010986328125,100,0,0,0,0),
(1379,4,-5710.2099609375,-3527.969970703125,304.7080078125,100,0,0,0,0),
(1379,5,-5706.919921875,-3542.889892578125,304.8710021972656,100,0,0,0,0),
(1379,6,-5701.52978515625,-3551.239990234375,305.9620056152344,100,0,0,0,0),
(1379,7,-5699.52978515625,-3555.68994140625,306.5050048828125,100,0,0,0,0),
(1379,8,-5690.56005859375,-3571.97998046875,309.0350036621094,100,0,0,0,0),
(1379,9,-5678.60986328125,-3587.169921875,310.60699462890625,100,0,0,0,0);
DELETE FROM `generic_scripts` WHERE `id` IN (3800011,3800012,3800013,3800021);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(3800011,0,0,0,0,0,0,0,0,0,0,0,1936,0,0,0,0,0,0,0,0,'Dark Iron Raider - text 1936, the first of the two (loch_modan.cpp:107-108)'),
(3800012,0,0,20,0,0,0,1,0,0,0,16,0,0,0,0,0,0,0,0,3800004,'stands at the point: idle, the path dropped, so no evade walks him on (ScriptedEscortAI.cpp:248)'),
(3800012,0,1,34,1,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,3800004,'home on the spot: a fight here ends with him back at the point (ScriptedEscortAI.cpp:210)'),
(3800012,1,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 1 of 30, counted only while he has no victim (over with the escort)'),
(3800012,2,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 2 of 30, counted only while he has no victim (over with the escort)'),
(3800012,3,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 3 of 30, counted only while he has no victim (over with the escort)'),
(3800012,4,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 4 of 30, counted only while he has no victim (over with the escort)'),
(3800012,5,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 5 of 30, counted only while he has no victim (over with the escort)'),
(3800012,6,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 6 of 30, counted only while he has no victim (over with the escort)'),
(3800012,7,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 7 of 30, counted only while he has no victim (over with the escort)'),
(3800012,8,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 8 of 30, counted only while he has no victim (over with the escort)'),
(3800012,9,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 9 of 30, counted only while he has no victim (over with the escort)'),
(3800012,10,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 10 of 30, counted only while he has no victim (over with the escort)'),
(3800012,11,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 11 of 30, counted only while he has no victim (over with the escort)'),
(3800012,12,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 12 of 30, counted only while he has no victim (over with the escort)'),
(3800012,13,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 13 of 30, counted only while he has no victim (over with the escort)'),
(3800012,14,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 14 of 30, counted only while he has no victim (over with the escort)'),
(3800012,15,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 15 of 30, counted only while he has no victim (over with the escort)'),
(3800012,16,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 16 of 30, counted only while he has no victim (over with the escort)'),
(3800012,17,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 17 of 30, counted only while he has no victim (over with the escort)'),
(3800012,18,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 18 of 30, counted only while he has no victim (over with the escort)'),
(3800012,19,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 19 of 30, counted only while he has no victim (over with the escort)'),
(3800012,20,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 20 of 30, counted only while he has no victim (over with the escort)'),
(3800012,21,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 21 of 30, counted only while he has no victim (over with the escort)'),
(3800012,22,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 22 of 30, counted only while he has no victim (over with the escort)'),
(3800012,23,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 23 of 30, counted only while he has no victim (over with the escort)'),
(3800012,24,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 24 of 30, counted only while he has no victim (over with the escort)'),
(3800012,25,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 25 of 30, counted only while he has no victim (over with the escort)'),
(3800012,26,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 26 of 30, counted only while he has no victim (over with the escort)'),
(3800012,27,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 27 of 30, counted only while he has no victim (over with the escort)'),
(3800012,28,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 28 of 30, counted only while he has no victim (over with the escort)'),
(3800012,29,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 29 of 30, counted only while he has no victim (over with the escort)'),
(3800012,30,0,34,2,0,0,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'home back at his spawn point (the C++ walks by points and never sets one, ScriptedEscortAI.cpp:294)'),
(3800012,30,1,60,2,23,0,0,0,0,0,144,0,0,0,0,0,0,0,0,3800004,'walks on from point 23 to 24 (key 23 = template point 24)'),
(3800013,0,0,4,147,2,1,0,0,0,0,0,0,0,0,0,0,0,0,0,3800004,'the quest giver flag back (ScriptedEscortAI.cpp:274)'),
(3800013,0,1,62,3800020,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,3800004,'the escort ends in success'),
(3800013,0,2,34,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'home back at his spawn point before he goes (the core keeps it into the respawn)'),
(3800013,0,3,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'he disappears and comes back at his respawn (ScriptedEscortAI.cpp:275)'),
(3800021,0,0,70,309,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'the starter and his group fail the quest (ScriptedEscortAI.cpp:168-178)'),
(3800021,0,1,4,147,2,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the quest giver flag back (ScriptedEscortAI.cpp:332-349)'),
(3800021,0,2,34,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'home back at his spawn point before he goes (the core keeps it into the respawn)'),
(3800021,0,3,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1000,'he disappears if alive and comes back at his respawn (ScriptedEscortAI.cpp:332-349)');
DELETE FROM `quest_start_scripts` WHERE `id` IN (309);
INSERT INTO `quest_start_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(309,0,0,32,230121,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over when the module holds the name npc_miran: its C++ runs the escort (loch_modan.cpp:115-123)'),
(309,0,1,32,3800004,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over if the escort already runs (the C++ Start is refused while it escorts, ScriptedEscortAI.cpp:476)'),
(309,0,2,32,999,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over while Miran is in combat (the C++ Start is refused then, ScriptedEscortAI.cpp:470)'),
(309,0,3,4,147,2,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'no quest giver flag while he walks (ScriptedEscortAI.cpp:513)'),
(309,0,4,61,3800020,3600,0,0,0,0,0,0,0,0,3800007,3800021,0,0,0,0,0,'the escort: one hour, ends at the last point, fails with him or the player (ScriptedEscortAI.cpp:168-178 and :307-327)'),
(309,0,5,25,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'walks (loch_modan.cpp:120 Start(false))'),
(309,0,6,60,2,0,2500,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'walks the path of his entry from point 1, the first wait 2.5 s (ScriptedEscortAI.cpp:30)');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(230126,1025,2,100,0,0,0),
(230130,1025,1,0,0,0,0);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (1379,1380) AND `ai_name`='';
UPDATE `quest_template` SET `StartScript`=309 WHERE `entry` IN (309) AND `StartScript`=0;
DELETE FROM `conditions` WHERE `condition_entry` IN (3800004,3800005,3800006,3800007);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(3800004,36,3800020,0,0,0,0),
(3800005,36,3800040,0,0,0,0),
(3800006,-1,1000,999,230126,0,0),
(3800007,-2,230130,3800006,0,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (3800030,3800031,3800032,3800033,3800034,3800035);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(3800030,1379,3800004,29,0,100,1,2,18,0,0,3800030,0,0,'Miran - point 19 reached: 510 and the two raiders'),
(3800031,1379,3800004,29,0,100,1,2,22,0,0,3800031,0,0,'Miran - point 23 reached: 498, the group credit, the 30 s wait'),
(3800032,1379,3800004,29,0,100,1,2,23,0,0,3800032,0,0,'Miran - point 24 reached: the end of the path'),
(3800033,1379,3800004,1,0,100,1,1000,1000,1000,1000,3800033,0,0,'Miran - every second out of combat while he escorts: help the player'),
(3800034,1379,0,25,0,100,1,2149,0,0,0,3800034,0,0,'Miran - a raider he summoned died: 511 when none is left'),
(3800035,1380,3800005,6,0,100,0,0,0,0,0,3800035,0,0,'Saean - died while the ambush runs: it is over');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (3800030,3800031,3800032,3800033,3800034,3800035);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(3800030,0,0,0,0,0,0,0,0,0,0,0,510,0,0,0,0,0,0,0,0,'Miran - text 510 (loch_modan.cpp:81)'),
(3800030,0,1,10,2149,180000,0,0,0,0,0,0,0,3800011,8,3,-5691.93017578125,-3745.909912109375,319.15899658203125,2.2100000381469727,0,'Miran summons Dark Iron Raider 1, timed 180 s, it attacks him (loch_modan.cpp:82, :110)'),
(3800030,0,2,10,2149,180000,0,0,0,0,0,0,0,0,8,3,-5706.97998046875,-3745.389892578125,318.7279968261719,1.0399999618530273,0,'Miran summons Dark Iron Raider 2, timed 180 s, it attacks him (loch_modan.cpp:83, :110)'),
(3800031,0,0,0,0,0,0,0,0,0,0,0,498,0,0,0,0,0,0,0,0,'Miran - text 498 (loch_modan.cpp:86)'),
(3800031,0,1,7,309,0,2,0,3800020,0,23,16,0,0,0,0,0,0,0,0,0,'GroupEventHappens for the starter and the group at reward distance of him (loch_modan.cpp:87-88)'),
(3800031,0,2,39,3800012,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'the 30 s wait of point 23, out of combat (ScriptedEscortAI.cpp:248)'),
(3800032,0,0,39,3800013,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'the end of the path (ScriptedEscortAI.cpp:252-283)'),
(3800033,0,0,72,0,0,0,0,3800020,0,23,16,0,0,0,0,0,0,0,0,0,'attacks the player foe within 40 yd (ScriptedEscortAI.cpp:95-134, the player of the escort only)'),
(3800034,0,0,31,2149,60,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over while a living raider is within 60 yd of him (loch_modan.cpp:97-98, the dying one is dead already)'),
(3800034,0,1,0,0,0,0,0,0,0,0,0,511,0,0,0,0,0,0,0,0,'Miran - text 511 (loch_modan.cpp:99)'),
(3800035,0,0,62,3800040,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'the ambush is over, a new one can start (loch_modan.cpp:183-191)');
DELETE FROM `creature_movement_template` WHERE (`entry`=1379 AND `point`=1) OR (`entry`=1379 AND `point`=10) OR (`entry`=1379 AND `point`=11) OR (`entry`=1379 AND `point`=12) OR (`entry`=1379 AND `point`=13) OR (`entry`=1379 AND `point`=14) OR (`entry`=1379 AND `point`=15) OR (`entry`=1379 AND `point`=16) OR (`entry`=1379 AND `point`=17) OR (`entry`=1379 AND `point`=18) OR (`entry`=1379 AND `point`=19) OR (`entry`=1379 AND `point`=2) OR (`entry`=1379 AND `point`=20) OR (`entry`=1379 AND `point`=21) OR (`entry`=1379 AND `point`=22) OR (`entry`=1379 AND `point`=23) OR (`entry`=1379 AND `point`=24) OR (`entry`=1379 AND `point`=3) OR (`entry`=1379 AND `point`=4) OR (`entry`=1379 AND `point`=5) OR (`entry`=1379 AND `point`=6) OR (`entry`=1379 AND `point`=7) OR (`entry`=1379 AND `point`=8) OR (`entry`=1379 AND `point`=9);
INSERT INTO `creature_movement_template` (`entry`,`point`,`position_x`,`position_y`,`position_z`,`orientation`,`waittime`,`wander_distance`,`script_id`,`path_id`) VALUES
(1379,1,-5751.1201171875,-3441.010009765625,301.7430114746094,100,0,0,0,0),
(1379,10,-5677.0498046875,-3594.35009765625,311.5270080566406,100,0,0,0,0),
(1379,11,-5674.39013671875,-3605.18994140625,312.239013671875,100,0,0,0,0),
(1379,12,-5674.4501953125,-3614.389892578125,312.3370056152344,100,0,0,0,0),
(1379,13,-5673.0498046875,-3630.56005859375,311.1050109863281,100,0,0,0,0),
(1379,14,-5680.33984375,-3645.43994140625,315.18499755859375,100,0,0,0,0),
(1379,15,-5684.4599609375,-3650.050048828125,314.68701171875,100,0,0,0,0),
(1379,16,-5693.89990234375,-3674.139892578125,313.0299987792969,100,0,0,0,0),
(1379,17,-5701.43017578125,-3712.5400390625,313.9590148925781,100,0,0,0,0),
(1379,18,-5698.7900390625,-3720.8798828125,316.9429931640625,100,0,0,0,0),
(1379,19,-5699.9501953125,-3733.6298828125,318.59698486328125,100,0,0,0,0),
(1379,2,-5738.580078125,-3485.139892578125,302.4100036621094,100,0,0,0,0),
(1379,20,-5698.60986328125,-3754.739990234375,322.0469970703125,100,0,0,0,0),
(1379,21,-5688.68017578125,-3769,323.9570007324219,100,0,0,0,0),
(1379,22,-5688.14013671875,-3782.64990234375,322.6669921875,100,0,0,0,0),
(1379,23,-5699.22998046875,-3792.64990234375,322.447998046875,100,30000,0,0,0),
(1379,24,-5700.7998046875,-3792.780029296875,322.5880126953125,100,0,0,0,0),
(1379,3,-5721.6201171875,-3507.85009765625,304.010986328125,100,0,0,0,0),
(1379,4,-5710.2099609375,-3527.969970703125,304.7080078125,100,0,0,0,0),
(1379,5,-5706.919921875,-3542.889892578125,304.8710021972656,100,0,0,0,0),
(1379,6,-5701.52978515625,-3551.239990234375,305.9620056152344,100,0,0,0,0),
(1379,7,-5699.52978515625,-3555.68994140625,306.5050048828125,100,0,0,0,0),
(1379,8,-5690.56005859375,-3571.97998046875,309.0350036621094,100,0,0,0,0),
(1379,9,-5678.60986328125,-3587.169921875,310.60699462890625,100,0,0,0,0);
DELETE FROM `generic_scripts` WHERE `id` IN (3800011,3800012,3800013,3800021);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(3800011,0,0,0,0,0,0,0,0,0,0,0,1936,0,0,0,0,0,0,0,0,'Dark Iron Raider - text 1936, the first of the two (loch_modan.cpp:107-108)'),
(3800012,0,0,20,0,0,0,1,0,0,0,16,0,0,0,0,0,0,0,0,3800004,'stands at the point: idle, the path dropped, so no evade walks him on (ScriptedEscortAI.cpp:248)'),
(3800012,0,1,34,1,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,3800004,'home on the spot: a fight here ends with him back at the point (ScriptedEscortAI.cpp:210)'),
(3800012,1,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 1 of 30, counted only while he has no victim (over with the escort)'),
(3800012,2,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 2 of 30, counted only while he has no victim (over with the escort)'),
(3800012,3,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 3 of 30, counted only while he has no victim (over with the escort)'),
(3800012,4,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 4 of 30, counted only while he has no victim (over with the escort)'),
(3800012,5,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 5 of 30, counted only while he has no victim (over with the escort)'),
(3800012,6,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 6 of 30, counted only while he has no victim (over with the escort)'),
(3800012,7,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 7 of 30, counted only while he has no victim (over with the escort)'),
(3800012,8,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 8 of 30, counted only while he has no victim (over with the escort)'),
(3800012,9,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 9 of 30, counted only while he has no victim (over with the escort)'),
(3800012,10,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 10 of 30, counted only while he has no victim (over with the escort)'),
(3800012,11,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 11 of 30, counted only while he has no victim (over with the escort)'),
(3800012,12,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 12 of 30, counted only while he has no victim (over with the escort)'),
(3800012,13,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 13 of 30, counted only while he has no victim (over with the escort)'),
(3800012,14,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 14 of 30, counted only while he has no victim (over with the escort)'),
(3800012,15,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 15 of 30, counted only while he has no victim (over with the escort)'),
(3800012,16,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 16 of 30, counted only while he has no victim (over with the escort)'),
(3800012,17,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 17 of 30, counted only while he has no victim (over with the escort)'),
(3800012,18,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 18 of 30, counted only while he has no victim (over with the escort)'),
(3800012,19,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 19 of 30, counted only while he has no victim (over with the escort)'),
(3800012,20,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 20 of 30, counted only while he has no victim (over with the escort)'),
(3800012,21,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 21 of 30, counted only while he has no victim (over with the escort)'),
(3800012,22,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 22 of 30, counted only while he has no victim (over with the escort)'),
(3800012,23,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 23 of 30, counted only while he has no victim (over with the escort)'),
(3800012,24,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 24 of 30, counted only while he has no victim (over with the escort)'),
(3800012,25,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 25 of 30, counted only while he has no victim (over with the escort)'),
(3800012,26,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 26 of 30, counted only while he has no victim (over with the escort)'),
(3800012,27,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 27 of 30, counted only while he has no victim (over with the escort)'),
(3800012,28,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 28 of 30, counted only while he has no victim (over with the escort)'),
(3800012,29,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 29 of 30, counted only while he has no victim (over with the escort)'),
(3800012,30,0,34,2,0,0,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'home back at his spawn point (the C++ walks by points and never sets one, ScriptedEscortAI.cpp:294)'),
(3800012,30,1,60,2,23,0,0,0,0,0,144,0,0,0,0,0,0,0,0,3800004,'walks on from point 23 to 24 (key 23 = template point 24)'),
(3800013,0,0,4,147,2,1,0,0,0,0,0,0,0,0,0,0,0,0,0,3800004,'the quest giver flag back (ScriptedEscortAI.cpp:274)'),
(3800013,0,1,62,3800020,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,3800004,'the escort ends in success'),
(3800013,0,2,34,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'home back at his spawn point before he goes (the core keeps it into the respawn)'),
(3800013,0,3,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'he disappears and comes back at his respawn (ScriptedEscortAI.cpp:275)'),
(3800021,0,0,70,309,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'the starter and his group fail the quest (ScriptedEscortAI.cpp:168-178)'),
(3800021,0,1,4,147,2,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the quest giver flag back (ScriptedEscortAI.cpp:332-349)'),
(3800021,0,2,34,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'home back at his spawn point before he goes (the core keeps it into the respawn)'),
(3800021,0,3,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1000,'he disappears if alive and comes back at his respawn (ScriptedEscortAI.cpp:332-349)');
DELETE FROM `quest_start_scripts` WHERE `id` IN (309);
INSERT INTO `quest_start_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(309,0,0,32,230121,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over when the module holds the name npc_miran: its C++ runs the escort (loch_modan.cpp:115-123)'),
(309,0,1,32,3800004,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over if the escort already runs (the C++ Start is refused while it escorts, ScriptedEscortAI.cpp:476)'),
(309,0,2,32,999,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over while Miran is in combat (the C++ Start is refused then, ScriptedEscortAI.cpp:470)'),
(309,0,3,4,147,2,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'no quest giver flag while he walks (ScriptedEscortAI.cpp:513)'),
(309,0,4,61,3800020,3600,0,0,0,0,0,0,0,0,3800007,3800021,0,0,0,0,0,'the escort: one hour, ends at the last point, fails with him or the player (ScriptedEscortAI.cpp:168-178 and :307-327)'),
(309,0,5,25,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'walks (loch_modan.cpp:120 Start(false))'),
(309,0,6,60,2,0,2500,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'walks the path of his entry from point 1, the first wait 2.5 s (ScriptedEscortAI.cpp:30)');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(230126,1025,2,100,0,0,0),
(230130,1025,1,0,0,0,0);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (1379,1380) AND `ai_name`='';
UPDATE `quest_template` SET `StartScript`=309 WHERE `entry` IN (309) AND `StartScript`=0;
DELETE FROM `conditions` WHERE `condition_entry` IN (3800004,3800005,3800006,3800007);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(3800004,36,3800020,0,0,0,0),
(3800005,36,3800040,0,0,0,0),
(3800006,-1,1000,999,230126,0,0),
(3800007,-2,230130,3800006,0,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (3800030,3800031,3800032,3800033,3800034,3800035);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(3800030,1379,3800004,29,0,100,1,2,18,0,0,3800030,0,0,'Miran - point 19 reached: 510 and the two raiders'),
(3800031,1379,3800004,29,0,100,1,2,22,0,0,3800031,0,0,'Miran - point 23 reached: 498, the group credit, the 30 s wait'),
(3800032,1379,3800004,29,0,100,1,2,23,0,0,3800032,0,0,'Miran - point 24 reached: the end of the path'),
(3800033,1379,3800004,1,0,100,1,1000,1000,1000,1000,3800033,0,0,'Miran - every second out of combat while he escorts: help the player'),
(3800034,1379,0,25,0,100,1,2149,0,0,0,3800034,0,0,'Miran - a raider he summoned died: 511 when none is left'),
(3800035,1380,3800005,6,0,100,0,0,0,0,0,3800035,0,0,'Saean - died while the ambush runs: it is over');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (3800030,3800031,3800032,3800033,3800034,3800035);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(3800030,0,0,0,0,0,0,0,0,0,0,0,510,0,0,0,0,0,0,0,0,'Miran - text 510 (loch_modan.cpp:81)'),
(3800030,0,1,10,2149,180000,0,0,0,0,0,0,0,3800011,8,3,-5691.93017578125,-3745.909912109375,319.15899658203125,2.2100000381469727,0,'Miran summons Dark Iron Raider 1, timed 180 s, it attacks him (loch_modan.cpp:82, :110)'),
(3800030,0,2,10,2149,180000,0,0,0,0,0,0,0,0,8,3,-5706.97998046875,-3745.389892578125,318.7279968261719,1.0399999618530273,0,'Miran summons Dark Iron Raider 2, timed 180 s, it attacks him (loch_modan.cpp:83, :110)'),
(3800031,0,0,0,0,0,0,0,0,0,0,0,498,0,0,0,0,0,0,0,0,'Miran - text 498 (loch_modan.cpp:86)'),
(3800031,0,1,7,309,0,2,0,3800020,0,23,16,0,0,0,0,0,0,0,0,0,'GroupEventHappens for the starter and the group at reward distance of him (loch_modan.cpp:87-88)'),
(3800031,0,2,39,3800012,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'the 30 s wait of point 23, out of combat (ScriptedEscortAI.cpp:248)'),
(3800032,0,0,39,3800013,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'the end of the path (ScriptedEscortAI.cpp:252-283)'),
(3800033,0,0,72,0,0,0,0,3800020,0,23,16,0,0,0,0,0,0,0,0,0,'attacks the player foe within 40 yd (ScriptedEscortAI.cpp:95-134, the player of the escort only)'),
(3800034,0,0,31,2149,60,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over while a living raider is within 60 yd of him (loch_modan.cpp:97-98, the dying one is dead already)'),
(3800034,0,1,0,0,0,0,0,0,0,0,0,511,0,0,0,0,0,0,0,0,'Miran - text 511 (loch_modan.cpp:99)'),
(3800035,0,0,62,3800040,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'the ambush is over, a new one can start (loch_modan.cpp:183-191)');
DELETE FROM `creature_movement_template` WHERE (`entry`=1379 AND `point`=1) OR (`entry`=1379 AND `point`=10) OR (`entry`=1379 AND `point`=11) OR (`entry`=1379 AND `point`=12) OR (`entry`=1379 AND `point`=13) OR (`entry`=1379 AND `point`=14) OR (`entry`=1379 AND `point`=15) OR (`entry`=1379 AND `point`=16) OR (`entry`=1379 AND `point`=17) OR (`entry`=1379 AND `point`=18) OR (`entry`=1379 AND `point`=19) OR (`entry`=1379 AND `point`=2) OR (`entry`=1379 AND `point`=20) OR (`entry`=1379 AND `point`=21) OR (`entry`=1379 AND `point`=22) OR (`entry`=1379 AND `point`=23) OR (`entry`=1379 AND `point`=24) OR (`entry`=1379 AND `point`=3) OR (`entry`=1379 AND `point`=4) OR (`entry`=1379 AND `point`=5) OR (`entry`=1379 AND `point`=6) OR (`entry`=1379 AND `point`=7) OR (`entry`=1379 AND `point`=8) OR (`entry`=1379 AND `point`=9);
INSERT INTO `creature_movement_template` (`entry`,`point`,`position_x`,`position_y`,`position_z`,`orientation`,`waittime`,`wander_distance`,`script_id`,`path_id`) VALUES
(1379,1,-5751.1201171875,-3441.010009765625,301.7430114746094,100,0,0,0,0),
(1379,10,-5677.0498046875,-3594.35009765625,311.5270080566406,100,0,0,0,0),
(1379,11,-5674.39013671875,-3605.18994140625,312.239013671875,100,0,0,0,0),
(1379,12,-5674.4501953125,-3614.389892578125,312.3370056152344,100,0,0,0,0),
(1379,13,-5673.0498046875,-3630.56005859375,311.1050109863281,100,0,0,0,0),
(1379,14,-5680.33984375,-3645.43994140625,315.18499755859375,100,0,0,0,0),
(1379,15,-5684.4599609375,-3650.050048828125,314.68701171875,100,0,0,0,0),
(1379,16,-5693.89990234375,-3674.139892578125,313.0299987792969,100,0,0,0,0),
(1379,17,-5701.43017578125,-3712.5400390625,313.9590148925781,100,0,0,0,0),
(1379,18,-5698.7900390625,-3720.8798828125,316.9429931640625,100,0,0,0,0),
(1379,19,-5699.9501953125,-3733.6298828125,318.59698486328125,100,0,0,0,0),
(1379,2,-5738.580078125,-3485.139892578125,302.4100036621094,100,0,0,0,0),
(1379,20,-5698.60986328125,-3754.739990234375,322.0469970703125,100,0,0,0,0),
(1379,21,-5688.68017578125,-3769,323.9570007324219,100,0,0,0,0),
(1379,22,-5688.14013671875,-3782.64990234375,322.6669921875,100,0,0,0,0),
(1379,23,-5699.22998046875,-3792.64990234375,322.447998046875,100,30000,0,0,0),
(1379,24,-5700.7998046875,-3792.780029296875,322.5880126953125,100,0,0,0,0),
(1379,3,-5721.6201171875,-3507.85009765625,304.010986328125,100,0,0,0,0),
(1379,4,-5710.2099609375,-3527.969970703125,304.7080078125,100,0,0,0,0),
(1379,5,-5706.919921875,-3542.889892578125,304.8710021972656,100,0,0,0,0),
(1379,6,-5701.52978515625,-3551.239990234375,305.9620056152344,100,0,0,0,0),
(1379,7,-5699.52978515625,-3555.68994140625,306.5050048828125,100,0,0,0,0),
(1379,8,-5690.56005859375,-3571.97998046875,309.0350036621094,100,0,0,0,0),
(1379,9,-5678.60986328125,-3587.169921875,310.60699462890625,100,0,0,0,0);
DELETE FROM `generic_scripts` WHERE `id` IN (3800011,3800012,3800013,3800021);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(3800011,0,0,0,0,0,0,0,0,0,0,0,1936,0,0,0,0,0,0,0,0,'Dark Iron Raider - text 1936, the first of the two (loch_modan.cpp:107-108)'),
(3800012,0,0,20,0,0,0,1,0,0,0,16,0,0,0,0,0,0,0,0,3800004,'stands at the point: idle, the path dropped, so no evade walks him on (ScriptedEscortAI.cpp:248)'),
(3800012,0,1,34,1,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,3800004,'home on the spot: a fight here ends with him back at the point (ScriptedEscortAI.cpp:210)'),
(3800012,1,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 1 of 30, counted only while he has no victim (over with the escort)'),
(3800012,2,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 2 of 30, counted only while he has no victim (over with the escort)'),
(3800012,3,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 3 of 30, counted only while he has no victim (over with the escort)'),
(3800012,4,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 4 of 30, counted only while he has no victim (over with the escort)'),
(3800012,5,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 5 of 30, counted only while he has no victim (over with the escort)'),
(3800012,6,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 6 of 30, counted only while he has no victim (over with the escort)'),
(3800012,7,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 7 of 30, counted only while he has no victim (over with the escort)'),
(3800012,8,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 8 of 30, counted only while he has no victim (over with the escort)'),
(3800012,9,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 9 of 30, counted only while he has no victim (over with the escort)'),
(3800012,10,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 10 of 30, counted only while he has no victim (over with the escort)'),
(3800012,11,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 11 of 30, counted only while he has no victim (over with the escort)'),
(3800012,12,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 12 of 30, counted only while he has no victim (over with the escort)'),
(3800012,13,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 13 of 30, counted only while he has no victim (over with the escort)'),
(3800012,14,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 14 of 30, counted only while he has no victim (over with the escort)'),
(3800012,15,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 15 of 30, counted only while he has no victim (over with the escort)'),
(3800012,16,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 16 of 30, counted only while he has no victim (over with the escort)'),
(3800012,17,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 17 of 30, counted only while he has no victim (over with the escort)'),
(3800012,18,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 18 of 30, counted only while he has no victim (over with the escort)'),
(3800012,19,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 19 of 30, counted only while he has no victim (over with the escort)'),
(3800012,20,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 20 of 30, counted only while he has no victim (over with the escort)'),
(3800012,21,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 21 of 30, counted only while he has no victim (over with the escort)'),
(3800012,22,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 22 of 30, counted only while he has no victim (over with the escort)'),
(3800012,23,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 23 of 30, counted only while he has no victim (over with the escort)'),
(3800012,24,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 24 of 30, counted only while he has no victim (over with the escort)'),
(3800012,25,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 25 of 30, counted only while he has no victim (over with the escort)'),
(3800012,26,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 26 of 30, counted only while he has no victim (over with the escort)'),
(3800012,27,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 27 of 30, counted only while he has no victim (over with the escort)'),
(3800012,28,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 28 of 30, counted only while he has no victim (over with the escort)'),
(3800012,29,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 29 of 30, counted only while he has no victim (over with the escort)'),
(3800012,30,0,34,2,0,0,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'home back at his spawn point (the C++ walks by points and never sets one, ScriptedEscortAI.cpp:294)'),
(3800012,30,1,60,2,23,0,0,0,0,0,144,0,0,0,0,0,0,0,0,3800004,'walks on from point 23 to 24 (key 23 = template point 24)'),
(3800013,0,0,4,147,2,1,0,0,0,0,0,0,0,0,0,0,0,0,0,3800004,'the quest giver flag back (ScriptedEscortAI.cpp:274)'),
(3800013,0,1,62,3800020,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,3800004,'the escort ends in success'),
(3800013,0,2,34,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'home back at his spawn point before he goes (the core keeps it into the respawn)'),
(3800013,0,3,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'he disappears and comes back at his respawn (ScriptedEscortAI.cpp:275)'),
(3800021,0,0,70,309,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'the starter and his group fail the quest (ScriptedEscortAI.cpp:168-178)'),
(3800021,0,1,4,147,2,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the quest giver flag back (ScriptedEscortAI.cpp:332-349)'),
(3800021,0,2,34,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'home back at his spawn point before he goes (the core keeps it into the respawn)'),
(3800021,0,3,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1000,'he disappears if alive and comes back at his respawn (ScriptedEscortAI.cpp:332-349)');
DELETE FROM `quest_start_scripts` WHERE `id` IN (309);
INSERT INTO `quest_start_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(309,0,0,32,230121,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over when the module holds the name npc_miran: its C++ runs the escort (loch_modan.cpp:115-123)'),
(309,0,1,32,3800004,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over if the escort already runs (the C++ Start is refused while it escorts, ScriptedEscortAI.cpp:476)'),
(309,0,2,32,999,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over while Miran is in combat (the C++ Start is refused then, ScriptedEscortAI.cpp:470)'),
(309,0,3,4,147,2,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'no quest giver flag while he walks (ScriptedEscortAI.cpp:513)'),
(309,0,4,61,3800020,3600,0,0,0,0,0,0,0,0,3800007,3800021,0,0,0,0,0,'the escort: one hour, ends at the last point, fails with him or the player (ScriptedEscortAI.cpp:168-178 and :307-327)'),
(309,0,5,25,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'walks (loch_modan.cpp:120 Start(false))'),
(309,0,6,60,2,0,2500,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'walks the path of his entry from point 1, the first wait 2.5 s (ScriptedEscortAI.cpp:30)');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(230126,1025,2,100,0,0,0),
(230130,1025,1,0,0,0,0);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (1379,1380) AND `ai_name`='';
UPDATE `quest_template` SET `StartScript`=309 WHERE `entry` IN (309) AND `StartScript`=0;
DELETE FROM `conditions` WHERE `condition_entry` IN (3800004,3800005,3800006,3800007);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(3800004,36,3800020,0,0,0,0),
(3800005,36,3800040,0,0,0,0),
(3800006,-1,1000,999,230126,0,0),
(3800007,-2,230130,3800006,0,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (3800030,3800031,3800032,3800033,3800034,3800035);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(3800030,1379,3800004,29,0,100,1,2,18,0,0,3800030,0,0,'Miran - point 19 reached: 510 and the two raiders'),
(3800031,1379,3800004,29,0,100,1,2,22,0,0,3800031,0,0,'Miran - point 23 reached: 498, the group credit, the 30 s wait'),
(3800032,1379,3800004,29,0,100,1,2,23,0,0,3800032,0,0,'Miran - point 24 reached: the end of the path'),
(3800033,1379,3800004,1,0,100,1,1000,1000,1000,1000,3800033,0,0,'Miran - every second out of combat while he escorts: help the player'),
(3800034,1379,0,25,0,100,1,2149,0,0,0,3800034,0,0,'Miran - a raider he summoned died: 511 when none is left'),
(3800035,1380,3800005,6,0,100,0,0,0,0,0,3800035,0,0,'Saean - died while the ambush runs: it is over');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (3800030,3800031,3800032,3800033,3800034,3800035);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(3800030,0,0,0,0,0,0,0,0,0,0,0,510,0,0,0,0,0,0,0,0,'Miran - text 510 (loch_modan.cpp:81)'),
(3800030,0,1,10,2149,180000,0,0,0,0,0,0,0,3800011,8,3,-5691.93017578125,-3745.909912109375,319.15899658203125,2.2100000381469727,0,'Miran summons Dark Iron Raider 1, timed 180 s, it attacks him (loch_modan.cpp:82, :110)'),
(3800030,0,2,10,2149,180000,0,0,0,0,0,0,0,0,8,3,-5706.97998046875,-3745.389892578125,318.7279968261719,1.0399999618530273,0,'Miran summons Dark Iron Raider 2, timed 180 s, it attacks him (loch_modan.cpp:83, :110)'),
(3800031,0,0,0,0,0,0,0,0,0,0,0,498,0,0,0,0,0,0,0,0,'Miran - text 498 (loch_modan.cpp:86)'),
(3800031,0,1,7,309,0,2,0,3800020,0,23,16,0,0,0,0,0,0,0,0,0,'GroupEventHappens for the starter and the group at reward distance of him (loch_modan.cpp:87-88)'),
(3800031,0,2,39,3800012,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'the 30 s wait of point 23, out of combat (ScriptedEscortAI.cpp:248)'),
(3800032,0,0,39,3800013,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'the end of the path (ScriptedEscortAI.cpp:252-283)'),
(3800033,0,0,72,0,0,0,0,3800020,0,23,16,0,0,0,0,0,0,0,0,0,'attacks the player foe within 40 yd (ScriptedEscortAI.cpp:95-134, the player of the escort only)'),
(3800034,0,0,31,2149,60,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over while a living raider is within 60 yd of him (loch_modan.cpp:97-98, the dying one is dead already)'),
(3800034,0,1,0,0,0,0,0,0,0,0,0,511,0,0,0,0,0,0,0,0,'Miran - text 511 (loch_modan.cpp:99)'),
(3800035,0,0,62,3800040,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'the ambush is over, a new one can start (loch_modan.cpp:183-191)');
DELETE FROM `creature_movement_template` WHERE (`entry`=1379 AND `point`=1) OR (`entry`=1379 AND `point`=10) OR (`entry`=1379 AND `point`=11) OR (`entry`=1379 AND `point`=12) OR (`entry`=1379 AND `point`=13) OR (`entry`=1379 AND `point`=14) OR (`entry`=1379 AND `point`=15) OR (`entry`=1379 AND `point`=16) OR (`entry`=1379 AND `point`=17) OR (`entry`=1379 AND `point`=18) OR (`entry`=1379 AND `point`=19) OR (`entry`=1379 AND `point`=2) OR (`entry`=1379 AND `point`=20) OR (`entry`=1379 AND `point`=21) OR (`entry`=1379 AND `point`=22) OR (`entry`=1379 AND `point`=23) OR (`entry`=1379 AND `point`=24) OR (`entry`=1379 AND `point`=3) OR (`entry`=1379 AND `point`=4) OR (`entry`=1379 AND `point`=5) OR (`entry`=1379 AND `point`=6) OR (`entry`=1379 AND `point`=7) OR (`entry`=1379 AND `point`=8) OR (`entry`=1379 AND `point`=9);
INSERT INTO `creature_movement_template` (`entry`,`point`,`position_x`,`position_y`,`position_z`,`orientation`,`waittime`,`wander_distance`,`script_id`,`path_id`) VALUES
(1379,1,-5751.1201171875,-3441.010009765625,301.7430114746094,100,0,0,0,0),
(1379,10,-5677.0498046875,-3594.35009765625,311.5270080566406,100,0,0,0,0),
(1379,11,-5674.39013671875,-3605.18994140625,312.239013671875,100,0,0,0,0),
(1379,12,-5674.4501953125,-3614.389892578125,312.3370056152344,100,0,0,0,0),
(1379,13,-5673.0498046875,-3630.56005859375,311.1050109863281,100,0,0,0,0),
(1379,14,-5680.33984375,-3645.43994140625,315.18499755859375,100,0,0,0,0),
(1379,15,-5684.4599609375,-3650.050048828125,314.68701171875,100,0,0,0,0),
(1379,16,-5693.89990234375,-3674.139892578125,313.0299987792969,100,0,0,0,0),
(1379,17,-5701.43017578125,-3712.5400390625,313.9590148925781,100,0,0,0,0),
(1379,18,-5698.7900390625,-3720.8798828125,316.9429931640625,100,0,0,0,0),
(1379,19,-5699.9501953125,-3733.6298828125,318.59698486328125,100,0,0,0,0),
(1379,2,-5738.580078125,-3485.139892578125,302.4100036621094,100,0,0,0,0),
(1379,20,-5698.60986328125,-3754.739990234375,322.0469970703125,100,0,0,0,0),
(1379,21,-5688.68017578125,-3769,323.9570007324219,100,0,0,0,0),
(1379,22,-5688.14013671875,-3782.64990234375,322.6669921875,100,0,0,0,0),
(1379,23,-5699.22998046875,-3792.64990234375,322.447998046875,100,30000,0,0,0),
(1379,24,-5700.7998046875,-3792.780029296875,322.5880126953125,100,0,0,0,0),
(1379,3,-5721.6201171875,-3507.85009765625,304.010986328125,100,0,0,0,0),
(1379,4,-5710.2099609375,-3527.969970703125,304.7080078125,100,0,0,0,0),
(1379,5,-5706.919921875,-3542.889892578125,304.8710021972656,100,0,0,0,0),
(1379,6,-5701.52978515625,-3551.239990234375,305.9620056152344,100,0,0,0,0),
(1379,7,-5699.52978515625,-3555.68994140625,306.5050048828125,100,0,0,0,0),
(1379,8,-5690.56005859375,-3571.97998046875,309.0350036621094,100,0,0,0,0),
(1379,9,-5678.60986328125,-3587.169921875,310.60699462890625,100,0,0,0,0);
DELETE FROM `generic_scripts` WHERE `id` IN (3800011,3800012,3800013,3800021);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(3800011,0,0,0,0,0,0,0,0,0,0,0,1936,0,0,0,0,0,0,0,0,'Dark Iron Raider - text 1936, the first of the two (loch_modan.cpp:107-108)'),
(3800012,0,0,20,0,0,0,1,0,0,0,16,0,0,0,0,0,0,0,0,3800004,'stands at the point: idle, the path dropped, so no evade walks him on (ScriptedEscortAI.cpp:248)'),
(3800012,0,1,34,1,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,3800004,'home on the spot: a fight here ends with him back at the point (ScriptedEscortAI.cpp:210)'),
(3800012,1,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 1 of 30, counted only while he has no victim (over with the escort)'),
(3800012,2,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 2 of 30, counted only while he has no victim (over with the escort)'),
(3800012,3,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 3 of 30, counted only while he has no victim (over with the escort)'),
(3800012,4,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 4 of 30, counted only while he has no victim (over with the escort)'),
(3800012,5,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 5 of 30, counted only while he has no victim (over with the escort)'),
(3800012,6,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 6 of 30, counted only while he has no victim (over with the escort)'),
(3800012,7,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 7 of 30, counted only while he has no victim (over with the escort)'),
(3800012,8,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 8 of 30, counted only while he has no victim (over with the escort)'),
(3800012,9,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 9 of 30, counted only while he has no victim (over with the escort)'),
(3800012,10,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 10 of 30, counted only while he has no victim (over with the escort)'),
(3800012,11,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 11 of 30, counted only while he has no victim (over with the escort)'),
(3800012,12,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 12 of 30, counted only while he has no victim (over with the escort)'),
(3800012,13,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 13 of 30, counted only while he has no victim (over with the escort)'),
(3800012,14,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 14 of 30, counted only while he has no victim (over with the escort)'),
(3800012,15,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 15 of 30, counted only while he has no victim (over with the escort)'),
(3800012,16,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 16 of 30, counted only while he has no victim (over with the escort)'),
(3800012,17,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 17 of 30, counted only while he has no victim (over with the escort)'),
(3800012,18,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 18 of 30, counted only while he has no victim (over with the escort)'),
(3800012,19,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 19 of 30, counted only while he has no victim (over with the escort)'),
(3800012,20,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 20 of 30, counted only while he has no victim (over with the escort)'),
(3800012,21,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 21 of 30, counted only while he has no victim (over with the escort)'),
(3800012,22,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 22 of 30, counted only while he has no victim (over with the escort)'),
(3800012,23,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 23 of 30, counted only while he has no victim (over with the escort)'),
(3800012,24,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 24 of 30, counted only while he has no victim (over with the escort)'),
(3800012,25,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 25 of 30, counted only while he has no victim (over with the escort)'),
(3800012,26,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 26 of 30, counted only while he has no victim (over with the escort)'),
(3800012,27,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 27 of 30, counted only while he has no victim (over with the escort)'),
(3800012,28,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 28 of 30, counted only while he has no victim (over with the escort)'),
(3800012,29,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 29 of 30, counted only while he has no victim (over with the escort)'),
(3800012,30,0,34,2,0,0,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'home back at his spawn point (the C++ walks by points and never sets one, ScriptedEscortAI.cpp:294)'),
(3800012,30,1,60,2,23,0,0,0,0,0,144,0,0,0,0,0,0,0,0,3800004,'walks on from point 23 to 24 (key 23 = template point 24)'),
(3800013,0,0,4,147,2,1,0,0,0,0,0,0,0,0,0,0,0,0,0,3800004,'the quest giver flag back (ScriptedEscortAI.cpp:274)'),
(3800013,0,1,62,3800020,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,3800004,'the escort ends in success'),
(3800013,0,2,34,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'home back at his spawn point before he goes (the core keeps it into the respawn)'),
(3800013,0,3,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'he disappears and comes back at his respawn (ScriptedEscortAI.cpp:275)'),
(3800021,0,0,70,309,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'the starter and his group fail the quest (ScriptedEscortAI.cpp:168-178)'),
(3800021,0,1,4,147,2,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the quest giver flag back (ScriptedEscortAI.cpp:332-349)'),
(3800021,0,2,34,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'home back at his spawn point before he goes (the core keeps it into the respawn)'),
(3800021,0,3,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1000,'he disappears if alive and comes back at his respawn (ScriptedEscortAI.cpp:332-349)');
DELETE FROM `quest_start_scripts` WHERE `id` IN (309);
INSERT INTO `quest_start_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(309,0,0,32,230121,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over when the module holds the name npc_miran: its C++ runs the escort (loch_modan.cpp:115-123)'),
(309,0,1,32,3800004,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over if the escort already runs (the C++ Start is refused while it escorts, ScriptedEscortAI.cpp:476)'),
(309,0,2,32,999,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over while Miran is in combat (the C++ Start is refused then, ScriptedEscortAI.cpp:470)'),
(309,0,3,4,147,2,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'no quest giver flag while he walks (ScriptedEscortAI.cpp:513)'),
(309,0,4,61,3800020,3600,0,0,0,0,0,0,0,0,3800007,3800021,0,0,0,0,0,'the escort: one hour, ends at the last point, fails with him or the player (ScriptedEscortAI.cpp:168-178 and :307-327)'),
(309,0,5,25,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'walks (loch_modan.cpp:120 Start(false))'),
(309,0,6,60,2,0,2500,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'walks the path of his entry from point 1, the first wait 2.5 s (ScriptedEscortAI.cpp:30)');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(230126,1025,2,100,0,0,0),
(230130,1025,1,0,0,0,0);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (1379,1380) AND `ai_name`='';
UPDATE `quest_template` SET `StartScript`=309 WHERE `entry` IN (309) AND `StartScript`=0;
DELETE FROM `conditions` WHERE `condition_entry` IN (3800004,3800005,3800006,3800007);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(3800004,36,3800020,0,0,0,0),
(3800005,36,3800040,0,0,0,0),
(3800006,-1,1000,999,230126,0,0),
(3800007,-2,230130,3800006,0,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (3800030,3800031,3800032,3800033,3800034,3800035);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(3800030,1379,3800004,29,0,100,1,2,18,0,0,3800030,0,0,'Miran - point 19 reached: 510 and the two raiders'),
(3800031,1379,3800004,29,0,100,1,2,22,0,0,3800031,0,0,'Miran - point 23 reached: 498, the group credit, the 30 s wait'),
(3800032,1379,3800004,29,0,100,1,2,23,0,0,3800032,0,0,'Miran - point 24 reached: the end of the path'),
(3800033,1379,3800004,1,0,100,1,1000,1000,1000,1000,3800033,0,0,'Miran - every second out of combat while he escorts: help the player'),
(3800034,1379,0,25,0,100,1,2149,0,0,0,3800034,0,0,'Miran - a raider he summoned died: 511 when none is left'),
(3800035,1380,3800005,6,0,100,0,0,0,0,0,3800035,0,0,'Saean - died while the ambush runs: it is over');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (3800030,3800031,3800032,3800033,3800034,3800035);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(3800030,0,0,0,0,0,0,0,0,0,0,0,510,0,0,0,0,0,0,0,0,'Miran - text 510 (loch_modan.cpp:81)'),
(3800030,0,1,10,2149,180000,0,0,0,0,0,0,0,3800011,8,3,-5691.93017578125,-3745.909912109375,319.15899658203125,2.2100000381469727,0,'Miran summons Dark Iron Raider 1, timed 180 s, it attacks him (loch_modan.cpp:82, :110)'),
(3800030,0,2,10,2149,180000,0,0,0,0,0,0,0,0,8,3,-5706.97998046875,-3745.389892578125,318.7279968261719,1.0399999618530273,0,'Miran summons Dark Iron Raider 2, timed 180 s, it attacks him (loch_modan.cpp:83, :110)'),
(3800031,0,0,0,0,0,0,0,0,0,0,0,498,0,0,0,0,0,0,0,0,'Miran - text 498 (loch_modan.cpp:86)'),
(3800031,0,1,7,309,0,2,0,3800020,0,23,16,0,0,0,0,0,0,0,0,0,'GroupEventHappens for the starter and the group at reward distance of him (loch_modan.cpp:87-88)'),
(3800031,0,2,39,3800012,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'the 30 s wait of point 23, out of combat (ScriptedEscortAI.cpp:248)'),
(3800032,0,0,39,3800013,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'the end of the path (ScriptedEscortAI.cpp:252-283)'),
(3800033,0,0,72,0,0,0,0,3800020,0,23,16,0,0,0,0,0,0,0,0,0,'attacks the player foe within 40 yd (ScriptedEscortAI.cpp:95-134, the player of the escort only)'),
(3800034,0,0,31,2149,60,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over while a living raider is within 60 yd of him (loch_modan.cpp:97-98, the dying one is dead already)'),
(3800034,0,1,0,0,0,0,0,0,0,0,0,511,0,0,0,0,0,0,0,0,'Miran - text 511 (loch_modan.cpp:99)'),
(3800035,0,0,62,3800040,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'the ambush is over, a new one can start (loch_modan.cpp:183-191)');
DELETE FROM `creature_movement_template` WHERE (`entry`=1379 AND `point`=1) OR (`entry`=1379 AND `point`=10) OR (`entry`=1379 AND `point`=11) OR (`entry`=1379 AND `point`=12) OR (`entry`=1379 AND `point`=13) OR (`entry`=1379 AND `point`=14) OR (`entry`=1379 AND `point`=15) OR (`entry`=1379 AND `point`=16) OR (`entry`=1379 AND `point`=17) OR (`entry`=1379 AND `point`=18) OR (`entry`=1379 AND `point`=19) OR (`entry`=1379 AND `point`=2) OR (`entry`=1379 AND `point`=20) OR (`entry`=1379 AND `point`=21) OR (`entry`=1379 AND `point`=22) OR (`entry`=1379 AND `point`=23) OR (`entry`=1379 AND `point`=24) OR (`entry`=1379 AND `point`=3) OR (`entry`=1379 AND `point`=4) OR (`entry`=1379 AND `point`=5) OR (`entry`=1379 AND `point`=6) OR (`entry`=1379 AND `point`=7) OR (`entry`=1379 AND `point`=8) OR (`entry`=1379 AND `point`=9);
INSERT INTO `creature_movement_template` (`entry`,`point`,`position_x`,`position_y`,`position_z`,`orientation`,`waittime`,`wander_distance`,`script_id`,`path_id`) VALUES
(1379,1,-5751.1201171875,-3441.010009765625,301.7430114746094,100,0,0,0,0),
(1379,10,-5677.0498046875,-3594.35009765625,311.5270080566406,100,0,0,0,0),
(1379,11,-5674.39013671875,-3605.18994140625,312.239013671875,100,0,0,0,0),
(1379,12,-5674.4501953125,-3614.389892578125,312.3370056152344,100,0,0,0,0),
(1379,13,-5673.0498046875,-3630.56005859375,311.1050109863281,100,0,0,0,0),
(1379,14,-5680.33984375,-3645.43994140625,315.18499755859375,100,0,0,0,0),
(1379,15,-5684.4599609375,-3650.050048828125,314.68701171875,100,0,0,0,0),
(1379,16,-5693.89990234375,-3674.139892578125,313.0299987792969,100,0,0,0,0),
(1379,17,-5701.43017578125,-3712.5400390625,313.9590148925781,100,0,0,0,0),
(1379,18,-5698.7900390625,-3720.8798828125,316.9429931640625,100,0,0,0,0),
(1379,19,-5699.9501953125,-3733.6298828125,318.59698486328125,100,0,0,0,0),
(1379,2,-5738.580078125,-3485.139892578125,302.4100036621094,100,0,0,0,0),
(1379,20,-5698.60986328125,-3754.739990234375,322.0469970703125,100,0,0,0,0),
(1379,21,-5688.68017578125,-3769,323.9570007324219,100,0,0,0,0),
(1379,22,-5688.14013671875,-3782.64990234375,322.6669921875,100,0,0,0,0),
(1379,23,-5699.22998046875,-3792.64990234375,322.447998046875,100,30000,0,0,0),
(1379,24,-5700.7998046875,-3792.780029296875,322.5880126953125,100,0,0,0,0),
(1379,3,-5721.6201171875,-3507.85009765625,304.010986328125,100,0,0,0,0),
(1379,4,-5710.2099609375,-3527.969970703125,304.7080078125,100,0,0,0,0),
(1379,5,-5706.919921875,-3542.889892578125,304.8710021972656,100,0,0,0,0),
(1379,6,-5701.52978515625,-3551.239990234375,305.9620056152344,100,0,0,0,0),
(1379,7,-5699.52978515625,-3555.68994140625,306.5050048828125,100,0,0,0,0),
(1379,8,-5690.56005859375,-3571.97998046875,309.0350036621094,100,0,0,0,0),
(1379,9,-5678.60986328125,-3587.169921875,310.60699462890625,100,0,0,0,0);
DELETE FROM `generic_scripts` WHERE `id` IN (3800011,3800012,3800013,3800021);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(3800011,0,0,0,0,0,0,0,0,0,0,0,1936,0,0,0,0,0,0,0,0,'Dark Iron Raider - text 1936, the first of the two (loch_modan.cpp:107-108)'),
(3800012,0,0,20,0,0,0,1,0,0,0,16,0,0,0,0,0,0,0,0,3800004,'stands at the point: idle, the path dropped, so no evade walks him on (ScriptedEscortAI.cpp:248)'),
(3800012,0,1,34,1,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,3800004,'home on the spot: a fight here ends with him back at the point (ScriptedEscortAI.cpp:210)'),
(3800012,1,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 1 of 30, counted only while he has no victim (over with the escort)'),
(3800012,2,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 2 of 30, counted only while he has no victim (over with the escort)'),
(3800012,3,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 3 of 30, counted only while he has no victim (over with the escort)'),
(3800012,4,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 4 of 30, counted only while he has no victim (over with the escort)'),
(3800012,5,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 5 of 30, counted only while he has no victim (over with the escort)'),
(3800012,6,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 6 of 30, counted only while he has no victim (over with the escort)'),
(3800012,7,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 7 of 30, counted only while he has no victim (over with the escort)'),
(3800012,8,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 8 of 30, counted only while he has no victim (over with the escort)'),
(3800012,9,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 9 of 30, counted only while he has no victim (over with the escort)'),
(3800012,10,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 10 of 30, counted only while he has no victim (over with the escort)'),
(3800012,11,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 11 of 30, counted only while he has no victim (over with the escort)'),
(3800012,12,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 12 of 30, counted only while he has no victim (over with the escort)'),
(3800012,13,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 13 of 30, counted only while he has no victim (over with the escort)'),
(3800012,14,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 14 of 30, counted only while he has no victim (over with the escort)'),
(3800012,15,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 15 of 30, counted only while he has no victim (over with the escort)'),
(3800012,16,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 16 of 30, counted only while he has no victim (over with the escort)'),
(3800012,17,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 17 of 30, counted only while he has no victim (over with the escort)'),
(3800012,18,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 18 of 30, counted only while he has no victim (over with the escort)'),
(3800012,19,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 19 of 30, counted only while he has no victim (over with the escort)'),
(3800012,20,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 20 of 30, counted only while he has no victim (over with the escort)'),
(3800012,21,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 21 of 30, counted only while he has no victim (over with the escort)'),
(3800012,22,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 22 of 30, counted only while he has no victim (over with the escort)'),
(3800012,23,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 23 of 30, counted only while he has no victim (over with the escort)'),
(3800012,24,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 24 of 30, counted only while he has no victim (over with the escort)'),
(3800012,25,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 25 of 30, counted only while he has no victim (over with the escort)'),
(3800012,26,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 26 of 30, counted only while he has no victim (over with the escort)'),
(3800012,27,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 27 of 30, counted only while he has no victim (over with the escort)'),
(3800012,28,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 28 of 30, counted only while he has no victim (over with the escort)'),
(3800012,29,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 29 of 30, counted only while he has no victim (over with the escort)'),
(3800012,30,0,34,2,0,0,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'home back at his spawn point (the C++ walks by points and never sets one, ScriptedEscortAI.cpp:294)'),
(3800012,30,1,60,2,23,0,0,0,0,0,144,0,0,0,0,0,0,0,0,3800004,'walks on from point 23 to 24 (key 23 = template point 24)'),
(3800013,0,0,4,147,2,1,0,0,0,0,0,0,0,0,0,0,0,0,0,3800004,'the quest giver flag back (ScriptedEscortAI.cpp:274)'),
(3800013,0,1,62,3800020,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,3800004,'the escort ends in success'),
(3800013,0,2,34,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'home back at his spawn point before he goes (the core keeps it into the respawn)'),
(3800013,0,3,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'he disappears and comes back at his respawn (ScriptedEscortAI.cpp:275)'),
(3800021,0,0,70,309,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'the starter and his group fail the quest (ScriptedEscortAI.cpp:168-178)'),
(3800021,0,1,4,147,2,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the quest giver flag back (ScriptedEscortAI.cpp:332-349)'),
(3800021,0,2,34,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'home back at his spawn point before he goes (the core keeps it into the respawn)'),
(3800021,0,3,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1000,'he disappears if alive and comes back at his respawn (ScriptedEscortAI.cpp:332-349)');
DELETE FROM `quest_start_scripts` WHERE `id` IN (309);
INSERT INTO `quest_start_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(309,0,0,32,230121,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over when the module holds the name npc_miran: its C++ runs the escort (loch_modan.cpp:115-123)'),
(309,0,1,32,3800004,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over if the escort already runs (the C++ Start is refused while it escorts, ScriptedEscortAI.cpp:476)'),
(309,0,2,32,999,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over while Miran is in combat (the C++ Start is refused then, ScriptedEscortAI.cpp:470)'),
(309,0,3,4,147,2,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'no quest giver flag while he walks (ScriptedEscortAI.cpp:513)'),
(309,0,4,61,3800020,3600,0,0,0,0,0,0,0,0,3800007,3800021,0,0,0,0,0,'the escort: one hour, ends at the last point, fails with him or the player (ScriptedEscortAI.cpp:168-178 and :307-327)'),
(309,0,5,25,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'walks (loch_modan.cpp:120 Start(false))'),
(309,0,6,60,2,0,2500,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'walks the path of his entry from point 1, the first wait 2.5 s (ScriptedEscortAI.cpp:30)');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(230126,1025,2,100,0,0,0),
(230130,1025,1,0,0,0,0);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (1379,1380) AND `ai_name`='';
UPDATE `quest_template` SET `StartScript`=309 WHERE `entry` IN (309) AND `StartScript`=0;
DELETE FROM `conditions` WHERE `condition_entry` IN (3800004,3800005,3800006,3800007);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(3800004,36,3800020,0,0,0,0),
(3800005,36,3800040,0,0,0,0),
(3800006,-1,1000,999,230126,0,0),
(3800007,-2,230130,3800006,0,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (3800030,3800031,3800032,3800033,3800034,3800035);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(3800030,1379,3800004,29,0,100,1,2,18,0,0,3800030,0,0,'Miran - point 19 reached: 510 and the two raiders'),
(3800031,1379,3800004,29,0,100,1,2,22,0,0,3800031,0,0,'Miran - point 23 reached: 498, the group credit, the 30 s wait'),
(3800032,1379,3800004,29,0,100,1,2,23,0,0,3800032,0,0,'Miran - point 24 reached: the end of the path'),
(3800033,1379,3800004,1,0,100,1,1000,1000,1000,1000,3800033,0,0,'Miran - every second out of combat while he escorts: help the player'),
(3800034,1379,0,25,0,100,1,2149,0,0,0,3800034,0,0,'Miran - a raider he summoned died: 511 when none is left'),
(3800035,1380,3800005,6,0,100,0,0,0,0,0,3800035,0,0,'Saean - died while the ambush runs: it is over');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (3800030,3800031,3800032,3800033,3800034,3800035);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(3800030,0,0,0,0,0,0,0,0,0,0,0,510,0,0,0,0,0,0,0,0,'Miran - text 510 (loch_modan.cpp:81)'),
(3800030,0,1,10,2149,180000,0,0,0,0,0,0,0,3800011,8,3,-5691.93017578125,-3745.909912109375,319.15899658203125,2.2100000381469727,0,'Miran summons Dark Iron Raider 1, timed 180 s, it attacks him (loch_modan.cpp:82, :110)'),
(3800030,0,2,10,2149,180000,0,0,0,0,0,0,0,0,8,3,-5706.97998046875,-3745.389892578125,318.7279968261719,1.0399999618530273,0,'Miran summons Dark Iron Raider 2, timed 180 s, it attacks him (loch_modan.cpp:83, :110)'),
(3800031,0,0,0,0,0,0,0,0,0,0,0,498,0,0,0,0,0,0,0,0,'Miran - text 498 (loch_modan.cpp:86)'),
(3800031,0,1,7,309,0,2,0,3800020,0,23,16,0,0,0,0,0,0,0,0,0,'GroupEventHappens for the starter and the group at reward distance of him (loch_modan.cpp:87-88)'),
(3800031,0,2,39,3800012,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'the 30 s wait of point 23, out of combat (ScriptedEscortAI.cpp:248)'),
(3800032,0,0,39,3800013,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'the end of the path (ScriptedEscortAI.cpp:252-283)'),
(3800033,0,0,72,0,0,0,0,3800020,0,23,16,0,0,0,0,0,0,0,0,0,'attacks the player foe within 40 yd (ScriptedEscortAI.cpp:95-134, the player of the escort only)'),
(3800034,0,0,31,2149,60,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over while a living raider is within 60 yd of him (loch_modan.cpp:97-98, the dying one is dead already)'),
(3800034,0,1,0,0,0,0,0,0,0,0,0,511,0,0,0,0,0,0,0,0,'Miran - text 511 (loch_modan.cpp:99)'),
(3800035,0,0,62,3800040,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'the ambush is over, a new one can start (loch_modan.cpp:183-191)');
DELETE FROM `creature_movement_template` WHERE (`entry`=1379 AND `point`=1) OR (`entry`=1379 AND `point`=10) OR (`entry`=1379 AND `point`=11) OR (`entry`=1379 AND `point`=12) OR (`entry`=1379 AND `point`=13) OR (`entry`=1379 AND `point`=14) OR (`entry`=1379 AND `point`=15) OR (`entry`=1379 AND `point`=16) OR (`entry`=1379 AND `point`=17) OR (`entry`=1379 AND `point`=18) OR (`entry`=1379 AND `point`=19) OR (`entry`=1379 AND `point`=2) OR (`entry`=1379 AND `point`=20) OR (`entry`=1379 AND `point`=21) OR (`entry`=1379 AND `point`=22) OR (`entry`=1379 AND `point`=23) OR (`entry`=1379 AND `point`=24) OR (`entry`=1379 AND `point`=3) OR (`entry`=1379 AND `point`=4) OR (`entry`=1379 AND `point`=5) OR (`entry`=1379 AND `point`=6) OR (`entry`=1379 AND `point`=7) OR (`entry`=1379 AND `point`=8) OR (`entry`=1379 AND `point`=9);
INSERT INTO `creature_movement_template` (`entry`,`point`,`position_x`,`position_y`,`position_z`,`orientation`,`waittime`,`wander_distance`,`script_id`,`path_id`) VALUES
(1379,1,-5751.1201171875,-3441.010009765625,301.7430114746094,100,0,0,0,0),
(1379,10,-5677.0498046875,-3594.35009765625,311.5270080566406,100,0,0,0,0),
(1379,11,-5674.39013671875,-3605.18994140625,312.239013671875,100,0,0,0,0),
(1379,12,-5674.4501953125,-3614.389892578125,312.3370056152344,100,0,0,0,0),
(1379,13,-5673.0498046875,-3630.56005859375,311.1050109863281,100,0,0,0,0),
(1379,14,-5680.33984375,-3645.43994140625,315.18499755859375,100,0,0,0,0),
(1379,15,-5684.4599609375,-3650.050048828125,314.68701171875,100,0,0,0,0),
(1379,16,-5693.89990234375,-3674.139892578125,313.0299987792969,100,0,0,0,0),
(1379,17,-5701.43017578125,-3712.5400390625,313.9590148925781,100,0,0,0,0),
(1379,18,-5698.7900390625,-3720.8798828125,316.9429931640625,100,0,0,0,0),
(1379,19,-5699.9501953125,-3733.6298828125,318.59698486328125,100,0,0,0,0),
(1379,2,-5738.580078125,-3485.139892578125,302.4100036621094,100,0,0,0,0),
(1379,20,-5698.60986328125,-3754.739990234375,322.0469970703125,100,0,0,0,0),
(1379,21,-5688.68017578125,-3769,323.9570007324219,100,0,0,0,0),
(1379,22,-5688.14013671875,-3782.64990234375,322.6669921875,100,0,0,0,0),
(1379,23,-5699.22998046875,-3792.64990234375,322.447998046875,100,30000,0,0,0),
(1379,24,-5700.7998046875,-3792.780029296875,322.5880126953125,100,0,0,0,0),
(1379,3,-5721.6201171875,-3507.85009765625,304.010986328125,100,0,0,0,0),
(1379,4,-5710.2099609375,-3527.969970703125,304.7080078125,100,0,0,0,0),
(1379,5,-5706.919921875,-3542.889892578125,304.8710021972656,100,0,0,0,0),
(1379,6,-5701.52978515625,-3551.239990234375,305.9620056152344,100,0,0,0,0),
(1379,7,-5699.52978515625,-3555.68994140625,306.5050048828125,100,0,0,0,0),
(1379,8,-5690.56005859375,-3571.97998046875,309.0350036621094,100,0,0,0,0),
(1379,9,-5678.60986328125,-3587.169921875,310.60699462890625,100,0,0,0,0);
DELETE FROM `generic_scripts` WHERE `id` IN (3800011,3800012,3800013,3800021);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(3800011,0,0,0,0,0,0,0,0,0,0,0,1936,0,0,0,0,0,0,0,0,'Dark Iron Raider - text 1936, the first of the two (loch_modan.cpp:107-108)'),
(3800012,0,0,20,0,0,0,1,0,0,0,16,0,0,0,0,0,0,0,0,3800004,'stands at the point: idle, the path dropped, so no evade walks him on (ScriptedEscortAI.cpp:248)'),
(3800012,0,1,34,1,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,3800004,'home on the spot: a fight here ends with him back at the point (ScriptedEscortAI.cpp:210)'),
(3800012,1,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 1 of 30, counted only while he has no victim (over with the escort)'),
(3800012,2,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 2 of 30, counted only while he has no victim (over with the escort)'),
(3800012,3,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 3 of 30, counted only while he has no victim (over with the escort)'),
(3800012,4,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 4 of 30, counted only while he has no victim (over with the escort)'),
(3800012,5,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 5 of 30, counted only while he has no victim (over with the escort)'),
(3800012,6,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 6 of 30, counted only while he has no victim (over with the escort)'),
(3800012,7,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 7 of 30, counted only while he has no victim (over with the escort)'),
(3800012,8,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 8 of 30, counted only while he has no victim (over with the escort)'),
(3800012,9,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 9 of 30, counted only while he has no victim (over with the escort)'),
(3800012,10,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 10 of 30, counted only while he has no victim (over with the escort)'),
(3800012,11,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 11 of 30, counted only while he has no victim (over with the escort)'),
(3800012,12,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 12 of 30, counted only while he has no victim (over with the escort)'),
(3800012,13,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 13 of 30, counted only while he has no victim (over with the escort)'),
(3800012,14,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 14 of 30, counted only while he has no victim (over with the escort)'),
(3800012,15,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 15 of 30, counted only while he has no victim (over with the escort)'),
(3800012,16,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 16 of 30, counted only while he has no victim (over with the escort)'),
(3800012,17,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 17 of 30, counted only while he has no victim (over with the escort)'),
(3800012,18,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 18 of 30, counted only while he has no victim (over with the escort)'),
(3800012,19,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 19 of 30, counted only while he has no victim (over with the escort)'),
(3800012,20,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 20 of 30, counted only while he has no victim (over with the escort)'),
(3800012,21,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 21 of 30, counted only while he has no victim (over with the escort)'),
(3800012,22,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 22 of 30, counted only while he has no victim (over with the escort)'),
(3800012,23,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 23 of 30, counted only while he has no victim (over with the escort)'),
(3800012,24,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 24 of 30, counted only while he has no victim (over with the escort)'),
(3800012,25,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 25 of 30, counted only while he has no victim (over with the escort)'),
(3800012,26,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 26 of 30, counted only while he has no victim (over with the escort)'),
(3800012,27,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 27 of 30, counted only while he has no victim (over with the escort)'),
(3800012,28,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 28 of 30, counted only while he has no victim (over with the escort)'),
(3800012,29,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 29 of 30, counted only while he has no victim (over with the escort)'),
(3800012,30,0,34,2,0,0,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'home back at his spawn point (the C++ walks by points and never sets one, ScriptedEscortAI.cpp:294)'),
(3800012,30,1,60,2,23,0,0,0,0,0,144,0,0,0,0,0,0,0,0,3800004,'walks on from point 23 to 24 (key 23 = template point 24)'),
(3800013,0,0,4,147,2,1,0,0,0,0,0,0,0,0,0,0,0,0,0,3800004,'the quest giver flag back (ScriptedEscortAI.cpp:274)'),
(3800013,0,1,62,3800020,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,3800004,'the escort ends in success'),
(3800013,0,2,34,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'home back at his spawn point before he goes (the core keeps it into the respawn)'),
(3800013,0,3,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'he disappears and comes back at his respawn (ScriptedEscortAI.cpp:275)'),
(3800021,0,0,70,309,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'the starter and his group fail the quest (ScriptedEscortAI.cpp:168-178)'),
(3800021,0,1,4,147,2,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the quest giver flag back (ScriptedEscortAI.cpp:332-349)'),
(3800021,0,2,34,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'home back at his spawn point before he goes (the core keeps it into the respawn)'),
(3800021,0,3,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1000,'he disappears if alive and comes back at his respawn (ScriptedEscortAI.cpp:332-349)');
DELETE FROM `quest_start_scripts` WHERE `id` IN (309);
INSERT INTO `quest_start_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(309,0,0,32,230121,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over when the module holds the name npc_miran: its C++ runs the escort (loch_modan.cpp:115-123)'),
(309,0,1,32,3800004,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over if the escort already runs (the C++ Start is refused while it escorts, ScriptedEscortAI.cpp:476)'),
(309,0,2,32,999,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over while Miran is in combat (the C++ Start is refused then, ScriptedEscortAI.cpp:470)'),
(309,0,3,4,147,2,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'no quest giver flag while he walks (ScriptedEscortAI.cpp:513)'),
(309,0,4,61,3800020,3600,0,0,0,0,0,0,0,0,3800007,3800021,0,0,0,0,0,'the escort: one hour, ends at the last point, fails with him or the player (ScriptedEscortAI.cpp:168-178 and :307-327)'),
(309,0,5,25,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'walks (loch_modan.cpp:120 Start(false))'),
(309,0,6,60,2,0,2500,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'walks the path of his entry from point 1, the first wait 2.5 s (ScriptedEscortAI.cpp:30)');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(230126,1025,2,100,0,0,0),
(230130,1025,1,0,0,0,0);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (1379,1380) AND `ai_name`='';
UPDATE `quest_template` SET `StartScript`=309 WHERE `entry` IN (309) AND `StartScript`=0;
DELETE FROM `conditions` WHERE `condition_entry` IN (3800004,3800005,3800006,3800007);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(3800004,36,3800020,0,0,0,0),
(3800005,36,3800040,0,0,0,0),
(3800006,-1,1000,999,230126,0,0),
(3800007,-2,230130,3800006,0,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (3800030,3800031,3800032,3800033,3800034,3800035);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(3800030,1379,3800004,29,0,100,1,2,18,0,0,3800030,0,0,'Miran - point 19 reached: 510 and the two raiders'),
(3800031,1379,3800004,29,0,100,1,2,22,0,0,3800031,0,0,'Miran - point 23 reached: 498, the group credit, the 30 s wait'),
(3800032,1379,3800004,29,0,100,1,2,23,0,0,3800032,0,0,'Miran - point 24 reached: the end of the path'),
(3800033,1379,3800004,1,0,100,1,1000,1000,1000,1000,3800033,0,0,'Miran - every second out of combat while he escorts: help the player'),
(3800034,1379,0,25,0,100,1,2149,0,0,0,3800034,0,0,'Miran - a raider he summoned died: 511 when none is left'),
(3800035,1380,3800005,6,0,100,0,0,0,0,0,3800035,0,0,'Saean - died while the ambush runs: it is over');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (3800030,3800031,3800032,3800033,3800034,3800035);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(3800030,0,0,0,0,0,0,0,0,0,0,0,510,0,0,0,0,0,0,0,0,'Miran - text 510 (loch_modan.cpp:81)'),
(3800030,0,1,10,2149,180000,0,0,0,0,0,0,0,3800011,8,3,-5691.93017578125,-3745.909912109375,319.15899658203125,2.2100000381469727,0,'Miran summons Dark Iron Raider 1, timed 180 s, it attacks him (loch_modan.cpp:82, :110)'),
(3800030,0,2,10,2149,180000,0,0,0,0,0,0,0,0,8,3,-5706.97998046875,-3745.389892578125,318.7279968261719,1.0399999618530273,0,'Miran summons Dark Iron Raider 2, timed 180 s, it attacks him (loch_modan.cpp:83, :110)'),
(3800031,0,0,0,0,0,0,0,0,0,0,0,498,0,0,0,0,0,0,0,0,'Miran - text 498 (loch_modan.cpp:86)'),
(3800031,0,1,7,309,0,2,0,3800020,0,23,16,0,0,0,0,0,0,0,0,0,'GroupEventHappens for the starter and the group at reward distance of him (loch_modan.cpp:87-88)'),
(3800031,0,2,39,3800012,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'the 30 s wait of point 23, out of combat (ScriptedEscortAI.cpp:248)'),
(3800032,0,0,39,3800013,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'the end of the path (ScriptedEscortAI.cpp:252-283)'),
(3800033,0,0,72,0,0,0,0,3800020,0,23,16,0,0,0,0,0,0,0,0,0,'attacks the player foe within 40 yd (ScriptedEscortAI.cpp:95-134, the player of the escort only)'),
(3800034,0,0,31,2149,60,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over while a living raider is within 60 yd of him (loch_modan.cpp:97-98, the dying one is dead already)'),
(3800034,0,1,0,0,0,0,0,0,0,0,0,511,0,0,0,0,0,0,0,0,'Miran - text 511 (loch_modan.cpp:99)'),
(3800035,0,0,62,3800040,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'the ambush is over, a new one can start (loch_modan.cpp:183-191)');
DELETE FROM `creature_movement_template` WHERE (`entry`=1379 AND `point`=1) OR (`entry`=1379 AND `point`=10) OR (`entry`=1379 AND `point`=11) OR (`entry`=1379 AND `point`=12) OR (`entry`=1379 AND `point`=13) OR (`entry`=1379 AND `point`=14) OR (`entry`=1379 AND `point`=15) OR (`entry`=1379 AND `point`=16) OR (`entry`=1379 AND `point`=17) OR (`entry`=1379 AND `point`=18) OR (`entry`=1379 AND `point`=19) OR (`entry`=1379 AND `point`=2) OR (`entry`=1379 AND `point`=20) OR (`entry`=1379 AND `point`=21) OR (`entry`=1379 AND `point`=22) OR (`entry`=1379 AND `point`=23) OR (`entry`=1379 AND `point`=24) OR (`entry`=1379 AND `point`=3) OR (`entry`=1379 AND `point`=4) OR (`entry`=1379 AND `point`=5) OR (`entry`=1379 AND `point`=6) OR (`entry`=1379 AND `point`=7) OR (`entry`=1379 AND `point`=8) OR (`entry`=1379 AND `point`=9);
INSERT INTO `creature_movement_template` (`entry`,`point`,`position_x`,`position_y`,`position_z`,`orientation`,`waittime`,`wander_distance`,`script_id`,`path_id`) VALUES
(1379,1,-5751.1201171875,-3441.010009765625,301.7430114746094,100,0,0,0,0),
(1379,10,-5677.0498046875,-3594.35009765625,311.5270080566406,100,0,0,0,0),
(1379,11,-5674.39013671875,-3605.18994140625,312.239013671875,100,0,0,0,0),
(1379,12,-5674.4501953125,-3614.389892578125,312.3370056152344,100,0,0,0,0),
(1379,13,-5673.0498046875,-3630.56005859375,311.1050109863281,100,0,0,0,0),
(1379,14,-5680.33984375,-3645.43994140625,315.18499755859375,100,0,0,0,0),
(1379,15,-5684.4599609375,-3650.050048828125,314.68701171875,100,0,0,0,0),
(1379,16,-5693.89990234375,-3674.139892578125,313.0299987792969,100,0,0,0,0),
(1379,17,-5701.43017578125,-3712.5400390625,313.9590148925781,100,0,0,0,0),
(1379,18,-5698.7900390625,-3720.8798828125,316.9429931640625,100,0,0,0,0),
(1379,19,-5699.9501953125,-3733.6298828125,318.59698486328125,100,0,0,0,0),
(1379,2,-5738.580078125,-3485.139892578125,302.4100036621094,100,0,0,0,0),
(1379,20,-5698.60986328125,-3754.739990234375,322.0469970703125,100,0,0,0,0),
(1379,21,-5688.68017578125,-3769,323.9570007324219,100,0,0,0,0),
(1379,22,-5688.14013671875,-3782.64990234375,322.6669921875,100,0,0,0,0),
(1379,23,-5699.22998046875,-3792.64990234375,322.447998046875,100,30000,0,0,0),
(1379,24,-5700.7998046875,-3792.780029296875,322.5880126953125,100,0,0,0,0),
(1379,3,-5721.6201171875,-3507.85009765625,304.010986328125,100,0,0,0,0),
(1379,4,-5710.2099609375,-3527.969970703125,304.7080078125,100,0,0,0,0),
(1379,5,-5706.919921875,-3542.889892578125,304.8710021972656,100,0,0,0,0),
(1379,6,-5701.52978515625,-3551.239990234375,305.9620056152344,100,0,0,0,0),
(1379,7,-5699.52978515625,-3555.68994140625,306.5050048828125,100,0,0,0,0),
(1379,8,-5690.56005859375,-3571.97998046875,309.0350036621094,100,0,0,0,0),
(1379,9,-5678.60986328125,-3587.169921875,310.60699462890625,100,0,0,0,0);
DELETE FROM `generic_scripts` WHERE `id` IN (3800011,3800012,3800013,3800021);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(3800011,0,0,0,0,0,0,0,0,0,0,0,1936,0,0,0,0,0,0,0,0,'Dark Iron Raider - text 1936, the first of the two (loch_modan.cpp:107-108)'),
(3800012,0,0,20,0,0,0,1,0,0,0,16,0,0,0,0,0,0,0,0,3800004,'stands at the point: idle, the path dropped, so no evade walks him on (ScriptedEscortAI.cpp:248)'),
(3800012,0,1,34,1,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,3800004,'home on the spot: a fight here ends with him back at the point (ScriptedEscortAI.cpp:210)'),
(3800012,1,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 1 of 30, counted only while he has no victim (over with the escort)'),
(3800012,2,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 2 of 30, counted only while he has no victim (over with the escort)'),
(3800012,3,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 3 of 30, counted only while he has no victim (over with the escort)'),
(3800012,4,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 4 of 30, counted only while he has no victim (over with the escort)'),
(3800012,5,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 5 of 30, counted only while he has no victim (over with the escort)'),
(3800012,6,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 6 of 30, counted only while he has no victim (over with the escort)'),
(3800012,7,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 7 of 30, counted only while he has no victim (over with the escort)'),
(3800012,8,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 8 of 30, counted only while he has no victim (over with the escort)'),
(3800012,9,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 9 of 30, counted only while he has no victim (over with the escort)'),
(3800012,10,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 10 of 30, counted only while he has no victim (over with the escort)'),
(3800012,11,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 11 of 30, counted only while he has no victim (over with the escort)'),
(3800012,12,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 12 of 30, counted only while he has no victim (over with the escort)'),
(3800012,13,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 13 of 30, counted only while he has no victim (over with the escort)'),
(3800012,14,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 14 of 30, counted only while he has no victim (over with the escort)'),
(3800012,15,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 15 of 30, counted only while he has no victim (over with the escort)'),
(3800012,16,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 16 of 30, counted only while he has no victim (over with the escort)'),
(3800012,17,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 17 of 30, counted only while he has no victim (over with the escort)'),
(3800012,18,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 18 of 30, counted only while he has no victim (over with the escort)'),
(3800012,19,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 19 of 30, counted only while he has no victim (over with the escort)'),
(3800012,20,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 20 of 30, counted only while he has no victim (over with the escort)'),
(3800012,21,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 21 of 30, counted only while he has no victim (over with the escort)'),
(3800012,22,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 22 of 30, counted only while he has no victim (over with the escort)'),
(3800012,23,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 23 of 30, counted only while he has no victim (over with the escort)'),
(3800012,24,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 24 of 30, counted only while he has no victim (over with the escort)'),
(3800012,25,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 25 of 30, counted only while he has no victim (over with the escort)'),
(3800012,26,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 26 of 30, counted only while he has no victim (over with the escort)'),
(3800012,27,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 27 of 30, counted only while he has no victim (over with the escort)'),
(3800012,28,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 28 of 30, counted only while he has no victim (over with the escort)'),
(3800012,29,0,32,3800004,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 29 of 30, counted only while he has no victim (over with the escort)'),
(3800012,30,0,34,2,0,0,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'home back at his spawn point (the C++ walks by points and never sets one, ScriptedEscortAI.cpp:294)'),
(3800012,30,1,60,2,23,0,0,0,0,0,144,0,0,0,0,0,0,0,0,3800004,'walks on from point 23 to 24 (key 23 = template point 24)'),
(3800013,0,0,4,147,2,1,0,0,0,0,0,0,0,0,0,0,0,0,0,3800004,'the quest giver flag back (ScriptedEscortAI.cpp:274)'),
(3800013,0,1,62,3800020,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,3800004,'the escort ends in success'),
(3800013,0,2,34,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'home back at his spawn point before he goes (the core keeps it into the respawn)'),
(3800013,0,3,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'he disappears and comes back at his respawn (ScriptedEscortAI.cpp:275)'),
(3800021,0,0,70,309,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'the starter and his group fail the quest (ScriptedEscortAI.cpp:168-178)'),
(3800021,0,1,4,147,2,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the quest giver flag back (ScriptedEscortAI.cpp:332-349)'),
(3800021,0,2,34,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'home back at his spawn point before he goes (the core keeps it into the respawn)'),
(3800021,0,3,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1000,'he disappears if alive and comes back at his respawn (ScriptedEscortAI.cpp:332-349)');
DELETE FROM `quest_start_scripts` WHERE `id` IN (309);
INSERT INTO `quest_start_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(309,0,0,32,230121,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over when the module holds the name npc_miran: its C++ runs the escort (loch_modan.cpp:115-123)'),
(309,0,1,32,3800004,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over if the escort already runs (the C++ Start is refused while it escorts, ScriptedEscortAI.cpp:476)'),
(309,0,2,32,999,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over while Miran is in combat (the C++ Start is refused then, ScriptedEscortAI.cpp:470)'),
(309,0,3,4,147,2,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'no quest giver flag while he walks (ScriptedEscortAI.cpp:513)'),
(309,0,4,61,3800020,3600,0,0,0,0,0,0,0,0,3800007,3800021,0,0,0,0,0,'the escort: one hour, ends at the last point, fails with him or the player (ScriptedEscortAI.cpp:168-178 and :307-327)'),
(309,0,5,25,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'walks (loch_modan.cpp:120 Start(false))'),
(309,0,6,60,2,0,2500,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'walks the path of his entry from point 1, the first wait 2.5 s (ScriptedEscortAI.cpp:30)');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(230126,1025,2,100,0,0,0),
(230130,1025,1,0,0,0,0);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (1379,1380) AND `ai_name`='';
UPDATE `quest_template` SET `StartScript`=309 WHERE `entry` IN (309) AND `StartScript`=0;
