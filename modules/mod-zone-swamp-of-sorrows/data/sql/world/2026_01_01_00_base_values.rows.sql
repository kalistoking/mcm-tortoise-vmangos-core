-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
DELETE FROM `conditions` WHERE `condition_entry` IN (5391030,5391031,5391032,5391033);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5391030,-1,230126,999,1000,0,0),
(5391031,-2,230130,5391030,0,0,0),
(5391032,36,5391020,0,0,0,0),
(5391033,36,5391020,0,0,0,1);
DELETE FROM `creature_ai_events` WHERE `id` IN (5391001,5391002,5391003,5391004,5391005,5391006);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(5391001,5391,5391032,29,0,100,1,2,0,0,0,5391001,0,0,'Galen Goodward - point 0 reached: the cage shut, the 3 s wait'),
(5391002,5391,5391032,29,0,100,1,2,20,0,0,5391002,0,0,'Galen Goodward - point 20 reached: 1855, 2076, the group credit, run'),
(5391003,5391,5391032,29,0,100,1,2,21,0,0,5391003,0,0,'Galen Goodward - point 21 reached: the end of the path'),
(5391004,5391,5391032,4,0,100,0,0,0,0,0,5391004,0,0,'Galen Goodward - a fight starts while he escorts: 1628 or 1629'),
(5391005,5391,5391032,1,0,100,1,1000,1000,1000,1000,5391005,0,0,'Galen Goodward - every second out of combat while he escorts: help the player'),
(5391006,5391,5391033,1,0,100,1,6000,6000,6000,6000,5391006,0,0,'Galen Goodward - every 6 s out of combat while no escort runs: 7124');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (5391001,5391002,5391003,5391004,5391005,5391006);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5391001,0,0,87,0,0,0,0,29361,0,14,16,0,0,0,0,0,0,0,0,0,'the cage shut again (swamp_of_sorrows.cpp:103-106)'),
(5391001,0,1,39,5391011,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'the 3 s wait of point 0, out of combat (ScriptedEscortAI.cpp:248)'),
(5391002,0,0,35,0,0,0,0,5391020,0,23,16,0,0,0,0,0,0,0,0,0,'faces the player (swamp_of_sorrows.cpp:110)'),
(5391002,0,1,0,0,0,0,0,5391020,0,23,16,1855,0,0,0,0,0,0,0,0,'text 1855 to the player (swamp_of_sorrows.cpp:111)'),
(5391002,0,2,0,0,0,0,0,5391020,0,23,16,2076,0,0,0,0,0,0,0,0,'emote 2076 to the player (swamp_of_sorrows.cpp:112)'),
(5391002,0,3,7,1393,0,2,0,5391020,0,23,16,0,0,0,0,0,0,0,0,0,'GroupEventHappens for the starter and the group at reward distance of him (swamp_of_sorrows.cpp:113)'),
(5391002,0,4,25,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'runs from here (swamp_of_sorrows.cpp:115)'),
(5391002,0,5,39,5391012,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'the 15 s wait of point 20, out of combat (ScriptedEscortAI.cpp:248)'),
(5391003,0,0,39,5391013,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'the end of the path (ScriptedEscortAI.cpp:252-283)'),
(5391004,0,0,0,0,0,0,0,0,0,0,0,1628,1629,0,0,0,0,0,0,0,'text 1628 or 1629 to the attacker (swamp_of_sorrows.cpp:69-73)'),
(5391005,0,0,72,0,0,0,0,5391020,0,23,16,0,0,0,0,0,0,0,0,0,'attacks the player foe within 40 yd (ScriptedEscortAI.cpp:95-134, the player of the escort only)'),
(5391006,0,0,0,0,0,0,0,0,0,0,0,7124,0,0,0,0,0,0,0,0,'text 7124 while no escort runs (swamp_of_sorrows.cpp:123-128 as meant)');
DELETE FROM `creature_movement_template` WHERE (`entry`=5391 AND `point`=1) OR (`entry`=5391 AND `point`=10) OR (`entry`=5391 AND `point`=11) OR (`entry`=5391 AND `point`=12) OR (`entry`=5391 AND `point`=13) OR (`entry`=5391 AND `point`=14) OR (`entry`=5391 AND `point`=15) OR (`entry`=5391 AND `point`=16) OR (`entry`=5391 AND `point`=17) OR (`entry`=5391 AND `point`=18) OR (`entry`=5391 AND `point`=19) OR (`entry`=5391 AND `point`=2) OR (`entry`=5391 AND `point`=20) OR (`entry`=5391 AND `point`=21) OR (`entry`=5391 AND `point`=22) OR (`entry`=5391 AND `point`=3) OR (`entry`=5391 AND `point`=4) OR (`entry`=5391 AND `point`=5) OR (`entry`=5391 AND `point`=6) OR (`entry`=5391 AND `point`=7) OR (`entry`=5391 AND `point`=8) OR (`entry`=5391 AND `point`=9);
INSERT INTO `creature_movement_template` (`entry`,`point`,`position_x`,`position_y`,`position_z`,`orientation`,`waittime`,`wander_distance`,`script_id`,`path_id`) VALUES
(5391,1,-9901.1201171875,-3727.2900390625,22.110000610351562,100,3000,0,0,0),
(5391,10,-10002.2998046875,-3611.669921875,22.260000228881836,100,0,0,0,0),
(5391,11,-9999.25,-3586.330078125,21.850000381469727,100,0,0,0,0),
(5391,12,-10006.5,-3571.989990234375,21.670000076293945,100,0,0,0,0),
(5391,13,-10014.2998046875,-3545.239990234375,21.670000076293945,100,0,0,0,0),
(5391,14,-10018.900390625,-3525.030029296875,21.68000030517578,100,0,0,0,0),
(5391,15,-10030.2001953125,-3514.77001953125,21.670000076293945,100,0,0,0,0),
(5391,16,-10045.099609375,-3501.489990234375,21.670000076293945,100,0,0,0,0),
(5391,17,-10052.900390625,-3479.1298828125,21.670000076293945,100,0,0,0,0),
(5391,18,-10060.7001953125,-3460.31005859375,21.670000076293945,100,0,0,0,0),
(5391,19,-10074.7001953125,-3436.85009765625,20.969999313354492,100,0,0,0,0),
(5391,2,-9909.26953125,-3727.81005859375,23.25,100,0,0,0,0),
(5391,20,-10074.7001953125,-3436.85009765625,20.969999313354492,100,0,0,0,0),
(5391,21,-10072.900390625,-3408.919921875,20.43000030517578,100,15000,0,0,0),
(5391,22,-10108,-3406.050048828125,22.059999465942383,100,0,0,0,0),
(5391,3,-9935.25,-3729.02001953125,22.110000610351562,100,0,0,0,0),
(5391,4,-9945.830078125,-3719.340087890625,21.68000030517578,100,0,0,0,0),
(5391,5,-9963.41015625,-3710.179931640625,21.709999084472656,100,0,0,0,0),
(5391,6,-9972.75,-3690.1298828125,21.68000030517578,100,0,0,0,0),
(5391,7,-9989.7001953125,-3669.669921875,21.670000076293945,100,0,0,0,0),
(5391,8,-9989.2099609375,-3647.760009765625,23,100,0,0,0,0),
(5391,9,-9992.26953125,-3633.739990234375,21.670000076293945,100,0,0,0,0);
DELETE FROM `generic_scripts` WHERE `id` IN (5391011,5391012,5391013,5391014);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5391011,0,0,20,0,0,0,1,0,0,0,16,0,0,0,0,0,0,0,0,5391032,'stands at the point: idle, the path dropped, so no evade can walk him on (ScriptedEscortAI.cpp:248)'),
(5391011,0,1,34,1,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,5391032,'home on the spot: a fight here ends with him back at the point (ScriptedEscortAI.cpp:210)'),
(5391011,1,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 1 of 3, counted only while he has no victim (over with the escort)'),
(5391011,2,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 2 of 3, counted only while he has no victim (over with the escort)'),
(5391011,3,0,34,2,0,0,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'home back at his spawn point (the C++ walks by points and never sets one, ScriptedEscortAI.cpp:294)'),
(5391011,3,1,60,2,1,0,0,0,0,0,144,0,0,0,0,0,0,0,0,5391032,'walks on from point 0 to 1 (key 1 = template point 2)'),
(5391012,0,0,20,0,0,0,1,0,0,0,16,0,0,0,0,0,0,0,0,5391032,'stands at the point: idle, the path dropped, so no evade can walk him on (ScriptedEscortAI.cpp:248)'),
(5391012,0,1,34,1,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,5391032,'home on the spot: a fight here ends with him back at the point (ScriptedEscortAI.cpp:210)'),
(5391012,1,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 1 of 15, counted only while he has no victim (over with the escort)'),
(5391012,2,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 2 of 15, counted only while he has no victim (over with the escort)'),
(5391012,3,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 3 of 15, counted only while he has no victim (over with the escort)'),
(5391012,4,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 4 of 15, counted only while he has no victim (over with the escort)'),
(5391012,5,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 5 of 15, counted only while he has no victim (over with the escort)'),
(5391012,6,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 6 of 15, counted only while he has no victim (over with the escort)'),
(5391012,7,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 7 of 15, counted only while he has no victim (over with the escort)'),
(5391012,8,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 8 of 15, counted only while he has no victim (over with the escort)'),
(5391012,9,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 9 of 15, counted only while he has no victim (over with the escort)'),
(5391012,10,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 10 of 15, counted only while he has no victim (over with the escort)'),
(5391012,11,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 11 of 15, counted only while he has no victim (over with the escort)'),
(5391012,12,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 12 of 15, counted only while he has no victim (over with the escort)'),
(5391012,13,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 13 of 15, counted only while he has no victim (over with the escort)'),
(5391012,14,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 14 of 15, counted only while he has no victim (over with the escort)'),
(5391012,15,0,0,0,0,0,0,0,0,0,144,1856,0,0,0,0,0,0,0,5391032,'emote 1856 as he leaves (swamp_of_sorrows.cpp:93-95, the C++ WaypointStart(21))'),
(5391012,15,1,34,2,0,0,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'home back at his spawn point (the C++ walks by points and never sets one, ScriptedEscortAI.cpp:294)'),
(5391012,15,2,60,2,21,0,0,0,0,0,144,0,0,0,0,0,0,0,0,5391032,'runs on from point 20 to 21 (key 21 = template point 22)'),
(5391013,0,0,4,147,2,1,0,0,0,0,0,0,0,0,0,0,0,0,0,5391032,'the quest giver flag back (ScriptedEscortAI.cpp:252-283)'),
(5391013,0,1,62,5391020,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5391032,'the escort ends in success'),
(5391013,0,2,34,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'home back at his spawn point before he goes (the core keeps it into the respawn, Creature.cpp:483)'),
(5391013,0,3,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'he disappears and comes back at his respawn (ScriptedEscortAI.cpp:275)'),
(5391014,0,0,70,1393,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'the starter and his group fail the quest (ScriptedEscortAI.cpp:168-178)'),
(5391014,0,1,4,147,2,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the quest giver flag back (ScriptedEscortAI.cpp:332-349)'),
(5391014,0,2,34,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'home back at his spawn point before he goes (the core keeps it into the respawn, Creature.cpp:483)'),
(5391014,0,3,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1000,'he disappears if alive and comes back at his respawn (ScriptedEscortAI.cpp:332-349)');
DELETE FROM `quest_start_scripts` WHERE `id` IN (1393);
INSERT INTO `quest_start_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1393,0,0,32,230121,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over when the module holds the name npc_galen_goodward: its C++ runs the escort (swamp_of_sorrows.cpp:139-153)'),
(1393,0,1,32,5391032,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over if the escort already runs (the C++ Start is refused while it escorts, ScriptedEscortAI.cpp:476)'),
(1393,0,2,4,147,2,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'no quest giver flag while he walks (ScriptedEscortAI.cpp:513)'),
(1393,0,3,22,495,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'faction 495 until he respawns (swamp_of_sorrows.cpp:148)'),
(1393,0,4,0,0,0,0,0,0,0,0,0,1854,0,0,0,0,0,0,0,0,'Galen Goodward - the accept text 1854 (swamp_of_sorrows.cpp:149)'),
(1393,0,5,61,5391020,3600,0,0,0,0,0,0,0,0,5391031,5391014,0,0,0,0,0,'the escort: one hour, ends at the last point, fails with him or the player (ScriptedEscortAI.cpp:168-178 and :307-327)'),
(1393,0,6,25,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'walks (swamp_of_sorrows.cpp:146 Start(false))'),
(1393,0,7,60,2,0,2500,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'walks the path of his entry from point 1, the first wait 2.5 s (ScriptedEscortAI.cpp:30)'),
(1393,3,8,11,29361,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5391032,'the cage opens as he leaves it (swamp_of_sorrows.cpp:79-92, the C++ WaypointStart(0))');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(230126,1025,2,100,0,0,0),
(230130,1025,1,0,0,0,0);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (5391) AND `ai_name`='';
UPDATE `quest_template` SET `StartScript`=1393 WHERE `entry` IN (1393) AND `StartScript`=0;
DELETE FROM `conditions` WHERE `condition_entry` IN (5391030,5391031,5391032,5391033);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5391030,-1,230126,999,1000,0,0),
(5391031,-2,230130,5391030,0,0,0),
(5391032,36,5391020,0,0,0,0),
(5391033,36,5391020,0,0,0,1);
DELETE FROM `creature_ai_events` WHERE `id` IN (5391001,5391002,5391003,5391004,5391005,5391006);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(5391001,5391,5391032,29,0,100,1,2,0,0,0,5391001,0,0,'Galen Goodward - point 0 reached: the cage shut, the 3 s wait'),
(5391002,5391,5391032,29,0,100,1,2,20,0,0,5391002,0,0,'Galen Goodward - point 20 reached: 1855, 2076, the group credit, run'),
(5391003,5391,5391032,29,0,100,1,2,21,0,0,5391003,0,0,'Galen Goodward - point 21 reached: the end of the path'),
(5391004,5391,5391032,4,0,100,0,0,0,0,0,5391004,0,0,'Galen Goodward - a fight starts while he escorts: 1628 or 1629'),
(5391005,5391,5391032,1,0,100,1,1000,1000,1000,1000,5391005,0,0,'Galen Goodward - every second out of combat while he escorts: help the player'),
(5391006,5391,5391033,1,0,100,1,6000,6000,6000,6000,5391006,0,0,'Galen Goodward - every 6 s out of combat while no escort runs: 7124');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (5391001,5391002,5391003,5391004,5391005,5391006);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5391001,0,0,87,0,0,0,0,29361,0,14,16,0,0,0,0,0,0,0,0,0,'the cage shut again (swamp_of_sorrows.cpp:103-106)'),
(5391001,0,1,39,5391011,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'the 3 s wait of point 0, out of combat (ScriptedEscortAI.cpp:248)'),
(5391002,0,0,35,0,0,0,0,5391020,0,23,16,0,0,0,0,0,0,0,0,0,'faces the player (swamp_of_sorrows.cpp:110)'),
(5391002,0,1,0,0,0,0,0,5391020,0,23,16,1855,0,0,0,0,0,0,0,0,'text 1855 to the player (swamp_of_sorrows.cpp:111)'),
(5391002,0,2,0,0,0,0,0,5391020,0,23,16,2076,0,0,0,0,0,0,0,0,'emote 2076 to the player (swamp_of_sorrows.cpp:112)'),
(5391002,0,3,7,1393,0,2,0,5391020,0,23,16,0,0,0,0,0,0,0,0,0,'GroupEventHappens for the starter and the group at reward distance of him (swamp_of_sorrows.cpp:113)'),
(5391002,0,4,25,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'runs from here (swamp_of_sorrows.cpp:115)'),
(5391002,0,5,39,5391012,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'the 15 s wait of point 20, out of combat (ScriptedEscortAI.cpp:248)'),
(5391003,0,0,39,5391013,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'the end of the path (ScriptedEscortAI.cpp:252-283)'),
(5391004,0,0,0,0,0,0,0,0,0,0,0,1628,1629,0,0,0,0,0,0,0,'text 1628 or 1629 to the attacker (swamp_of_sorrows.cpp:69-73)'),
(5391005,0,0,72,0,0,0,0,5391020,0,23,16,0,0,0,0,0,0,0,0,0,'attacks the player foe within 40 yd (ScriptedEscortAI.cpp:95-134, the player of the escort only)'),
(5391006,0,0,0,0,0,0,0,0,0,0,0,7124,0,0,0,0,0,0,0,0,'text 7124 while no escort runs (swamp_of_sorrows.cpp:123-128 as meant)');
DELETE FROM `creature_movement_template` WHERE (`entry`=5391 AND `point`=1) OR (`entry`=5391 AND `point`=10) OR (`entry`=5391 AND `point`=11) OR (`entry`=5391 AND `point`=12) OR (`entry`=5391 AND `point`=13) OR (`entry`=5391 AND `point`=14) OR (`entry`=5391 AND `point`=15) OR (`entry`=5391 AND `point`=16) OR (`entry`=5391 AND `point`=17) OR (`entry`=5391 AND `point`=18) OR (`entry`=5391 AND `point`=19) OR (`entry`=5391 AND `point`=2) OR (`entry`=5391 AND `point`=20) OR (`entry`=5391 AND `point`=21) OR (`entry`=5391 AND `point`=22) OR (`entry`=5391 AND `point`=3) OR (`entry`=5391 AND `point`=4) OR (`entry`=5391 AND `point`=5) OR (`entry`=5391 AND `point`=6) OR (`entry`=5391 AND `point`=7) OR (`entry`=5391 AND `point`=8) OR (`entry`=5391 AND `point`=9);
INSERT INTO `creature_movement_template` (`entry`,`point`,`position_x`,`position_y`,`position_z`,`orientation`,`waittime`,`wander_distance`,`script_id`,`path_id`) VALUES
(5391,1,-9901.1201171875,-3727.2900390625,22.110000610351562,100,3000,0,0,0),
(5391,10,-10002.2998046875,-3611.669921875,22.260000228881836,100,0,0,0,0),
(5391,11,-9999.25,-3586.330078125,21.850000381469727,100,0,0,0,0),
(5391,12,-10006.5,-3571.989990234375,21.670000076293945,100,0,0,0,0),
(5391,13,-10014.2998046875,-3545.239990234375,21.670000076293945,100,0,0,0,0),
(5391,14,-10018.900390625,-3525.030029296875,21.68000030517578,100,0,0,0,0),
(5391,15,-10030.2001953125,-3514.77001953125,21.670000076293945,100,0,0,0,0),
(5391,16,-10045.099609375,-3501.489990234375,21.670000076293945,100,0,0,0,0),
(5391,17,-10052.900390625,-3479.1298828125,21.670000076293945,100,0,0,0,0),
(5391,18,-10060.7001953125,-3460.31005859375,21.670000076293945,100,0,0,0,0),
(5391,19,-10074.7001953125,-3436.85009765625,20.969999313354492,100,0,0,0,0),
(5391,2,-9909.26953125,-3727.81005859375,23.25,100,0,0,0,0),
(5391,20,-10074.7001953125,-3436.85009765625,20.969999313354492,100,0,0,0,0),
(5391,21,-10072.900390625,-3408.919921875,20.43000030517578,100,15000,0,0,0),
(5391,22,-10108,-3406.050048828125,22.059999465942383,100,0,0,0,0),
(5391,3,-9935.25,-3729.02001953125,22.110000610351562,100,0,0,0,0),
(5391,4,-9945.830078125,-3719.340087890625,21.68000030517578,100,0,0,0,0),
(5391,5,-9963.41015625,-3710.179931640625,21.709999084472656,100,0,0,0,0),
(5391,6,-9972.75,-3690.1298828125,21.68000030517578,100,0,0,0,0),
(5391,7,-9989.7001953125,-3669.669921875,21.670000076293945,100,0,0,0,0),
(5391,8,-9989.2099609375,-3647.760009765625,23,100,0,0,0,0),
(5391,9,-9992.26953125,-3633.739990234375,21.670000076293945,100,0,0,0,0);
DELETE FROM `generic_scripts` WHERE `id` IN (5391011,5391012,5391013,5391014);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5391011,0,0,20,0,0,0,1,0,0,0,16,0,0,0,0,0,0,0,0,5391032,'stands at the point: idle, the path dropped, so no evade can walk him on (ScriptedEscortAI.cpp:248)'),
(5391011,0,1,34,1,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,5391032,'home on the spot: a fight here ends with him back at the point (ScriptedEscortAI.cpp:210)'),
(5391011,1,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 1 of 3, counted only while he has no victim (over with the escort)'),
(5391011,2,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 2 of 3, counted only while he has no victim (over with the escort)'),
(5391011,3,0,34,2,0,0,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'home back at his spawn point (the C++ walks by points and never sets one, ScriptedEscortAI.cpp:294)'),
(5391011,3,1,60,2,1,0,0,0,0,0,144,0,0,0,0,0,0,0,0,5391032,'walks on from point 0 to 1 (key 1 = template point 2)'),
(5391012,0,0,20,0,0,0,1,0,0,0,16,0,0,0,0,0,0,0,0,5391032,'stands at the point: idle, the path dropped, so no evade can walk him on (ScriptedEscortAI.cpp:248)'),
(5391012,0,1,34,1,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,5391032,'home on the spot: a fight here ends with him back at the point (ScriptedEscortAI.cpp:210)'),
(5391012,1,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 1 of 15, counted only while he has no victim (over with the escort)'),
(5391012,2,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 2 of 15, counted only while he has no victim (over with the escort)'),
(5391012,3,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 3 of 15, counted only while he has no victim (over with the escort)'),
(5391012,4,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 4 of 15, counted only while he has no victim (over with the escort)'),
(5391012,5,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 5 of 15, counted only while he has no victim (over with the escort)'),
(5391012,6,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 6 of 15, counted only while he has no victim (over with the escort)'),
(5391012,7,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 7 of 15, counted only while he has no victim (over with the escort)'),
(5391012,8,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 8 of 15, counted only while he has no victim (over with the escort)'),
(5391012,9,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 9 of 15, counted only while he has no victim (over with the escort)'),
(5391012,10,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 10 of 15, counted only while he has no victim (over with the escort)'),
(5391012,11,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 11 of 15, counted only while he has no victim (over with the escort)'),
(5391012,12,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 12 of 15, counted only while he has no victim (over with the escort)'),
(5391012,13,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 13 of 15, counted only while he has no victim (over with the escort)'),
(5391012,14,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 14 of 15, counted only while he has no victim (over with the escort)'),
(5391012,15,0,0,0,0,0,0,0,0,0,144,1856,0,0,0,0,0,0,0,5391032,'emote 1856 as he leaves (swamp_of_sorrows.cpp:93-95, the C++ WaypointStart(21))'),
(5391012,15,1,34,2,0,0,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'home back at his spawn point (the C++ walks by points and never sets one, ScriptedEscortAI.cpp:294)'),
(5391012,15,2,60,2,21,0,0,0,0,0,144,0,0,0,0,0,0,0,0,5391032,'runs on from point 20 to 21 (key 21 = template point 22)'),
(5391013,0,0,4,147,2,1,0,0,0,0,0,0,0,0,0,0,0,0,0,5391032,'the quest giver flag back (ScriptedEscortAI.cpp:252-283)'),
(5391013,0,1,62,5391020,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5391032,'the escort ends in success'),
(5391013,0,2,34,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'home back at his spawn point before he goes (the core keeps it into the respawn, Creature.cpp:483)'),
(5391013,0,3,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'he disappears and comes back at his respawn (ScriptedEscortAI.cpp:275)'),
(5391014,0,0,70,1393,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'the starter and his group fail the quest (ScriptedEscortAI.cpp:168-178)'),
(5391014,0,1,4,147,2,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the quest giver flag back (ScriptedEscortAI.cpp:332-349)'),
(5391014,0,2,34,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'home back at his spawn point before he goes (the core keeps it into the respawn, Creature.cpp:483)'),
(5391014,0,3,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1000,'he disappears if alive and comes back at his respawn (ScriptedEscortAI.cpp:332-349)');
DELETE FROM `quest_start_scripts` WHERE `id` IN (1393);
INSERT INTO `quest_start_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1393,0,0,32,230121,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over when the module holds the name npc_galen_goodward: its C++ runs the escort (swamp_of_sorrows.cpp:139-153)'),
(1393,0,1,32,5391032,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over if the escort already runs (the C++ Start is refused while it escorts, ScriptedEscortAI.cpp:476)'),
(1393,0,2,4,147,2,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'no quest giver flag while he walks (ScriptedEscortAI.cpp:513)'),
(1393,0,3,22,495,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'faction 495 until he respawns (swamp_of_sorrows.cpp:148)'),
(1393,0,4,0,0,0,0,0,0,0,0,0,1854,0,0,0,0,0,0,0,0,'Galen Goodward - the accept text 1854 (swamp_of_sorrows.cpp:149)'),
(1393,0,5,61,5391020,3600,0,0,0,0,0,0,0,0,5391031,5391014,0,0,0,0,0,'the escort: one hour, ends at the last point, fails with him or the player (ScriptedEscortAI.cpp:168-178 and :307-327)'),
(1393,0,6,25,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'walks (swamp_of_sorrows.cpp:146 Start(false))'),
(1393,0,7,60,2,0,2500,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'walks the path of his entry from point 1, the first wait 2.5 s (ScriptedEscortAI.cpp:30)'),
(1393,3,8,11,29361,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5391032,'the cage opens as he leaves it (swamp_of_sorrows.cpp:79-92, the C++ WaypointStart(0))');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(230126,1025,2,100,0,0,0),
(230130,1025,1,0,0,0,0);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (5391) AND `ai_name`='';
UPDATE `quest_template` SET `StartScript`=1393 WHERE `entry` IN (1393) AND `StartScript`=0;
DELETE FROM `conditions` WHERE `condition_entry` IN (5391030,5391031,5391032,5391033);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5391030,-1,230126,999,1000,0,0),
(5391031,-2,230130,5391030,0,0,0),
(5391032,36,5391020,0,0,0,0),
(5391033,36,5391020,0,0,0,1);
DELETE FROM `creature_ai_events` WHERE `id` IN (5391001,5391002,5391003,5391004,5391005,5391006);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(5391001,5391,5391032,29,0,100,1,2,0,0,0,5391001,0,0,'Galen Goodward - point 0 reached: the cage shut, the 3 s wait'),
(5391002,5391,5391032,29,0,100,1,2,20,0,0,5391002,0,0,'Galen Goodward - point 20 reached: 1855, 2076, the group credit, run'),
(5391003,5391,5391032,29,0,100,1,2,21,0,0,5391003,0,0,'Galen Goodward - point 21 reached: the end of the path'),
(5391004,5391,5391032,4,0,100,0,0,0,0,0,5391004,0,0,'Galen Goodward - a fight starts while he escorts: 1628 or 1629'),
(5391005,5391,5391032,1,0,100,1,1000,1000,1000,1000,5391005,0,0,'Galen Goodward - every second out of combat while he escorts: help the player'),
(5391006,5391,5391033,1,0,100,1,6000,6000,6000,6000,5391006,0,0,'Galen Goodward - every 6 s out of combat while no escort runs: 7124');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (5391001,5391002,5391003,5391004,5391005,5391006);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5391001,0,0,87,0,0,0,0,29361,0,14,16,0,0,0,0,0,0,0,0,0,'the cage shut again (swamp_of_sorrows.cpp:103-106)'),
(5391001,0,1,39,5391011,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'the 3 s wait of point 0, out of combat (ScriptedEscortAI.cpp:248)'),
(5391002,0,0,35,0,0,0,0,5391020,0,23,16,0,0,0,0,0,0,0,0,0,'faces the player (swamp_of_sorrows.cpp:110)'),
(5391002,0,1,0,0,0,0,0,5391020,0,23,16,1855,0,0,0,0,0,0,0,0,'text 1855 to the player (swamp_of_sorrows.cpp:111)'),
(5391002,0,2,0,0,0,0,0,5391020,0,23,16,2076,0,0,0,0,0,0,0,0,'emote 2076 to the player (swamp_of_sorrows.cpp:112)'),
(5391002,0,3,7,1393,0,2,0,5391020,0,23,16,0,0,0,0,0,0,0,0,0,'GroupEventHappens for the starter and the group at reward distance of him (swamp_of_sorrows.cpp:113)'),
(5391002,0,4,25,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'runs from here (swamp_of_sorrows.cpp:115)'),
(5391002,0,5,39,5391012,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'the 15 s wait of point 20, out of combat (ScriptedEscortAI.cpp:248)'),
(5391003,0,0,39,5391013,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'the end of the path (ScriptedEscortAI.cpp:252-283)'),
(5391004,0,0,0,0,0,0,0,0,0,0,0,1628,1629,0,0,0,0,0,0,0,'text 1628 or 1629 to the attacker (swamp_of_sorrows.cpp:69-73)'),
(5391005,0,0,72,0,0,0,0,5391020,0,23,16,0,0,0,0,0,0,0,0,0,'attacks the player foe within 40 yd (ScriptedEscortAI.cpp:95-134, the player of the escort only)'),
(5391006,0,0,0,0,0,0,0,0,0,0,0,7124,0,0,0,0,0,0,0,0,'text 7124 while no escort runs (swamp_of_sorrows.cpp:123-128 as meant)');
DELETE FROM `creature_movement_template` WHERE (`entry`=5391 AND `point`=1) OR (`entry`=5391 AND `point`=10) OR (`entry`=5391 AND `point`=11) OR (`entry`=5391 AND `point`=12) OR (`entry`=5391 AND `point`=13) OR (`entry`=5391 AND `point`=14) OR (`entry`=5391 AND `point`=15) OR (`entry`=5391 AND `point`=16) OR (`entry`=5391 AND `point`=17) OR (`entry`=5391 AND `point`=18) OR (`entry`=5391 AND `point`=19) OR (`entry`=5391 AND `point`=2) OR (`entry`=5391 AND `point`=20) OR (`entry`=5391 AND `point`=21) OR (`entry`=5391 AND `point`=22) OR (`entry`=5391 AND `point`=3) OR (`entry`=5391 AND `point`=4) OR (`entry`=5391 AND `point`=5) OR (`entry`=5391 AND `point`=6) OR (`entry`=5391 AND `point`=7) OR (`entry`=5391 AND `point`=8) OR (`entry`=5391 AND `point`=9);
INSERT INTO `creature_movement_template` (`entry`,`point`,`position_x`,`position_y`,`position_z`,`orientation`,`waittime`,`wander_distance`,`script_id`,`path_id`) VALUES
(5391,1,-9901.1201171875,-3727.2900390625,22.110000610351562,100,3000,0,0,0),
(5391,10,-10002.2998046875,-3611.669921875,22.260000228881836,100,0,0,0,0),
(5391,11,-9999.25,-3586.330078125,21.850000381469727,100,0,0,0,0),
(5391,12,-10006.5,-3571.989990234375,21.670000076293945,100,0,0,0,0),
(5391,13,-10014.2998046875,-3545.239990234375,21.670000076293945,100,0,0,0,0),
(5391,14,-10018.900390625,-3525.030029296875,21.68000030517578,100,0,0,0,0),
(5391,15,-10030.2001953125,-3514.77001953125,21.670000076293945,100,0,0,0,0),
(5391,16,-10045.099609375,-3501.489990234375,21.670000076293945,100,0,0,0,0),
(5391,17,-10052.900390625,-3479.1298828125,21.670000076293945,100,0,0,0,0),
(5391,18,-10060.7001953125,-3460.31005859375,21.670000076293945,100,0,0,0,0),
(5391,19,-10074.7001953125,-3436.85009765625,20.969999313354492,100,0,0,0,0),
(5391,2,-9909.26953125,-3727.81005859375,23.25,100,0,0,0,0),
(5391,20,-10074.7001953125,-3436.85009765625,20.969999313354492,100,0,0,0,0),
(5391,21,-10072.900390625,-3408.919921875,20.43000030517578,100,15000,0,0,0),
(5391,22,-10108,-3406.050048828125,22.059999465942383,100,0,0,0,0),
(5391,3,-9935.25,-3729.02001953125,22.110000610351562,100,0,0,0,0),
(5391,4,-9945.830078125,-3719.340087890625,21.68000030517578,100,0,0,0,0),
(5391,5,-9963.41015625,-3710.179931640625,21.709999084472656,100,0,0,0,0),
(5391,6,-9972.75,-3690.1298828125,21.68000030517578,100,0,0,0,0),
(5391,7,-9989.7001953125,-3669.669921875,21.670000076293945,100,0,0,0,0),
(5391,8,-9989.2099609375,-3647.760009765625,23,100,0,0,0,0),
(5391,9,-9992.26953125,-3633.739990234375,21.670000076293945,100,0,0,0,0);
DELETE FROM `generic_scripts` WHERE `id` IN (5391011,5391012,5391013,5391014);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5391011,0,0,20,0,0,0,1,0,0,0,16,0,0,0,0,0,0,0,0,5391032,'stands at the point: idle, the path dropped, so no evade can walk him on (ScriptedEscortAI.cpp:248)'),
(5391011,0,1,34,1,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,5391032,'home on the spot: a fight here ends with him back at the point (ScriptedEscortAI.cpp:210)'),
(5391011,1,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 1 of 3, counted only while he has no victim (over with the escort)'),
(5391011,2,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 2 of 3, counted only while he has no victim (over with the escort)'),
(5391011,3,0,34,2,0,0,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'home back at his spawn point (the C++ walks by points and never sets one, ScriptedEscortAI.cpp:294)'),
(5391011,3,1,60,2,1,0,0,0,0,0,144,0,0,0,0,0,0,0,0,5391032,'walks on from point 0 to 1 (key 1 = template point 2)'),
(5391012,0,0,20,0,0,0,1,0,0,0,16,0,0,0,0,0,0,0,0,5391032,'stands at the point: idle, the path dropped, so no evade can walk him on (ScriptedEscortAI.cpp:248)'),
(5391012,0,1,34,1,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,5391032,'home on the spot: a fight here ends with him back at the point (ScriptedEscortAI.cpp:210)'),
(5391012,1,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 1 of 15, counted only while he has no victim (over with the escort)'),
(5391012,2,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 2 of 15, counted only while he has no victim (over with the escort)'),
(5391012,3,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 3 of 15, counted only while he has no victim (over with the escort)'),
(5391012,4,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 4 of 15, counted only while he has no victim (over with the escort)'),
(5391012,5,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 5 of 15, counted only while he has no victim (over with the escort)'),
(5391012,6,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 6 of 15, counted only while he has no victim (over with the escort)'),
(5391012,7,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 7 of 15, counted only while he has no victim (over with the escort)'),
(5391012,8,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 8 of 15, counted only while he has no victim (over with the escort)'),
(5391012,9,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 9 of 15, counted only while he has no victim (over with the escort)'),
(5391012,10,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 10 of 15, counted only while he has no victim (over with the escort)'),
(5391012,11,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 11 of 15, counted only while he has no victim (over with the escort)'),
(5391012,12,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 12 of 15, counted only while he has no victim (over with the escort)'),
(5391012,13,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 13 of 15, counted only while he has no victim (over with the escort)'),
(5391012,14,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 14 of 15, counted only while he has no victim (over with the escort)'),
(5391012,15,0,0,0,0,0,0,0,0,0,144,1856,0,0,0,0,0,0,0,5391032,'emote 1856 as he leaves (swamp_of_sorrows.cpp:93-95, the C++ WaypointStart(21))'),
(5391012,15,1,34,2,0,0,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'home back at his spawn point (the C++ walks by points and never sets one, ScriptedEscortAI.cpp:294)'),
(5391012,15,2,60,2,21,0,0,0,0,0,144,0,0,0,0,0,0,0,0,5391032,'runs on from point 20 to 21 (key 21 = template point 22)'),
(5391013,0,0,4,147,2,1,0,0,0,0,0,0,0,0,0,0,0,0,0,5391032,'the quest giver flag back (ScriptedEscortAI.cpp:252-283)'),
(5391013,0,1,62,5391020,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5391032,'the escort ends in success'),
(5391013,0,2,34,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'home back at his spawn point before he goes (the core keeps it into the respawn, Creature.cpp:483)'),
(5391013,0,3,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'he disappears and comes back at his respawn (ScriptedEscortAI.cpp:275)'),
(5391014,0,0,70,1393,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'the starter and his group fail the quest (ScriptedEscortAI.cpp:168-178)'),
(5391014,0,1,4,147,2,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the quest giver flag back (ScriptedEscortAI.cpp:332-349)'),
(5391014,0,2,34,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'home back at his spawn point before he goes (the core keeps it into the respawn, Creature.cpp:483)'),
(5391014,0,3,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1000,'he disappears if alive and comes back at his respawn (ScriptedEscortAI.cpp:332-349)');
DELETE FROM `quest_start_scripts` WHERE `id` IN (1393);
INSERT INTO `quest_start_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1393,0,0,32,230121,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over when the module holds the name npc_galen_goodward: its C++ runs the escort (swamp_of_sorrows.cpp:139-153)'),
(1393,0,1,32,5391032,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over if the escort already runs (the C++ Start is refused while it escorts, ScriptedEscortAI.cpp:476)'),
(1393,0,2,4,147,2,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'no quest giver flag while he walks (ScriptedEscortAI.cpp:513)'),
(1393,0,3,22,495,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'faction 495 until he respawns (swamp_of_sorrows.cpp:148)'),
(1393,0,4,0,0,0,0,0,0,0,0,0,1854,0,0,0,0,0,0,0,0,'Galen Goodward - the accept text 1854 (swamp_of_sorrows.cpp:149)'),
(1393,0,5,61,5391020,3600,0,0,0,0,0,0,0,0,5391031,5391014,0,0,0,0,0,'the escort: one hour, ends at the last point, fails with him or the player (ScriptedEscortAI.cpp:168-178 and :307-327)'),
(1393,0,6,25,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'walks (swamp_of_sorrows.cpp:146 Start(false))'),
(1393,0,7,60,2,0,2500,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'walks the path of his entry from point 1, the first wait 2.5 s (ScriptedEscortAI.cpp:30)'),
(1393,3,8,11,29361,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5391032,'the cage opens as he leaves it (swamp_of_sorrows.cpp:79-92, the C++ WaypointStart(0))');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(230126,1025,2,100,0,0,0),
(230130,1025,1,0,0,0,0);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (5391) AND `ai_name`='';
UPDATE `quest_template` SET `StartScript`=1393 WHERE `entry` IN (1393) AND `StartScript`=0;
DELETE FROM `conditions` WHERE `condition_entry` IN (5391030,5391031,5391032,5391033);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5391030,-1,230126,999,1000,0,0),
(5391031,-2,230130,5391030,0,0,0),
(5391032,36,5391020,0,0,0,0),
(5391033,36,5391020,0,0,0,1);
DELETE FROM `creature_ai_events` WHERE `id` IN (5391001,5391002,5391003,5391004,5391005,5391006);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(5391001,5391,5391032,29,0,100,1,2,0,0,0,5391001,0,0,'Galen Goodward - point 0 reached: the cage shut, the 3 s wait'),
(5391002,5391,5391032,29,0,100,1,2,20,0,0,5391002,0,0,'Galen Goodward - point 20 reached: 1855, 2076, the group credit, run'),
(5391003,5391,5391032,29,0,100,1,2,21,0,0,5391003,0,0,'Galen Goodward - point 21 reached: the end of the path'),
(5391004,5391,5391032,4,0,100,0,0,0,0,0,5391004,0,0,'Galen Goodward - a fight starts while he escorts: 1628 or 1629'),
(5391005,5391,5391032,1,0,100,1,1000,1000,1000,1000,5391005,0,0,'Galen Goodward - every second out of combat while he escorts: help the player'),
(5391006,5391,5391033,1,0,100,1,6000,6000,6000,6000,5391006,0,0,'Galen Goodward - every 6 s out of combat while no escort runs: 7124');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (5391001,5391002,5391003,5391004,5391005,5391006);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5391001,0,0,87,0,0,0,0,29361,0,14,16,0,0,0,0,0,0,0,0,0,'the cage shut again (swamp_of_sorrows.cpp:103-106)'),
(5391001,0,1,39,5391011,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'the 3 s wait of point 0, out of combat (ScriptedEscortAI.cpp:248)'),
(5391002,0,0,35,0,0,0,0,5391020,0,23,16,0,0,0,0,0,0,0,0,0,'faces the player (swamp_of_sorrows.cpp:110)'),
(5391002,0,1,0,0,0,0,0,5391020,0,23,16,1855,0,0,0,0,0,0,0,0,'text 1855 to the player (swamp_of_sorrows.cpp:111)'),
(5391002,0,2,0,0,0,0,0,5391020,0,23,16,2076,0,0,0,0,0,0,0,0,'emote 2076 to the player (swamp_of_sorrows.cpp:112)'),
(5391002,0,3,7,1393,0,2,0,5391020,0,23,16,0,0,0,0,0,0,0,0,0,'GroupEventHappens for the starter and the group at reward distance of him (swamp_of_sorrows.cpp:113)'),
(5391002,0,4,25,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'runs from here (swamp_of_sorrows.cpp:115)'),
(5391002,0,5,39,5391012,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'the 15 s wait of point 20, out of combat (ScriptedEscortAI.cpp:248)'),
(5391003,0,0,39,5391013,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'the end of the path (ScriptedEscortAI.cpp:252-283)'),
(5391004,0,0,0,0,0,0,0,0,0,0,0,1628,1629,0,0,0,0,0,0,0,'text 1628 or 1629 to the attacker (swamp_of_sorrows.cpp:69-73)'),
(5391005,0,0,72,0,0,0,0,5391020,0,23,16,0,0,0,0,0,0,0,0,0,'attacks the player foe within 40 yd (ScriptedEscortAI.cpp:95-134, the player of the escort only)'),
(5391006,0,0,0,0,0,0,0,0,0,0,0,7124,0,0,0,0,0,0,0,0,'text 7124 while no escort runs (swamp_of_sorrows.cpp:123-128 as meant)');
DELETE FROM `creature_movement_template` WHERE (`entry`=5391 AND `point`=1) OR (`entry`=5391 AND `point`=10) OR (`entry`=5391 AND `point`=11) OR (`entry`=5391 AND `point`=12) OR (`entry`=5391 AND `point`=13) OR (`entry`=5391 AND `point`=14) OR (`entry`=5391 AND `point`=15) OR (`entry`=5391 AND `point`=16) OR (`entry`=5391 AND `point`=17) OR (`entry`=5391 AND `point`=18) OR (`entry`=5391 AND `point`=19) OR (`entry`=5391 AND `point`=2) OR (`entry`=5391 AND `point`=20) OR (`entry`=5391 AND `point`=21) OR (`entry`=5391 AND `point`=22) OR (`entry`=5391 AND `point`=3) OR (`entry`=5391 AND `point`=4) OR (`entry`=5391 AND `point`=5) OR (`entry`=5391 AND `point`=6) OR (`entry`=5391 AND `point`=7) OR (`entry`=5391 AND `point`=8) OR (`entry`=5391 AND `point`=9);
INSERT INTO `creature_movement_template` (`entry`,`point`,`position_x`,`position_y`,`position_z`,`orientation`,`waittime`,`wander_distance`,`script_id`,`path_id`) VALUES
(5391,1,-9901.1201171875,-3727.2900390625,22.110000610351562,100,3000,0,0,0),
(5391,10,-10002.2998046875,-3611.669921875,22.260000228881836,100,0,0,0,0),
(5391,11,-9999.25,-3586.330078125,21.850000381469727,100,0,0,0,0),
(5391,12,-10006.5,-3571.989990234375,21.670000076293945,100,0,0,0,0),
(5391,13,-10014.2998046875,-3545.239990234375,21.670000076293945,100,0,0,0,0),
(5391,14,-10018.900390625,-3525.030029296875,21.68000030517578,100,0,0,0,0),
(5391,15,-10030.2001953125,-3514.77001953125,21.670000076293945,100,0,0,0,0),
(5391,16,-10045.099609375,-3501.489990234375,21.670000076293945,100,0,0,0,0),
(5391,17,-10052.900390625,-3479.1298828125,21.670000076293945,100,0,0,0,0),
(5391,18,-10060.7001953125,-3460.31005859375,21.670000076293945,100,0,0,0,0),
(5391,19,-10074.7001953125,-3436.85009765625,20.969999313354492,100,0,0,0,0),
(5391,2,-9909.26953125,-3727.81005859375,23.25,100,0,0,0,0),
(5391,20,-10074.7001953125,-3436.85009765625,20.969999313354492,100,0,0,0,0),
(5391,21,-10072.900390625,-3408.919921875,20.43000030517578,100,15000,0,0,0),
(5391,22,-10108,-3406.050048828125,22.059999465942383,100,0,0,0,0),
(5391,3,-9935.25,-3729.02001953125,22.110000610351562,100,0,0,0,0),
(5391,4,-9945.830078125,-3719.340087890625,21.68000030517578,100,0,0,0,0),
(5391,5,-9963.41015625,-3710.179931640625,21.709999084472656,100,0,0,0,0),
(5391,6,-9972.75,-3690.1298828125,21.68000030517578,100,0,0,0,0),
(5391,7,-9989.7001953125,-3669.669921875,21.670000076293945,100,0,0,0,0),
(5391,8,-9989.2099609375,-3647.760009765625,23,100,0,0,0,0),
(5391,9,-9992.26953125,-3633.739990234375,21.670000076293945,100,0,0,0,0);
DELETE FROM `generic_scripts` WHERE `id` IN (5391011,5391012,5391013,5391014);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5391011,0,0,20,0,0,0,1,0,0,0,16,0,0,0,0,0,0,0,0,5391032,'stands at the point: idle, the path dropped, so no evade can walk him on (ScriptedEscortAI.cpp:248)'),
(5391011,0,1,34,1,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,5391032,'home on the spot: a fight here ends with him back at the point (ScriptedEscortAI.cpp:210)'),
(5391011,1,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 1 of 3, counted only while he has no victim (over with the escort)'),
(5391011,2,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 2 of 3, counted only while he has no victim (over with the escort)'),
(5391011,3,0,34,2,0,0,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'home back at his spawn point (the C++ walks by points and never sets one, ScriptedEscortAI.cpp:294)'),
(5391011,3,1,60,2,1,0,0,0,0,0,144,0,0,0,0,0,0,0,0,5391032,'walks on from point 0 to 1 (key 1 = template point 2)'),
(5391012,0,0,20,0,0,0,1,0,0,0,16,0,0,0,0,0,0,0,0,5391032,'stands at the point: idle, the path dropped, so no evade can walk him on (ScriptedEscortAI.cpp:248)'),
(5391012,0,1,34,1,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,5391032,'home on the spot: a fight here ends with him back at the point (ScriptedEscortAI.cpp:210)'),
(5391012,1,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 1 of 15, counted only while he has no victim (over with the escort)'),
(5391012,2,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 2 of 15, counted only while he has no victim (over with the escort)'),
(5391012,3,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 3 of 15, counted only while he has no victim (over with the escort)'),
(5391012,4,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 4 of 15, counted only while he has no victim (over with the escort)'),
(5391012,5,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 5 of 15, counted only while he has no victim (over with the escort)'),
(5391012,6,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 6 of 15, counted only while he has no victim (over with the escort)'),
(5391012,7,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 7 of 15, counted only while he has no victim (over with the escort)'),
(5391012,8,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 8 of 15, counted only while he has no victim (over with the escort)'),
(5391012,9,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 9 of 15, counted only while he has no victim (over with the escort)'),
(5391012,10,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 10 of 15, counted only while he has no victim (over with the escort)'),
(5391012,11,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 11 of 15, counted only while he has no victim (over with the escort)'),
(5391012,12,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 12 of 15, counted only while he has no victim (over with the escort)'),
(5391012,13,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 13 of 15, counted only while he has no victim (over with the escort)'),
(5391012,14,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 14 of 15, counted only while he has no victim (over with the escort)'),
(5391012,15,0,0,0,0,0,0,0,0,0,144,1856,0,0,0,0,0,0,0,5391032,'emote 1856 as he leaves (swamp_of_sorrows.cpp:93-95, the C++ WaypointStart(21))'),
(5391012,15,1,34,2,0,0,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'home back at his spawn point (the C++ walks by points and never sets one, ScriptedEscortAI.cpp:294)'),
(5391012,15,2,60,2,21,0,0,0,0,0,144,0,0,0,0,0,0,0,0,5391032,'runs on from point 20 to 21 (key 21 = template point 22)'),
(5391013,0,0,4,147,2,1,0,0,0,0,0,0,0,0,0,0,0,0,0,5391032,'the quest giver flag back (ScriptedEscortAI.cpp:252-283)'),
(5391013,0,1,62,5391020,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5391032,'the escort ends in success'),
(5391013,0,2,34,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'home back at his spawn point before he goes (the core keeps it into the respawn, Creature.cpp:483)'),
(5391013,0,3,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'he disappears and comes back at his respawn (ScriptedEscortAI.cpp:275)'),
(5391014,0,0,70,1393,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'the starter and his group fail the quest (ScriptedEscortAI.cpp:168-178)'),
(5391014,0,1,4,147,2,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the quest giver flag back (ScriptedEscortAI.cpp:332-349)'),
(5391014,0,2,34,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'home back at his spawn point before he goes (the core keeps it into the respawn, Creature.cpp:483)'),
(5391014,0,3,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1000,'he disappears if alive and comes back at his respawn (ScriptedEscortAI.cpp:332-349)');
DELETE FROM `quest_start_scripts` WHERE `id` IN (1393);
INSERT INTO `quest_start_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1393,0,0,32,230121,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over when the module holds the name npc_galen_goodward: its C++ runs the escort (swamp_of_sorrows.cpp:139-153)'),
(1393,0,1,32,5391032,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over if the escort already runs (the C++ Start is refused while it escorts, ScriptedEscortAI.cpp:476)'),
(1393,0,2,4,147,2,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'no quest giver flag while he walks (ScriptedEscortAI.cpp:513)'),
(1393,0,3,22,495,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'faction 495 until he respawns (swamp_of_sorrows.cpp:148)'),
(1393,0,4,0,0,0,0,0,0,0,0,0,1854,0,0,0,0,0,0,0,0,'Galen Goodward - the accept text 1854 (swamp_of_sorrows.cpp:149)'),
(1393,0,5,61,5391020,3600,0,0,0,0,0,0,0,0,5391031,5391014,0,0,0,0,0,'the escort: one hour, ends at the last point, fails with him or the player (ScriptedEscortAI.cpp:168-178 and :307-327)'),
(1393,0,6,25,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'walks (swamp_of_sorrows.cpp:146 Start(false))'),
(1393,0,7,60,2,0,2500,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'walks the path of his entry from point 1, the first wait 2.5 s (ScriptedEscortAI.cpp:30)'),
(1393,3,8,11,29361,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5391032,'the cage opens as he leaves it (swamp_of_sorrows.cpp:79-92, the C++ WaypointStart(0))');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(230126,1025,2,100,0,0,0),
(230130,1025,1,0,0,0,0);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (5391) AND `ai_name`='';
UPDATE `quest_template` SET `StartScript`=1393 WHERE `entry` IN (1393) AND `StartScript`=0;
DELETE FROM `conditions` WHERE `condition_entry` IN (5391030,5391031,5391032,5391033);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5391030,-1,230126,999,1000,0,0),
(5391031,-2,230130,5391030,0,0,0),
(5391032,36,5391020,0,0,0,0),
(5391033,36,5391020,0,0,0,1);
DELETE FROM `creature_ai_events` WHERE `id` IN (5391001,5391002,5391003,5391004,5391005,5391006);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(5391001,5391,5391032,29,0,100,1,2,0,0,0,5391001,0,0,'Galen Goodward - point 0 reached: the cage shut, the 3 s wait'),
(5391002,5391,5391032,29,0,100,1,2,20,0,0,5391002,0,0,'Galen Goodward - point 20 reached: 1855, 2076, the group credit, run'),
(5391003,5391,5391032,29,0,100,1,2,21,0,0,5391003,0,0,'Galen Goodward - point 21 reached: the end of the path'),
(5391004,5391,5391032,4,0,100,0,0,0,0,0,5391004,0,0,'Galen Goodward - a fight starts while he escorts: 1628 or 1629'),
(5391005,5391,5391032,1,0,100,1,1000,1000,1000,1000,5391005,0,0,'Galen Goodward - every second out of combat while he escorts: help the player'),
(5391006,5391,5391033,1,0,100,1,6000,6000,6000,6000,5391006,0,0,'Galen Goodward - every 6 s out of combat while no escort runs: 7124');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (5391001,5391002,5391003,5391004,5391005,5391006);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5391001,0,0,87,0,0,0,0,29361,0,14,16,0,0,0,0,0,0,0,0,0,'the cage shut again (swamp_of_sorrows.cpp:103-106)'),
(5391001,0,1,39,5391011,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'the 3 s wait of point 0, out of combat (ScriptedEscortAI.cpp:248)'),
(5391002,0,0,35,0,0,0,0,5391020,0,23,16,0,0,0,0,0,0,0,0,0,'faces the player (swamp_of_sorrows.cpp:110)'),
(5391002,0,1,0,0,0,0,0,5391020,0,23,16,1855,0,0,0,0,0,0,0,0,'text 1855 to the player (swamp_of_sorrows.cpp:111)'),
(5391002,0,2,0,0,0,0,0,5391020,0,23,16,2076,0,0,0,0,0,0,0,0,'emote 2076 to the player (swamp_of_sorrows.cpp:112)'),
(5391002,0,3,7,1393,0,2,0,5391020,0,23,16,0,0,0,0,0,0,0,0,0,'GroupEventHappens for the starter and the group at reward distance of him (swamp_of_sorrows.cpp:113)'),
(5391002,0,4,25,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'runs from here (swamp_of_sorrows.cpp:115)'),
(5391002,0,5,39,5391012,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'the 15 s wait of point 20, out of combat (ScriptedEscortAI.cpp:248)'),
(5391003,0,0,39,5391013,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'the end of the path (ScriptedEscortAI.cpp:252-283)'),
(5391004,0,0,0,0,0,0,0,0,0,0,0,1628,1629,0,0,0,0,0,0,0,'text 1628 or 1629 to the attacker (swamp_of_sorrows.cpp:69-73)'),
(5391005,0,0,72,0,0,0,0,5391020,0,23,16,0,0,0,0,0,0,0,0,0,'attacks the player foe within 40 yd (ScriptedEscortAI.cpp:95-134, the player of the escort only)'),
(5391006,0,0,0,0,0,0,0,0,0,0,0,7124,0,0,0,0,0,0,0,0,'text 7124 while no escort runs (swamp_of_sorrows.cpp:123-128 as meant)');
DELETE FROM `creature_movement_template` WHERE (`entry`=5391 AND `point`=1) OR (`entry`=5391 AND `point`=10) OR (`entry`=5391 AND `point`=11) OR (`entry`=5391 AND `point`=12) OR (`entry`=5391 AND `point`=13) OR (`entry`=5391 AND `point`=14) OR (`entry`=5391 AND `point`=15) OR (`entry`=5391 AND `point`=16) OR (`entry`=5391 AND `point`=17) OR (`entry`=5391 AND `point`=18) OR (`entry`=5391 AND `point`=19) OR (`entry`=5391 AND `point`=2) OR (`entry`=5391 AND `point`=20) OR (`entry`=5391 AND `point`=21) OR (`entry`=5391 AND `point`=22) OR (`entry`=5391 AND `point`=3) OR (`entry`=5391 AND `point`=4) OR (`entry`=5391 AND `point`=5) OR (`entry`=5391 AND `point`=6) OR (`entry`=5391 AND `point`=7) OR (`entry`=5391 AND `point`=8) OR (`entry`=5391 AND `point`=9);
INSERT INTO `creature_movement_template` (`entry`,`point`,`position_x`,`position_y`,`position_z`,`orientation`,`waittime`,`wander_distance`,`script_id`,`path_id`) VALUES
(5391,1,-9901.1201171875,-3727.2900390625,22.110000610351562,100,3000,0,0,0),
(5391,10,-10002.2998046875,-3611.669921875,22.260000228881836,100,0,0,0,0),
(5391,11,-9999.25,-3586.330078125,21.850000381469727,100,0,0,0,0),
(5391,12,-10006.5,-3571.989990234375,21.670000076293945,100,0,0,0,0),
(5391,13,-10014.2998046875,-3545.239990234375,21.670000076293945,100,0,0,0,0),
(5391,14,-10018.900390625,-3525.030029296875,21.68000030517578,100,0,0,0,0),
(5391,15,-10030.2001953125,-3514.77001953125,21.670000076293945,100,0,0,0,0),
(5391,16,-10045.099609375,-3501.489990234375,21.670000076293945,100,0,0,0,0),
(5391,17,-10052.900390625,-3479.1298828125,21.670000076293945,100,0,0,0,0),
(5391,18,-10060.7001953125,-3460.31005859375,21.670000076293945,100,0,0,0,0),
(5391,19,-10074.7001953125,-3436.85009765625,20.969999313354492,100,0,0,0,0),
(5391,2,-9909.26953125,-3727.81005859375,23.25,100,0,0,0,0),
(5391,20,-10074.7001953125,-3436.85009765625,20.969999313354492,100,0,0,0,0),
(5391,21,-10072.900390625,-3408.919921875,20.43000030517578,100,15000,0,0,0),
(5391,22,-10108,-3406.050048828125,22.059999465942383,100,0,0,0,0),
(5391,3,-9935.25,-3729.02001953125,22.110000610351562,100,0,0,0,0),
(5391,4,-9945.830078125,-3719.340087890625,21.68000030517578,100,0,0,0,0),
(5391,5,-9963.41015625,-3710.179931640625,21.709999084472656,100,0,0,0,0),
(5391,6,-9972.75,-3690.1298828125,21.68000030517578,100,0,0,0,0),
(5391,7,-9989.7001953125,-3669.669921875,21.670000076293945,100,0,0,0,0),
(5391,8,-9989.2099609375,-3647.760009765625,23,100,0,0,0,0),
(5391,9,-9992.26953125,-3633.739990234375,21.670000076293945,100,0,0,0,0);
DELETE FROM `generic_scripts` WHERE `id` IN (5391011,5391012,5391013,5391014);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5391011,0,0,20,0,0,0,1,0,0,0,16,0,0,0,0,0,0,0,0,5391032,'stands at the point: idle, the path dropped, so no evade can walk him on (ScriptedEscortAI.cpp:248)'),
(5391011,0,1,34,1,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,5391032,'home on the spot: a fight here ends with him back at the point (ScriptedEscortAI.cpp:210)'),
(5391011,1,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 1 of 3, counted only while he has no victim (over with the escort)'),
(5391011,2,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 2 of 3, counted only while he has no victim (over with the escort)'),
(5391011,3,0,34,2,0,0,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'home back at his spawn point (the C++ walks by points and never sets one, ScriptedEscortAI.cpp:294)'),
(5391011,3,1,60,2,1,0,0,0,0,0,144,0,0,0,0,0,0,0,0,5391032,'walks on from point 0 to 1 (key 1 = template point 2)'),
(5391012,0,0,20,0,0,0,1,0,0,0,16,0,0,0,0,0,0,0,0,5391032,'stands at the point: idle, the path dropped, so no evade can walk him on (ScriptedEscortAI.cpp:248)'),
(5391012,0,1,34,1,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,5391032,'home on the spot: a fight here ends with him back at the point (ScriptedEscortAI.cpp:210)'),
(5391012,1,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 1 of 15, counted only while he has no victim (over with the escort)'),
(5391012,2,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 2 of 15, counted only while he has no victim (over with the escort)'),
(5391012,3,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 3 of 15, counted only while he has no victim (over with the escort)'),
(5391012,4,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 4 of 15, counted only while he has no victim (over with the escort)'),
(5391012,5,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 5 of 15, counted only while he has no victim (over with the escort)'),
(5391012,6,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 6 of 15, counted only while he has no victim (over with the escort)'),
(5391012,7,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 7 of 15, counted only while he has no victim (over with the escort)'),
(5391012,8,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 8 of 15, counted only while he has no victim (over with the escort)'),
(5391012,9,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 9 of 15, counted only while he has no victim (over with the escort)'),
(5391012,10,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 10 of 15, counted only while he has no victim (over with the escort)'),
(5391012,11,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 11 of 15, counted only while he has no victim (over with the escort)'),
(5391012,12,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 12 of 15, counted only while he has no victim (over with the escort)'),
(5391012,13,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 13 of 15, counted only while he has no victim (over with the escort)'),
(5391012,14,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 14 of 15, counted only while he has no victim (over with the escort)'),
(5391012,15,0,0,0,0,0,0,0,0,0,144,1856,0,0,0,0,0,0,0,5391032,'emote 1856 as he leaves (swamp_of_sorrows.cpp:93-95, the C++ WaypointStart(21))'),
(5391012,15,1,34,2,0,0,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'home back at his spawn point (the C++ walks by points and never sets one, ScriptedEscortAI.cpp:294)'),
(5391012,15,2,60,2,21,0,0,0,0,0,144,0,0,0,0,0,0,0,0,5391032,'runs on from point 20 to 21 (key 21 = template point 22)'),
(5391013,0,0,4,147,2,1,0,0,0,0,0,0,0,0,0,0,0,0,0,5391032,'the quest giver flag back (ScriptedEscortAI.cpp:252-283)'),
(5391013,0,1,62,5391020,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5391032,'the escort ends in success'),
(5391013,0,2,34,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'home back at his spawn point before he goes (the core keeps it into the respawn, Creature.cpp:483)'),
(5391013,0,3,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'he disappears and comes back at his respawn (ScriptedEscortAI.cpp:275)'),
(5391014,0,0,70,1393,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'the starter and his group fail the quest (ScriptedEscortAI.cpp:168-178)'),
(5391014,0,1,4,147,2,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the quest giver flag back (ScriptedEscortAI.cpp:332-349)'),
(5391014,0,2,34,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'home back at his spawn point before he goes (the core keeps it into the respawn, Creature.cpp:483)'),
(5391014,0,3,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1000,'he disappears if alive and comes back at his respawn (ScriptedEscortAI.cpp:332-349)');
DELETE FROM `quest_start_scripts` WHERE `id` IN (1393);
INSERT INTO `quest_start_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1393,0,0,32,230121,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over when the module holds the name npc_galen_goodward: its C++ runs the escort (swamp_of_sorrows.cpp:139-153)'),
(1393,0,1,32,5391032,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over if the escort already runs (the C++ Start is refused while it escorts, ScriptedEscortAI.cpp:476)'),
(1393,0,2,4,147,2,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'no quest giver flag while he walks (ScriptedEscortAI.cpp:513)'),
(1393,0,3,22,495,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'faction 495 until he respawns (swamp_of_sorrows.cpp:148)'),
(1393,0,4,0,0,0,0,0,0,0,0,0,1854,0,0,0,0,0,0,0,0,'Galen Goodward - the accept text 1854 (swamp_of_sorrows.cpp:149)'),
(1393,0,5,61,5391020,3600,0,0,0,0,0,0,0,0,5391031,5391014,0,0,0,0,0,'the escort: one hour, ends at the last point, fails with him or the player (ScriptedEscortAI.cpp:168-178 and :307-327)'),
(1393,0,6,25,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'walks (swamp_of_sorrows.cpp:146 Start(false))'),
(1393,0,7,60,2,0,2500,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'walks the path of his entry from point 1, the first wait 2.5 s (ScriptedEscortAI.cpp:30)'),
(1393,3,8,11,29361,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5391032,'the cage opens as he leaves it (swamp_of_sorrows.cpp:79-92, the C++ WaypointStart(0))');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(230126,1025,2,100,0,0,0),
(230130,1025,1,0,0,0,0);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (5391) AND `ai_name`='';
UPDATE `quest_template` SET `StartScript`=1393 WHERE `entry` IN (1393) AND `StartScript`=0;
DELETE FROM `conditions` WHERE `condition_entry` IN (5391030,5391031,5391032,5391033);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5391030,-1,230126,999,1000,0,0),
(5391031,-2,230130,5391030,0,0,0),
(5391032,36,5391020,0,0,0,0),
(5391033,36,5391020,0,0,0,1);
DELETE FROM `creature_ai_events` WHERE `id` IN (5391001,5391002,5391003,5391004,5391005,5391006);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(5391001,5391,5391032,29,0,100,1,2,0,0,0,5391001,0,0,'Galen Goodward - point 0 reached: the cage shut, the 3 s wait'),
(5391002,5391,5391032,29,0,100,1,2,20,0,0,5391002,0,0,'Galen Goodward - point 20 reached: 1855, 2076, the group credit, run'),
(5391003,5391,5391032,29,0,100,1,2,21,0,0,5391003,0,0,'Galen Goodward - point 21 reached: the end of the path'),
(5391004,5391,5391032,4,0,100,0,0,0,0,0,5391004,0,0,'Galen Goodward - a fight starts while he escorts: 1628 or 1629'),
(5391005,5391,5391032,1,0,100,1,1000,1000,1000,1000,5391005,0,0,'Galen Goodward - every second out of combat while he escorts: help the player'),
(5391006,5391,5391033,1,0,100,1,6000,6000,6000,6000,5391006,0,0,'Galen Goodward - every 6 s out of combat while no escort runs: 7124');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (5391001,5391002,5391003,5391004,5391005,5391006);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5391001,0,0,87,0,0,0,0,29361,0,14,16,0,0,0,0,0,0,0,0,0,'the cage shut again (swamp_of_sorrows.cpp:103-106)'),
(5391001,0,1,39,5391011,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'the 3 s wait of point 0, out of combat (ScriptedEscortAI.cpp:248)'),
(5391002,0,0,35,0,0,0,0,5391020,0,23,16,0,0,0,0,0,0,0,0,0,'faces the player (swamp_of_sorrows.cpp:110)'),
(5391002,0,1,0,0,0,0,0,5391020,0,23,16,1855,0,0,0,0,0,0,0,0,'text 1855 to the player (swamp_of_sorrows.cpp:111)'),
(5391002,0,2,0,0,0,0,0,5391020,0,23,16,2076,0,0,0,0,0,0,0,0,'emote 2076 to the player (swamp_of_sorrows.cpp:112)'),
(5391002,0,3,7,1393,0,2,0,5391020,0,23,16,0,0,0,0,0,0,0,0,0,'GroupEventHappens for the starter and the group at reward distance of him (swamp_of_sorrows.cpp:113)'),
(5391002,0,4,25,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'runs from here (swamp_of_sorrows.cpp:115)'),
(5391002,0,5,39,5391012,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'the 15 s wait of point 20, out of combat (ScriptedEscortAI.cpp:248)'),
(5391003,0,0,39,5391013,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'the end of the path (ScriptedEscortAI.cpp:252-283)'),
(5391004,0,0,0,0,0,0,0,0,0,0,0,1628,1629,0,0,0,0,0,0,0,'text 1628 or 1629 to the attacker (swamp_of_sorrows.cpp:69-73)'),
(5391005,0,0,72,0,0,0,0,5391020,0,23,16,0,0,0,0,0,0,0,0,0,'attacks the player foe within 40 yd (ScriptedEscortAI.cpp:95-134, the player of the escort only)'),
(5391006,0,0,0,0,0,0,0,0,0,0,0,7124,0,0,0,0,0,0,0,0,'text 7124 while no escort runs (swamp_of_sorrows.cpp:123-128 as meant)');
DELETE FROM `creature_movement_template` WHERE (`entry`=5391 AND `point`=1) OR (`entry`=5391 AND `point`=10) OR (`entry`=5391 AND `point`=11) OR (`entry`=5391 AND `point`=12) OR (`entry`=5391 AND `point`=13) OR (`entry`=5391 AND `point`=14) OR (`entry`=5391 AND `point`=15) OR (`entry`=5391 AND `point`=16) OR (`entry`=5391 AND `point`=17) OR (`entry`=5391 AND `point`=18) OR (`entry`=5391 AND `point`=19) OR (`entry`=5391 AND `point`=2) OR (`entry`=5391 AND `point`=20) OR (`entry`=5391 AND `point`=21) OR (`entry`=5391 AND `point`=22) OR (`entry`=5391 AND `point`=3) OR (`entry`=5391 AND `point`=4) OR (`entry`=5391 AND `point`=5) OR (`entry`=5391 AND `point`=6) OR (`entry`=5391 AND `point`=7) OR (`entry`=5391 AND `point`=8) OR (`entry`=5391 AND `point`=9);
INSERT INTO `creature_movement_template` (`entry`,`point`,`position_x`,`position_y`,`position_z`,`orientation`,`waittime`,`wander_distance`,`script_id`,`path_id`) VALUES
(5391,1,-9901.1201171875,-3727.2900390625,22.110000610351562,100,3000,0,0,0),
(5391,10,-10002.2998046875,-3611.669921875,22.260000228881836,100,0,0,0,0),
(5391,11,-9999.25,-3586.330078125,21.850000381469727,100,0,0,0,0),
(5391,12,-10006.5,-3571.989990234375,21.670000076293945,100,0,0,0,0),
(5391,13,-10014.2998046875,-3545.239990234375,21.670000076293945,100,0,0,0,0),
(5391,14,-10018.900390625,-3525.030029296875,21.68000030517578,100,0,0,0,0),
(5391,15,-10030.2001953125,-3514.77001953125,21.670000076293945,100,0,0,0,0),
(5391,16,-10045.099609375,-3501.489990234375,21.670000076293945,100,0,0,0,0),
(5391,17,-10052.900390625,-3479.1298828125,21.670000076293945,100,0,0,0,0),
(5391,18,-10060.7001953125,-3460.31005859375,21.670000076293945,100,0,0,0,0),
(5391,19,-10074.7001953125,-3436.85009765625,20.969999313354492,100,0,0,0,0),
(5391,2,-9909.26953125,-3727.81005859375,23.25,100,0,0,0,0),
(5391,20,-10074.7001953125,-3436.85009765625,20.969999313354492,100,0,0,0,0),
(5391,21,-10072.900390625,-3408.919921875,20.43000030517578,100,15000,0,0,0),
(5391,22,-10108,-3406.050048828125,22.059999465942383,100,0,0,0,0),
(5391,3,-9935.25,-3729.02001953125,22.110000610351562,100,0,0,0,0),
(5391,4,-9945.830078125,-3719.340087890625,21.68000030517578,100,0,0,0,0),
(5391,5,-9963.41015625,-3710.179931640625,21.709999084472656,100,0,0,0,0),
(5391,6,-9972.75,-3690.1298828125,21.68000030517578,100,0,0,0,0),
(5391,7,-9989.7001953125,-3669.669921875,21.670000076293945,100,0,0,0,0),
(5391,8,-9989.2099609375,-3647.760009765625,23,100,0,0,0,0),
(5391,9,-9992.26953125,-3633.739990234375,21.670000076293945,100,0,0,0,0);
DELETE FROM `generic_scripts` WHERE `id` IN (5391011,5391012,5391013,5391014);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5391011,0,0,20,0,0,0,1,0,0,0,16,0,0,0,0,0,0,0,0,5391032,'stands at the point: idle, the path dropped, so no evade can walk him on (ScriptedEscortAI.cpp:248)'),
(5391011,0,1,34,1,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,5391032,'home on the spot: a fight here ends with him back at the point (ScriptedEscortAI.cpp:210)'),
(5391011,1,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 1 of 3, counted only while he has no victim (over with the escort)'),
(5391011,2,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 2 of 3, counted only while he has no victim (over with the escort)'),
(5391011,3,0,34,2,0,0,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'home back at his spawn point (the C++ walks by points and never sets one, ScriptedEscortAI.cpp:294)'),
(5391011,3,1,60,2,1,0,0,0,0,0,144,0,0,0,0,0,0,0,0,5391032,'walks on from point 0 to 1 (key 1 = template point 2)'),
(5391012,0,0,20,0,0,0,1,0,0,0,16,0,0,0,0,0,0,0,0,5391032,'stands at the point: idle, the path dropped, so no evade can walk him on (ScriptedEscortAI.cpp:248)'),
(5391012,0,1,34,1,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,5391032,'home on the spot: a fight here ends with him back at the point (ScriptedEscortAI.cpp:210)'),
(5391012,1,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 1 of 15, counted only while he has no victim (over with the escort)'),
(5391012,2,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 2 of 15, counted only while he has no victim (over with the escort)'),
(5391012,3,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 3 of 15, counted only while he has no victim (over with the escort)'),
(5391012,4,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 4 of 15, counted only while he has no victim (over with the escort)'),
(5391012,5,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 5 of 15, counted only while he has no victim (over with the escort)'),
(5391012,6,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 6 of 15, counted only while he has no victim (over with the escort)'),
(5391012,7,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 7 of 15, counted only while he has no victim (over with the escort)'),
(5391012,8,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 8 of 15, counted only while he has no victim (over with the escort)'),
(5391012,9,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 9 of 15, counted only while he has no victim (over with the escort)'),
(5391012,10,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 10 of 15, counted only while he has no victim (over with the escort)'),
(5391012,11,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 11 of 15, counted only while he has no victim (over with the escort)'),
(5391012,12,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 12 of 15, counted only while he has no victim (over with the escort)'),
(5391012,13,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 13 of 15, counted only while he has no victim (over with the escort)'),
(5391012,14,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 14 of 15, counted only while he has no victim (over with the escort)'),
(5391012,15,0,0,0,0,0,0,0,0,0,144,1856,0,0,0,0,0,0,0,5391032,'emote 1856 as he leaves (swamp_of_sorrows.cpp:93-95, the C++ WaypointStart(21))'),
(5391012,15,1,34,2,0,0,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'home back at his spawn point (the C++ walks by points and never sets one, ScriptedEscortAI.cpp:294)'),
(5391012,15,2,60,2,21,0,0,0,0,0,144,0,0,0,0,0,0,0,0,5391032,'runs on from point 20 to 21 (key 21 = template point 22)'),
(5391013,0,0,4,147,2,1,0,0,0,0,0,0,0,0,0,0,0,0,0,5391032,'the quest giver flag back (ScriptedEscortAI.cpp:252-283)'),
(5391013,0,1,62,5391020,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5391032,'the escort ends in success'),
(5391013,0,2,34,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'home back at his spawn point before he goes (the core keeps it into the respawn, Creature.cpp:483)'),
(5391013,0,3,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'he disappears and comes back at his respawn (ScriptedEscortAI.cpp:275)'),
(5391014,0,0,70,1393,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'the starter and his group fail the quest (ScriptedEscortAI.cpp:168-178)'),
(5391014,0,1,4,147,2,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the quest giver flag back (ScriptedEscortAI.cpp:332-349)'),
(5391014,0,2,34,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'home back at his spawn point before he goes (the core keeps it into the respawn, Creature.cpp:483)'),
(5391014,0,3,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1000,'he disappears if alive and comes back at his respawn (ScriptedEscortAI.cpp:332-349)');
DELETE FROM `quest_start_scripts` WHERE `id` IN (1393);
INSERT INTO `quest_start_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1393,0,0,32,230121,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over when the module holds the name npc_galen_goodward: its C++ runs the escort (swamp_of_sorrows.cpp:139-153)'),
(1393,0,1,32,5391032,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over if the escort already runs (the C++ Start is refused while it escorts, ScriptedEscortAI.cpp:476)'),
(1393,0,2,4,147,2,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'no quest giver flag while he walks (ScriptedEscortAI.cpp:513)'),
(1393,0,3,22,495,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'faction 495 until he respawns (swamp_of_sorrows.cpp:148)'),
(1393,0,4,0,0,0,0,0,0,0,0,0,1854,0,0,0,0,0,0,0,0,'Galen Goodward - the accept text 1854 (swamp_of_sorrows.cpp:149)'),
(1393,0,5,61,5391020,3600,0,0,0,0,0,0,0,0,5391031,5391014,0,0,0,0,0,'the escort: one hour, ends at the last point, fails with him or the player (ScriptedEscortAI.cpp:168-178 and :307-327)'),
(1393,0,6,25,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'walks (swamp_of_sorrows.cpp:146 Start(false))'),
(1393,0,7,60,2,0,2500,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'walks the path of his entry from point 1, the first wait 2.5 s (ScriptedEscortAI.cpp:30)'),
(1393,3,8,11,29361,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5391032,'the cage opens as he leaves it (swamp_of_sorrows.cpp:79-92, the C++ WaypointStart(0))');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(230126,1025,2,100,0,0,0),
(230130,1025,1,0,0,0,0);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (5391) AND `ai_name`='';
UPDATE `quest_template` SET `StartScript`=1393 WHERE `entry` IN (1393) AND `StartScript`=0;
DELETE FROM `conditions` WHERE `condition_entry` IN (5391030,5391031,5391032,5391033);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5391030,-1,230126,999,1000,0,0),
(5391031,-2,230130,5391030,0,0,0),
(5391032,36,5391020,0,0,0,0),
(5391033,36,5391020,0,0,0,1);
DELETE FROM `creature_ai_events` WHERE `id` IN (5391001,5391002,5391003,5391004,5391005,5391006);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(5391001,5391,5391032,29,0,100,1,2,0,0,0,5391001,0,0,'Galen Goodward - point 0 reached: the cage shut, the 3 s wait'),
(5391002,5391,5391032,29,0,100,1,2,20,0,0,5391002,0,0,'Galen Goodward - point 20 reached: 1855, 2076, the group credit, run'),
(5391003,5391,5391032,29,0,100,1,2,21,0,0,5391003,0,0,'Galen Goodward - point 21 reached: the end of the path'),
(5391004,5391,5391032,4,0,100,0,0,0,0,0,5391004,0,0,'Galen Goodward - a fight starts while he escorts: 1628 or 1629'),
(5391005,5391,5391032,1,0,100,1,1000,1000,1000,1000,5391005,0,0,'Galen Goodward - every second out of combat while he escorts: help the player'),
(5391006,5391,5391033,1,0,100,1,6000,6000,6000,6000,5391006,0,0,'Galen Goodward - every 6 s out of combat while no escort runs: 7124');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (5391001,5391002,5391003,5391004,5391005,5391006);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5391001,0,0,87,0,0,0,0,29361,0,14,16,0,0,0,0,0,0,0,0,0,'the cage shut again (swamp_of_sorrows.cpp:103-106)'),
(5391001,0,1,39,5391011,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'the 3 s wait of point 0, out of combat (ScriptedEscortAI.cpp:248)'),
(5391002,0,0,35,0,0,0,0,5391020,0,23,16,0,0,0,0,0,0,0,0,0,'faces the player (swamp_of_sorrows.cpp:110)'),
(5391002,0,1,0,0,0,0,0,5391020,0,23,16,1855,0,0,0,0,0,0,0,0,'text 1855 to the player (swamp_of_sorrows.cpp:111)'),
(5391002,0,2,0,0,0,0,0,5391020,0,23,16,2076,0,0,0,0,0,0,0,0,'emote 2076 to the player (swamp_of_sorrows.cpp:112)'),
(5391002,0,3,7,1393,0,2,0,5391020,0,23,16,0,0,0,0,0,0,0,0,0,'GroupEventHappens for the starter and the group at reward distance of him (swamp_of_sorrows.cpp:113)'),
(5391002,0,4,25,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'runs from here (swamp_of_sorrows.cpp:115)'),
(5391002,0,5,39,5391012,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'the 15 s wait of point 20, out of combat (ScriptedEscortAI.cpp:248)'),
(5391003,0,0,39,5391013,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'the end of the path (ScriptedEscortAI.cpp:252-283)'),
(5391004,0,0,0,0,0,0,0,0,0,0,0,1628,1629,0,0,0,0,0,0,0,'text 1628 or 1629 to the attacker (swamp_of_sorrows.cpp:69-73)'),
(5391005,0,0,72,0,0,0,0,5391020,0,23,16,0,0,0,0,0,0,0,0,0,'attacks the player foe within 40 yd (ScriptedEscortAI.cpp:95-134, the player of the escort only)'),
(5391006,0,0,0,0,0,0,0,0,0,0,0,7124,0,0,0,0,0,0,0,0,'text 7124 while no escort runs (swamp_of_sorrows.cpp:123-128 as meant)');
DELETE FROM `creature_movement_template` WHERE (`entry`=5391 AND `point`=1) OR (`entry`=5391 AND `point`=10) OR (`entry`=5391 AND `point`=11) OR (`entry`=5391 AND `point`=12) OR (`entry`=5391 AND `point`=13) OR (`entry`=5391 AND `point`=14) OR (`entry`=5391 AND `point`=15) OR (`entry`=5391 AND `point`=16) OR (`entry`=5391 AND `point`=17) OR (`entry`=5391 AND `point`=18) OR (`entry`=5391 AND `point`=19) OR (`entry`=5391 AND `point`=2) OR (`entry`=5391 AND `point`=20) OR (`entry`=5391 AND `point`=21) OR (`entry`=5391 AND `point`=22) OR (`entry`=5391 AND `point`=3) OR (`entry`=5391 AND `point`=4) OR (`entry`=5391 AND `point`=5) OR (`entry`=5391 AND `point`=6) OR (`entry`=5391 AND `point`=7) OR (`entry`=5391 AND `point`=8) OR (`entry`=5391 AND `point`=9);
INSERT INTO `creature_movement_template` (`entry`,`point`,`position_x`,`position_y`,`position_z`,`orientation`,`waittime`,`wander_distance`,`script_id`,`path_id`) VALUES
(5391,1,-9901.1201171875,-3727.2900390625,22.110000610351562,100,3000,0,0,0),
(5391,10,-10002.2998046875,-3611.669921875,22.260000228881836,100,0,0,0,0),
(5391,11,-9999.25,-3586.330078125,21.850000381469727,100,0,0,0,0),
(5391,12,-10006.5,-3571.989990234375,21.670000076293945,100,0,0,0,0),
(5391,13,-10014.2998046875,-3545.239990234375,21.670000076293945,100,0,0,0,0),
(5391,14,-10018.900390625,-3525.030029296875,21.68000030517578,100,0,0,0,0),
(5391,15,-10030.2001953125,-3514.77001953125,21.670000076293945,100,0,0,0,0),
(5391,16,-10045.099609375,-3501.489990234375,21.670000076293945,100,0,0,0,0),
(5391,17,-10052.900390625,-3479.1298828125,21.670000076293945,100,0,0,0,0),
(5391,18,-10060.7001953125,-3460.31005859375,21.670000076293945,100,0,0,0,0),
(5391,19,-10074.7001953125,-3436.85009765625,20.969999313354492,100,0,0,0,0),
(5391,2,-9909.26953125,-3727.81005859375,23.25,100,0,0,0,0),
(5391,20,-10074.7001953125,-3436.85009765625,20.969999313354492,100,0,0,0,0),
(5391,21,-10072.900390625,-3408.919921875,20.43000030517578,100,15000,0,0,0),
(5391,22,-10108,-3406.050048828125,22.059999465942383,100,0,0,0,0),
(5391,3,-9935.25,-3729.02001953125,22.110000610351562,100,0,0,0,0),
(5391,4,-9945.830078125,-3719.340087890625,21.68000030517578,100,0,0,0,0),
(5391,5,-9963.41015625,-3710.179931640625,21.709999084472656,100,0,0,0,0),
(5391,6,-9972.75,-3690.1298828125,21.68000030517578,100,0,0,0,0),
(5391,7,-9989.7001953125,-3669.669921875,21.670000076293945,100,0,0,0,0),
(5391,8,-9989.2099609375,-3647.760009765625,23,100,0,0,0,0),
(5391,9,-9992.26953125,-3633.739990234375,21.670000076293945,100,0,0,0,0);
DELETE FROM `generic_scripts` WHERE `id` IN (5391011,5391012,5391013,5391014);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5391011,0,0,20,0,0,0,1,0,0,0,16,0,0,0,0,0,0,0,0,5391032,'stands at the point: idle, the path dropped, so no evade can walk him on (ScriptedEscortAI.cpp:248)'),
(5391011,0,1,34,1,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,5391032,'home on the spot: a fight here ends with him back at the point (ScriptedEscortAI.cpp:210)'),
(5391011,1,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 1 of 3, counted only while he has no victim (over with the escort)'),
(5391011,2,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 2 of 3, counted only while he has no victim (over with the escort)'),
(5391011,3,0,34,2,0,0,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'home back at his spawn point (the C++ walks by points and never sets one, ScriptedEscortAI.cpp:294)'),
(5391011,3,1,60,2,1,0,0,0,0,0,144,0,0,0,0,0,0,0,0,5391032,'walks on from point 0 to 1 (key 1 = template point 2)'),
(5391012,0,0,20,0,0,0,1,0,0,0,16,0,0,0,0,0,0,0,0,5391032,'stands at the point: idle, the path dropped, so no evade can walk him on (ScriptedEscortAI.cpp:248)'),
(5391012,0,1,34,1,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,5391032,'home on the spot: a fight here ends with him back at the point (ScriptedEscortAI.cpp:210)'),
(5391012,1,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 1 of 15, counted only while he has no victim (over with the escort)'),
(5391012,2,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 2 of 15, counted only while he has no victim (over with the escort)'),
(5391012,3,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 3 of 15, counted only while he has no victim (over with the escort)'),
(5391012,4,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 4 of 15, counted only while he has no victim (over with the escort)'),
(5391012,5,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 5 of 15, counted only while he has no victim (over with the escort)'),
(5391012,6,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 6 of 15, counted only while he has no victim (over with the escort)'),
(5391012,7,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 7 of 15, counted only while he has no victim (over with the escort)'),
(5391012,8,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 8 of 15, counted only while he has no victim (over with the escort)'),
(5391012,9,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 9 of 15, counted only while he has no victim (over with the escort)'),
(5391012,10,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 10 of 15, counted only while he has no victim (over with the escort)'),
(5391012,11,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 11 of 15, counted only while he has no victim (over with the escort)'),
(5391012,12,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 12 of 15, counted only while he has no victim (over with the escort)'),
(5391012,13,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 13 of 15, counted only while he has no victim (over with the escort)'),
(5391012,14,0,32,5391032,0,1,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'second 14 of 15, counted only while he has no victim (over with the escort)'),
(5391012,15,0,0,0,0,0,0,0,0,0,144,1856,0,0,0,0,0,0,0,5391032,'emote 1856 as he leaves (swamp_of_sorrows.cpp:93-95, the C++ WaypointStart(21))'),
(5391012,15,1,34,2,0,0,0,0,0,0,144,0,0,0,0,0,0,0,0,0,'home back at his spawn point (the C++ walks by points and never sets one, ScriptedEscortAI.cpp:294)'),
(5391012,15,2,60,2,21,0,0,0,0,0,144,0,0,0,0,0,0,0,0,5391032,'runs on from point 20 to 21 (key 21 = template point 22)'),
(5391013,0,0,4,147,2,1,0,0,0,0,0,0,0,0,0,0,0,0,0,5391032,'the quest giver flag back (ScriptedEscortAI.cpp:252-283)'),
(5391013,0,1,62,5391020,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5391032,'the escort ends in success'),
(5391013,0,2,34,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'home back at his spawn point before he goes (the core keeps it into the respawn, Creature.cpp:483)'),
(5391013,0,3,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'he disappears and comes back at his respawn (ScriptedEscortAI.cpp:275)'),
(5391014,0,0,70,1393,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'the starter and his group fail the quest (ScriptedEscortAI.cpp:168-178)'),
(5391014,0,1,4,147,2,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the quest giver flag back (ScriptedEscortAI.cpp:332-349)'),
(5391014,0,2,34,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'home back at his spawn point before he goes (the core keeps it into the respawn, Creature.cpp:483)'),
(5391014,0,3,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1000,'he disappears if alive and comes back at his respawn (ScriptedEscortAI.cpp:332-349)');
DELETE FROM `quest_start_scripts` WHERE `id` IN (1393);
INSERT INTO `quest_start_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1393,0,0,32,230121,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over when the module holds the name npc_galen_goodward: its C++ runs the escort (swamp_of_sorrows.cpp:139-153)'),
(1393,0,1,32,5391032,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over if the escort already runs (the C++ Start is refused while it escorts, ScriptedEscortAI.cpp:476)'),
(1393,0,2,4,147,2,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'no quest giver flag while he walks (ScriptedEscortAI.cpp:513)'),
(1393,0,3,22,495,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'faction 495 until he respawns (swamp_of_sorrows.cpp:148)'),
(1393,0,4,0,0,0,0,0,0,0,0,0,1854,0,0,0,0,0,0,0,0,'Galen Goodward - the accept text 1854 (swamp_of_sorrows.cpp:149)'),
(1393,0,5,61,5391020,3600,0,0,0,0,0,0,0,0,5391031,5391014,0,0,0,0,0,'the escort: one hour, ends at the last point, fails with him or the player (ScriptedEscortAI.cpp:168-178 and :307-327)'),
(1393,0,6,25,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'walks (swamp_of_sorrows.cpp:146 Start(false))'),
(1393,0,7,60,2,0,2500,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'walks the path of his entry from point 1, the first wait 2.5 s (ScriptedEscortAI.cpp:30)'),
(1393,3,8,11,29361,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5391032,'the cage opens as he leaves it (swamp_of_sorrows.cpp:79-92, the C++ WaypointStart(0))');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(230126,1025,2,100,0,0,0),
(230130,1025,1,0,0,0,0);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (5391) AND `ai_name`='';
UPDATE `quest_template` SET `StartScript`=1393 WHERE `entry` IN (1393) AND `StartScript`=0;
