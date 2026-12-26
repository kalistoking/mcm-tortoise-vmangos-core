-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
UPDATE `gameobject_template` SET `data3`=5500080 WHERE `entry`=2020225;
UPDATE `gameobject_template` SET `data3`=5500080 WHERE `entry`=2020226;
UPDATE `gameobject_template` SET `data3`=5500080 WHERE `entry`=2020227;
UPDATE `gameobject_template` SET `data3`=5500080 WHERE `entry`=2020228;
DELETE FROM `broadcast_text` WHERE `entry` IN (5500042,5500043,5500044,5500045,5500046,5500047,5500048,5500049,5500050,5500051,5500052);
INSERT INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
(5500042,'I\'m Thirsty.','',0,0,0,0,0,0,0,0,0),
(5500043,'Torta must be so worried.','',0,0,0,0,0,0,0,0,0),
(5500044,'Torta, my love! I have returned at long last.','',0,0,0,0,0,0,0,0,0),
(5500045,'You have any idea how long I\'ve been waiting here? And where\'s dinner? All that time gone and nothing to show for it?','',0,0,0,0,0,0,0,0,0),
(5500046,'My dearest Torta. I have been gone for so long. Finally we are reunited. At long last our love can blossom again.','',0,0,0,0,0,0,0,0,0),
(5500047,'Enough with the rambling. I am starving! Now, get your dusty shell into that ocean and bring momma some grub.','',0,0,0,0,0,0,0,0,0),
(5500048,'Yes Torta. Whatever your heart desires...','',0,0,0,0,0,0,0,0,0),
(5500049,'And try not to get lost this time...','',0,0,0,0,0,0,0,0,0),
(5500050,'Who dares awaken Aquementas?','',1,0,0,0,0,0,0,0,0),
(5500051,'Blood and souls for Hakkar! HAHAHAH!','',1,0,0,0,0,0,0,0,0),
(5500052,'It is true. The wheels of doom now turn, inevitably, toward the true return of Hakkar!','',0,0,0,0,0,0,0,0,0);
DELETE FROM `conditions` WHERE `condition_entry` IN (5500004,5500005,5500006,5500007,5500008,5500009,5500010,5500011,5500012,5500013,5500014,5500015,5500016,5500017,5500018,5500019,5500020,5500021,5500022,5500023,5500024,5500025,5500026,5500027,5500028,5500029,5500030,5500031,5500032,5500033,5500034,5500035,5500036,5500037,5500038,5500039,5500040,5500041,5500042,5500043,5500044,5500094,5500095,5500096,5500097,5500098,5500099);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5500004,1071,0,1560,0,0,2),
(5500005,9,1560,1,0,0,1),
(5500006,-1,5500004,5500005,0,0,0),
(5500007,-2,3568035,4900019,5500006,0,0),
(5500008,-1,5500003,5500007,0,0,0),
(5500009,1071,0,1560,1,0,2),
(5500010,1071,0,1561,0,0,2),
(5500011,1071,2,1560,0,0,2),
(5500012,20,6015,200,0,0,3),
(5500013,-2,5500011,5500012,0,0,0),
(5500014,1071,1,15601,0,0,0),
(5500015,1071,1,15602,0,0,0),
(5500016,1071,1,15603,0,0,0),
(5500017,1071,1,15604,0,0,0),
(5500018,1071,1,15605,0,0,0),
(5500019,1071,1,15606,0,0,0),
(5500020,1016,6015,0,0,0,2),
(5500021,-1,5500020,5500004,5500003,0,0),
(5500022,9,1560,1,0,0,0),
(5500023,-1,5500022,116,0,0,0),
(5500024,36,5500090,0,0,0,0),
(5500025,1016,5955,0,0,0,0),
(5500026,-1,5500004,5500003,0,0,0),
(5500027,-1,5500010,5500003,0,0,0),
(5500028,1071,0,9453,0,0,2),
(5500029,2,11169,1,0,0,0),
(5500030,2,11172,11,0,0,0),
(5500031,2,11173,1,0,0,0),
(5500032,23,11522,1,0,0,1),
(5500033,-1,5500029,5500030,5500031,5500032,0),
(5500034,-1,11000085,5500033,0,0,0),
(5500035,1071,0,142189,0,0,3),
(5500036,9,2882,1,0,0,0),
(5500037,1071,0,8579,0,0,2),
(5500038,9,41762,1,0,0,0),
(5500039,9,41764,1,0,0,0),
(5500040,2,41995,1,0,0,0),
(5500041,-1,5500040,5500039,0,0,0),
(5500042,9,41762,0,0,0,0),
(5500043,9,41764,0,0,0,0),
(5500044,-1,5500040,5500043,0,0,0),
(5500094,1025,12,100,0,0,0),
(5500095,-2,3568035,5500094,5500006,0,0),
(5500096,-1,5500003,5500095,0,0,0),
(5500097,1025,0,50000,0,0,0),
(5500098,-1,5500003,5500097,0,0,0),
(5500099,-1,5500024,5500003,0,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (5500053,5500054,5500055,5500056,5500057,5500058,5500059,5500060,5500061,5500062,5500063,5500064,5500065,5500066,5500067,5500068,5500069,5500070);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(5500053,5955,0,11,0,100,1,0,0,0,0,5500053,0,0,'Tooga - spawned: no follow'),
(5500054,5955,0,38,0,100,129,0,0,300,300,5500054,0,0,'Tooga - every 300 ms while following: the lost check'),
(5500055,5955,5500009,6,0,100,0,0,0,0,0,5500055,0,0,'Tooga - died while following: 1560 failed'),
(5500056,5955,0,7,0,100,1024,0,0,0,0,5500056,0,0,'Tooga - each evade: back to the leader, Reset()'),
(5500057,5955,5500026,38,0,100,129,0,0,5000,5000,5500057,0,0,'Tooga - every 5 s while following, no victim: urand(0,50)'),
(5500058,5955,5500027,38,0,100,129,0,0,5000,5000,5500058,0,0,'Tooga - every 5 s in the post-event, no victim'),
(5500059,5955,5500021,10,0,100,1,256,5,1000,1000,5500059,0,0,'Tooga - Torta within 5 yd while following, no victim'),
(5500060,5955,5500010,29,0,100,1,9,1,0,0,5500060,0,0,'Tooga - at the water: complete'),
(5500061,9453,0,11,0,100,1,0,0,0,0,5500061,0,0,'Aquementas - spawned: friendly 10 s'),
(5500062,9453,0,7,0,100,1024,0,0,0,0,5500062,0,0,'Aquementas - each evade: friendly 10 s'),
(5500063,9453,0,38,0,100,128,0,0,0,0,5500063,0,0,'Aquementas - 10 s after the spawn or evade: hostile'),
(5500064,9453,0,4,0,100,0,0,0,0,0,5500064,0,0,'Aquementas - aggro yell'),
(5500065,9453,5500028,0,0,100,129,0,0,5000,5000,5500065,0,0,'Aquementas - hostile in combat, every 5 s: the totem'),
(5500066,9453,0,0,0,100,129,1000,1000,15000,15000,5500066,0,0,'Aquementas - Frost Shock 1 s in, then every 15 s'),
(5500067,9453,0,0,0,100,129,5000,5000,15000,15000,5500067,0,0,'Aquementas - Aqua Jet 5 s in, then every 15 s'),
(5500068,8579,0,11,0,100,1,0,0,0,0,5500068,0,0,'Yeh\'kinya - spawned: Reset()'),
(5500069,8579,0,7,0,100,1024,0,0,0,0,5500069,0,0,'Yeh\'kinya - each evade: Reset()'),
(5500070,8579,5500037,38,0,100,129,0,0,15000,15000,5500070,0,0,'Yeh\'kinya - the yell, then every 15 s');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (5500053,5500054,5500055,5500056,5500057,5500058,5500059,5500060,5500061,5500062,5500063,5500064,5500065,5500066,5500067,5500068,5500069,5500070);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5500053,0,0,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'idle'),
(5500053,0,1,114,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,''),
(5500053,0,2,114,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,''),
(5500053,0,3,115,5500057,0,0,0,0,0,0,0,0,0,3,0,0,0,0,0,0,''),
(5500053,0,4,115,5500054,0,0,0,0,0,0,0,0,0,3,0,0,0,0,0,0,''),
(5500053,0,5,115,5500058,0,0,0,0,0,0,0,0,0,3,0,0,0,0,0,0,''),
(5500053,0,6,62,5500090,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5500024,'a follow left over ends quietly'),
(5500054,0,0,69,5500090,100,1,0,0,0,0,0,-1,-1,-1,-1,0,0,0,0,5500099,'the leader: a dead target moves to the first living member within 100 yd (the follow tick, ScriptedFollowerAI.cpp:224)'),
(5500054,0,1,62,5500090,0,0,0,5500090,0,23,16,0,0,0,0,0,0,0,0,5500096,'lost: the failure script'),
(5500054,0,2,62,5500090,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5500047,'lost: the leader is gone from the map, the follow ends at the tick (ScriptedFollowerAI.cpp:222-224)'),
(5500055,0,0,69,5500090,100,1,0,0,0,0,0,-1,-1,-1,-1,0,0,0,0,5500024,'the leader: a dead target moves to the first living member within 100 yd (the death, ScriptedFollowerAI.cpp:125)'),
(5500055,0,1,70,1560,0,0,0,5500090,0,23,16,0,0,0,0,0,0,0,0,116,'the group fails 1560'),
(5500055,0,2,62,5500090,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5500024,'the follow ends'),
(5500055,0,3,115,5500057,0,0,0,0,0,0,0,0,0,3,0,0,0,0,0,0,''),
(5500055,0,4,115,5500054,0,0,0,0,0,0,0,0,0,3,0,0,0,0,0,0,''),
(5500055,0,5,115,5500058,0,0,0,0,0,0,0,0,0,3,0,0,0,0,0,0,''),
(5500056,0,0,69,5500090,100,1,0,0,0,0,0,-1,-1,-1,-1,0,0,0,0,5500024,'the leader: a dead target moves to the first living member within 100 yd (the evade, ScriptedFollowerAI.cpp:226-231)'),
(5500056,0,1,20,15,0,0,1,5500090,0,23,16,0,0,0,0,2,0,0,1.5707963705062866,5500009,'he follows the player again'),
(5500056,0,2,115,5500057,2500,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5500004,'Reset: the speech check 2.5 s on'),
(5500056,0,3,114,2,1560,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5500010,'Reset: the Torta guid cleared'),
(5500056,0,4,115,5500058,1000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5500010,'Reset: the post-event tick 1 s on'),
(5500057,0,0,39,5500072,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'a line 1 time in 51 each'),
(5500058,0,0,39,5500078,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,5500013,'Torta lost or dead: complete'),
(5500058,0,1,32,5500013,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,''),
(5500058,0,2,0,0,0,0,0,0,0,0,4,5500044,0,0,0,0,0,0,0,5500014,'phase 1'),
(5500058,0,3,0,0,0,0,0,6015,200,10,18,5500045,0,0,0,0,0,0,0,5500015,'phase 2, Torta'),
(5500058,0,4,0,0,0,0,0,0,0,0,4,5500046,0,0,0,0,0,0,0,5500016,'phase 3'),
(5500058,0,5,0,0,0,0,0,6015,200,10,18,5500047,0,0,0,0,0,0,0,5500017,'phase 4, Torta'),
(5500058,0,6,0,0,0,0,0,0,0,0,4,5500048,0,0,0,0,0,0,0,5500018,'phase 5'),
(5500058,0,7,0,0,0,0,0,6015,200,10,18,5500049,0,0,0,0,0,0,0,5500019,'phase 6, Torta'),
(5500058,0,8,3,0,0,0,2,0,0,0,4,1,0,0,0,-7032.66015625,-4906.2001953125,-1.6064499616622925,0,5500019,'phase 6: to the water, point 1'),
(5500058,0,9,114,1,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the next phase'),
(5500059,0,0,69,5500090,100,1,0,0,0,0,0,-1,-1,-1,-1,0,0,0,0,5500024,'the leader: a dead target moves to the first living member within 100 yd (Torta, tanaris.cpp:396)'),
(5500059,0,1,7,1560,0,2,0,5500090,0,23,16,0,0,0,0,0,0,0,0,5500023,'the leader\'s group: 1560 complete'),
(5500059,0,2,114,0,1561,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the post-event'),
(5500059,0,3,114,1,15600,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 0'),
(5500059,0,4,20,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,'SetFollowComplete: he stops'),
(5500059,0,5,115,5500057,0,0,0,0,0,0,0,0,0,3,0,0,0,0,0,0,''),
(5500059,0,6,115,5500058,1000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the first post-event tick 1 s on'),
(5500060,0,0,39,5500078,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'complete'),
(5500061,0,0,22,35,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'faction 35'),
(5500061,0,1,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'friendly'),
(5500061,0,2,115,5500063,10000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the switch 10 s on'),
(5500062,0,0,22,35,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'faction 35'),
(5500062,0,1,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'friendly'),
(5500062,0,2,115,5500063,10000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the switch 10 s on'),
(5500063,0,0,22,91,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'faction 91'),
(5500063,0,1,114,0,9453,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'hostile'),
(5500064,0,0,0,0,0,0,0,0,0,0,0,5500050,0,0,0,0,0,0,0,0,'Who dares awaken Aquementas?'),
(5500065,0,0,17,11522,1,4,0,0,0,1,0,0,0,0,0,0,0,0,0,5500034,'the totem to a player victim with the items and no totem'),
(5500066,0,0,15,15089,16384,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,'Frost Shock on the victim'),
(5500067,0,0,15,13586,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Aqua Jet on himself'),
(5500068,0,0,23,7902,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'display 7902'),
(5500068,0,1,77,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'no flight'),
(5500068,0,2,25,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'she runs'),
(5500068,0,3,115,5500070,0,0,0,0,0,0,0,0,0,3,0,0,0,0,0,0,''),
(5500068,0,4,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'no scene'),
(5500069,0,0,23,7902,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'display 7902'),
(5500069,0,1,77,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'no flight'),
(5500069,0,2,25,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'she runs'),
(5500069,0,3,115,5500070,0,0,0,0,0,0,0,0,0,3,0,0,0,0,0,0,''),
(5500070,0,0,0,0,0,0,0,0,0,0,0,5500051,0,0,0,0,0,0,0,0,'Blood and souls for Hakkar! HAHAHAH!');
DELETE FROM `creature_movement_scripts` WHERE `id` IN (5500091,5500092);
INSERT INTO `creature_movement_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5500091,0,0,19,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the weapons cleared'),
(5500091,0,1,15,24085,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'the transform visual'),
(5500091,0,2,23,1336,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'display 1336'),
(5500091,0,3,77,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'she flies'),
(5500091,0,4,115,5500070,3000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the yell 3 s on'),
(5500092,0,0,4,147,2,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'questgiver again'),
(5500092,0,1,34,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'her home back to her spawn (the path end made her last point home)'),
(5500092,0,2,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'she vanishes'),
(5500092,0,3,71,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'and is back at her spawn at once');
DELETE FROM `creature_movement_template` WHERE (`entry`=8579 AND `point`=1) OR (`entry`=8579 AND `point`=2) OR (`entry`=8579 AND `point`=3);
INSERT INTO `creature_movement_template` (`entry`,`point`,`position_x`,`position_y`,`position_z`,`orientation`,`waittime`,`wander_distance`,`script_id`,`path_id`) VALUES
(8579,1,-6903.39990234375,-4840.93994140625,8.46399974822998,100,0,0,0,0),
(8579,2,-6909.68994140625,-4840.580078125,8.300000190734863,100,3000,0,5500091,0),
(8579,3,-6914.06005859375,-4926.77001953125,28.709999084472656,100,0,0,5500092,0);
DELETE FROM `gameobject_use_generic_script` WHERE (`entry`=142189 AND `script_id`=5500079);
INSERT INTO `gameobject_use_generic_script` (`entry`,`script_id`,`condition_id`,`flags`,`comment`) VALUES
(142189,5500079,230121,2,'Inconspicuous Landmark - the pirates of 2882, the 10 minute lock');
DELETE FROM `generic_scripts` WHERE `id` IN (5500071,5500072,5500073,5500074,5500075,5500076,5500077,5500078,5500079,5500083,5500084,5500085,5500086,5500087,5500088);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5500071,0,0,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'lost: he vanishes, 1560 kept'),
(5500072,0,0,39,5500073,0,0,0,0,0,0,0,25,0,0,0,0,0,0,0,0,''),
(5500073,0,0,39,5500074,5500072,5500075,0,0,0,0,0,25,50,25,0,0,0,0,0,0,''),
(5500074,0,0,39,5500076,5500077,5500072,0,0,0,0,0,25,25,50,0,0,0,0,0,0,''),
(5500075,0,0,39,5500072,0,0,0,0,0,0,0,75,0,0,0,0,0,0,0,0,''),
(5500076,0,0,0,0,0,0,0,0,0,0,0,5500042,0,0,0,0,0,0,0,0,'I\'m Thirsty.'),
(5500077,0,0,0,0,0,0,0,0,0,0,0,5500043,0,0,0,0,0,0,0,0,'Torta must be so worried.'),
(5500078,0,0,62,5500090,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5500024,'the follow ends'),
(5500078,0,1,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'he vanishes'),
(5500079,0,0,32,5500035,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'in use: nothing'),
(5500079,0,1,114,0,142189,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'in use'),
(5500079,0,2,80,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'active'),
(5500079,0,3,4,9,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'in use'),
(5500079,0,4,10,7899,310000,0,0,0,0,0,0,0,0,0,4,-10119.7998046875,-4068.360107421875,4.550000190734863,1.350000023841858,5500036,'a pirate on the user'),
(5500079,0,5,10,7901,310000,0,0,0,0,0,0,0,0,0,4,-10109.7998046875,-4054.449951171875,5.639999866485596,3.1700000762939453,5500036,'a pirate on the user'),
(5500079,0,6,10,7902,310000,0,0,0,0,0,0,0,0,0,4,-10127.7998046875,-4047.0400390625,4.5,5.070000171661377,5500036,'a pirate on the user'),
(5500079,0,7,39,5500083,5500084,5500085,0,0,0,0,1024,0,0,0,0,0,0,0,0,5500036,'the fourth: one of the three'),
(5500079,0,8,39,5500086,5500087,5500088,0,0,0,0,1024,0,0,0,0,0,0,0,0,5500036,'the fifth: one of the three'),
(5500079,600,0,80,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'ready again'),
(5500079,600,1,4,9,1,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'not in use'),
(5500079,600,2,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'free'),
(5500083,0,0,10,7899,310000,0,0,0,0,0,0,0,0,0,4,-10114,-4040.47998046875,5.17425012588501,4.300829887390137,0,'a pirate on the user'),
(5500084,0,0,10,7901,310000,0,0,0,0,0,0,0,0,0,4,-10114,-4040.47998046875,5.17425012588501,4.300829887390137,0,'a pirate on the user'),
(5500085,0,0,10,7902,310000,0,0,0,0,0,0,0,0,0,4,-10114,-4040.47998046875,5.17425012588501,4.300829887390137,0,'a pirate on the user'),
(5500086,0,0,10,7899,310000,0,0,0,0,0,0,0,0,0,4,-10136.7998046875,-4063.179931640625,4.7870402336120605,0.5264170169830322,0,'a pirate on the user'),
(5500087,0,0,10,7901,310000,0,0,0,0,0,0,0,0,0,4,-10136.7998046875,-4063.179931640625,4.7870402336120605,0.5264170169830322,0,'a pirate on the user'),
(5500088,0,0,10,7902,310000,0,0,0,0,0,0,0,0,0,4,-10136.7998046875,-4063.179931640625,4.7870402336120605,0.5264170169830322,0,'a pirate on the user');
DELETE FROM `gossip_menu` WHERE (`entry`=5500080 AND `text_id`=2020225);
INSERT INTO `gossip_menu` (`entry`,`text_id`,`script_id`,`condition_id`) VALUES
(5500080,2020225,0,0);
DELETE FROM `gossip_menu_option` WHERE (`menu_id`=5500080 AND `id`=0) OR (`menu_id`=5500080 AND `id`=1);
INSERT INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
(5500080,0,0,'<Sabotage the pump station.>',0,1,1,0,0,5500081,0,0,'',0,5500038),
(5500080,1,0,'<Deactivate the buzzing control panel.>',0,1,1,0,0,5500082,0,0,'',0,5500041);
DELETE FROM `gossip_scripts` WHERE `id` IN (5500081,5500082);
INSERT INTO `gossip_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5500081,0,0,32,230121,0,1,0,0,0,0,1,0,0,0,0,0,0,0,0,0,'the rows only where no C++ script answers to the panel'),
(5500081,0,1,83,1,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,5500038,'the panel\'s objective: CastedCreatureOrGO with the panel'),
(5500081,0,2,89,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,5500042,'the panel\'s custom anim'),
(5500081,0,3,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the gossip closes'),
(5500082,0,0,32,230121,0,1,0,0,0,0,1,0,0,0,0,0,0,0,0,0,'the rows only where no C++ script answers to the panel'),
(5500082,0,1,83,1,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,5500041,'the panel\'s objective: CastedCreatureOrGO with the panel'),
(5500082,0,2,89,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,5500044,'the panel\'s custom anim'),
(5500082,0,3,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the gossip closes');
DELETE FROM `locales_broadcast_text` WHERE `entry` IN (5500042,5500043,5500044,5500045,5500046,5500047,5500048,5500049,5500050,5500051,5500052);
INSERT INTO `locales_broadcast_text` (`entry`,`male_text_loc1`,`male_text_loc2`,`male_text_loc3`,`male_text_loc4`,`male_text_loc5`,`male_text_loc6`,`male_text_loc7`,`male_text_loc8`,`female_text_loc1`,`female_text_loc2`,`female_text_loc3`,`female_text_loc4`,`female_text_loc5`,`female_text_loc6`,`female_text_loc7`,`female_text_loc8`) VALUES
(5500042,NULL,'J\'ai soif.',NULL,'我口渴。',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL),
(5500043,NULL,'Torta doit Ãªtre si inquiÃ¨te.',NULL,'托尔塔一定很担心。',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL),
(5500044,NULL,'Torta, mon amourÂ ! Je suis enfin revenu.',NULL,'托尔塔，我的爱！我终于回来了。',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL),
(5500045,NULL,'As-tu la moindre idÃ©e du temps que j\'ai attendu iciÂ ? Et oÃ¹ est le dÃ®nerÂ ? Tout ce temps loin d\'ici et câ€™est tout ce que tu as Ã  me direÂ ?',NULL,'你知道我在这里等了多久吗？晚餐在哪里？时间都过去了，却没有什么可展示的？',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL),
(5500046,NULL,'Ma chÃ¨re Torta, je suis parti si longtemps. Nous voilÃ  enfin rÃ©unis. Notre amour peut enfin s\'Ã©panouir Ã  nouveau.',NULL,'我最亲爱的托尔塔。我已经离开这么久了。终于我们团聚了。终于，我们的爱情能够再次绽放。',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL),
(5500047,NULL,'Assez de bavardages. Je meurs de faimÂ ! Maintenant plonge ta carcasse dans cet ocÃ©an et rapporte de quoi manger.',NULL,'够了。我饿坏了！现在，把你布满灰尘的贝壳带入大海，给妈妈带些食物。',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL),
(5500048,NULL,'Oui, Torta. Tout ce que tu voudras, mon cÅ“ur...',NULL,'是的，托尔塔。随心所欲...',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL),
(5500049,NULL,'Essaie de ne pas te perdre, cette fois....',NULL,'这次尽量不要迷路......',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL),
(5500050,NULL,'Qui ose rÃ©veiller Aquementas ?',NULL,'谁敢唤醒亚奎门塔斯？',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL),
(5500051,NULL,'Du sang et des Ã¢mes pour Hakkar ! HAHAHAH !',NULL,'为哈卡奉献鲜血和灵魂！哈哈哈！',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL),
(5500052,NULL,'Il est vrai. La roue du destin tournent dÃ©sormais , inÃ©vitablement , vers le vrai retour d\'Hakkar !',NULL,'是真的。厄运之轮现在不可避免地转向哈卡的真正回归！',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL);
DELETE FROM `quest_end_scripts` WHERE `id` IN (8181);
INSERT INTO `quest_end_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(8181,0,0,32,230121,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the rows only where no C++ script answers to her'),
(8181,0,1,0,0,0,0,0,0,0,0,0,5500052,0,0,0,0,0,0,0,0,'It is true. The wheels of doom ...'),
(8181,0,2,32,999,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Start refuses while she fights'),
(8181,0,3,32,5500037,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Start refuses while she already runs'),
(8181,0,4,114,0,8579,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'in her scene'),
(8181,0,5,2,147,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'npc flags none'),
(8181,0,6,25,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'she runs'),
(8181,0,7,60,2,0,2500,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the path, 2.5 s on');
DELETE FROM `quest_start_scripts` WHERE `id` IN (1560);
INSERT INTO `quest_start_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1560,0,0,32,230121,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the rows only where no C++ script answers to Tooga'),
(1560,0,1,32,5500025,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the giver is Tooga (the C++ casts his AI)'),
(1560,0,2,32,5500003,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'StartFollow refuses while he fights'),
(1560,0,3,32,5500024,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'StartFollow refuses while he already follows'),
(1560,0,4,114,0,1560,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'following'),
(1560,0,5,114,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'no post-event phase'),
(1560,0,6,114,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Torta not lost'),
(1560,0,7,61,5500090,31536000,1,6,0,0,0,8,0,0,5500098,5500071,0,0,0,0,0,'the follow: the escort state without the pull, the leader off the map checked every second'),
(1560,0,8,22,290,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'faction 290 until the respawn'),
(1560,0,9,2,147,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'npc flags none'),
(1560,0,10,20,15,0,0,0,0,0,0,0,0,0,0,0,2,0,0,1.5707963705062866,0,'he follows the player'),
(1560,0,11,115,5500057,2500,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the speech check 2.5 s on'),
(1560,0,12,115,5500054,2500,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the lost check 2.5 s on, then every 300 ms');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(3568035,1025,2,0,0,0,0),
(4900019,1025,4,100,0,0,0);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (5955,8579,9453) AND `ai_name`='';
UPDATE `quest_template` SET `CompleteScript`=8181 WHERE `entry` IN (8181) AND `CompleteScript`=0;
UPDATE `quest_template` SET `StartScript`=1560 WHERE `entry` IN (1560) AND `StartScript`=0;
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5500046,1047,5500090,531611,3,0,1),
(5500047,-1,5500003,5500046,0,0,0);
