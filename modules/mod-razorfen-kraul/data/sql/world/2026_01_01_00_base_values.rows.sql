-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
UPDATE `creature_ai_events` SET `event_type`=0, `event_flags`=141, `event_param1`=6600, `event_param2`=6600, `event_param3`=8100, `event_param4`=8100 WHERE `id`=444202;
DELETE FROM `creature_ai_scripts` WHERE `id`=444202;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(444202,0,0,15,11972,4,0,0,0,0,1,8,0,0,0,0,0,0,0,0,0,'Razorfen Defender - Cast Spell Shield Bash');
DELETE FROM `creature_ai_scripts` WHERE `id`=462501;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(462501,0,0,37,1,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Death s Head Ward Keeper - Set Instance Data'),
(462501,0,1,37,4,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,10047139,'Death\'s Head Ward Keeper - a death with no keeper counted: the C++ count wraps, slot 4 = 1 (rfk-rows D5)'),
(462501,0,2,37,2,1,2,0,0,0,0,0,0,0,0,0,0,0,0,0,43001,'Death\'s Head Ward Keeper - one keeper fewer, slot 2 (rfk-rows D5)'),
(462501,0,3,87,0,0,0,0,35698,0,14,0,0,0,0,0,0,0,0,0,10047140,'Agathelos\'s ward - the last keeper: an activated ward reset (DoUseDoorOrButton; rfk-rows D5)'),
(462501,0,4,11,35698,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,10047140,'Agathelos\'s ward - the last keeper: a ready shut ward opened (DoUseDoorOrButton; rfk-rows D5)'),
(462501,0,5,12,35698,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,10047140,'Agathelos\'s ward - the last keeper: a ready open ward shut (DoUseDoorOrButton; rfk-rows D5)'),
(462501,0,6,37,3,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,10047140,'Agathelos\'s ward - the last keeper: slot 3 = 3, saved (m_auiEncounter[0]; rfk-rows D5, D6)'),
(462501,0,7,25,1,0,0,0,87486,0,11,2,0,0,0,0,0,0,0,0,10047140,'Agathelos the Raging - the last keeper: runs (SetWalk(false); rfk-rows D5, D7)'),
(462501,0,8,20,2,1,0,0,87486,0,11,2,0,0,0,0,0,0,0,0,10047140,'Agathelos the Raging - the last keeper: his path, repeated (MoveWaypoint(); rfk-rows D5, D7)');
UPDATE `creature_template` SET `spell_list_id`=0 WHERE `entry`=4442;
DELETE FROM `broadcast_text` WHERE `entry` IN (450870,450871,450872,450873,450874,450875,450876,450877,450878,450879,450880,450881,450882,478140,478141,478142);
INSERT INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
(450870,'Woo hoo! Finally getting out of here. It\'s going to be rough though. Keep your eyes peeled for trouble.','Woo hoo! Finally getting out of here. It\'s going to be rough though. Keep your eyes peeled for trouble.',0,0,0,0,0,0,0,0,0),
(450871,'Up there is where Charlga Razorflank resides. Blasted old crone.','Up there is where Charlga Razorflank resides. Blasted old crone.',0,0,0,25,0,0,0,0,0),
(450872,'There\'s blueleaf tuber in this trench! It\'s like gold waiting to be mined I tell you!','There\'s blueleaf tuber in this trench! It\'s like gold waiting to be mined I tell you!',0,0,0,0,0,0,0,0,0),
(450873,'There could be danger around every corner here.','There could be danger around every corner here.',0,0,0,0,0,0,0,0,0),
(450874,'I don\'t see how these foul animals live in this place... sheesh it smells!','I don\'t see how these foul animals live in this place... sheesh it smells!',0,0,0,0,0,0,0,0,0),
(450875,'I think I see a way for us to get out of this big twisted mess of a bramble.','I think I see a way for us to get out of this big twisted mess of a bramble.',0,0,0,0,0,0,0,0,0),
(450876,'Glad to be out of that wretched trench. Not much nicer up here though!','Glad to be out of that wretched trench. Not much nicer up here though!',0,0,0,0,0,0,0,0,0),
(450877,'Finally! I\'ll be glad to get out of this place.','Finally! I\'ll be glad to get out of this place.',0,0,0,0,0,0,0,0,0),
(450878,'I think I\'ll rest a moment and catch my breath before heading back to Ratchet. Thanks for all the help!','I think I\'ll rest a moment and catch my breath before heading back to Ratchet. Thanks for all the help!',0,0,0,0,0,0,0,0,0),
(450879,'$N heading this way fast! To arms!','$N heading this way fast! To arms!',0,0,0,0,0,0,0,0,0),
(450880,'Eek! $N coming right at us!','Eek! $N coming right at us!',0,0,0,0,0,0,0,0,0),
(450881,'Egads! $N on me!','Egads! $N on me!',0,0,0,0,0,0,0,0,0),
(450882,'Help! Get this $N off of me!','Help! Get this $N off of me!',0,0,0,0,0,0,0,0,0),
(478140,'%s nervously crawls from the crate.','%s nervously crawls from the crate.',2,0,0,0,0,0,0,0,0),
(478141,'%s wiggles its whiskers at $N.','%s wiggles its whiskers at $N.',2,0,0,0,0,0,0,0,0),
(478142,'%s sniffs at the ground.','%s sniffs at the ground.',2,0,0,0,0,0,0,0,0);
DELETE FROM `conditions` WHERE `condition_entry` IN (10047131,10047132,10047133,10047134,10047135,10047136,10047139,10047140,47003,47007);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(10047131,-1,230121,531726,0,0,0),
(10047132,-1,3312,47007,0,0,0),
(10047133,-2,230126,10047132,0,0,0),
(10047134,1047,450801,10047133,0,0,0),
(10047135,-1,999,10047134,0,0,0),
(10047136,-2,230130,10047135,0,0,0),
(10047139,-1,43001,209053,0,0,0),
(10047140,-1,43001,209053,209022,0,0),
(47003,36,450801,0,0,0,0),
(47007,9,1144,1,0,0,1);
DELETE FROM `creature_ai_events` WHERE `id` IN (444201,444203,444205,444206,450801,450802,450803,450804,450805,450806,450807,450808,450809,478101,478102,478103,478104,478105);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(444201,4442,0,11,0,100,1,0,0,0,0,444201,0,0,'Razorfen Defender - Defensive Stance, at spawn'),
(444203,4442,0,4,0,100,0,0,0,0,0,444203,0,0,'Razorfen Defender - the zone pulled as it aggroes'),
(444205,4442,0,0,0,100,137,1000,1000,6000,9000,444205,0,0,'Razorfen Defender - Improved Blocking: 1 s from the aggro, then 6-9 s, counted per update (rfk-rows D2)'),
(444206,4442,0,7,0,100,0,0,0,0,0,444206,0,0,'Razorfen Defender - Defensive Stance, at evade'),
(450801,4508,47003,29,0,100,1,2,2,0,0,450801,0,0,'Willix - waypoint 2 reached: a line'),
(450802,4508,47003,29,0,100,1,2,6,0,0,450802,0,0,'Willix - waypoint 6 reached: a line'),
(450803,4508,47003,29,0,100,1,2,9,0,0,450803,0,0,'Willix - waypoint 9 reached: a line'),
(450804,4508,47003,29,0,100,1,2,14,0,0,450804,0,0,'Willix - waypoint 14 reached: a line and two boars'),
(450805,4508,47003,29,0,100,1,2,25,0,0,450805,0,0,'Willix - waypoint 25 reached: a line'),
(450806,4508,47003,29,0,100,1,2,33,0,0,450806,0,0,'Willix - waypoint 33 reached: a line'),
(450807,4508,47003,29,0,100,1,2,44,0,0,450807,0,0,'Willix - waypoint 44 reached: a line and two boars'),
(450808,4508,47003,29,0,100,1,2,45,0,0,450808,0,0,'Willix - waypoint 45 reached: the end: the line, the questgiver flag, the group credited, he stands'),
(450809,4508,230121,4,0,100,0,0,0,0,0,450809,0,0,'Willix - aggro: urand(0, 6), cases 0-3 a line to the attacker (rfk-rows D11)'),
(478101,4781,230121,11,0,100,1,0,0,0,0,478101,0,0,'Snufflenose gopher - summoned: the crate emote, faction 35, stays, follows in 3 s (rfk-rows D8, D13)'),
(478102,4781,10047131,8,6,100,1,8283,127,0,0,478102,0,0,'Snufflenose gopher - Snufflenose Command while following, its caster selecting it: the emote, a search for a tuber (rfk-rows D8-D10)'),
(478103,4781,10047131,8,1,100,1,8283,127,0,0,478103,0,0,'Snufflenose gopher - Snufflenose Command while walking or holding, its caster selecting it: the emote, follow again (rfk-rows D8, D9)'),
(478104,4781,230121,29,5,100,1,9,1,0,0,478104,0,0,'Snufflenose gopher - at the tuber: it is uncovered, a 5 s hold (rfk-rows D8, D10)'),
(478105,4781,230121,38,3,100,128,0,0,0,0,478105,0,0,'Snufflenose gopher - the hold over: follow again (the C++ follow-paused timer; rfk-rows D8)');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (444201,444203,444205,444206,450801,450802,450803,450804,450805,450806,450807,450808,450809,478101,478102,478103,478104,478105);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(444201,0,0,15,7164,1,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Razorfen Defender - Defensive Stance (interrupt previous, not triggered: rfk-rows D1)'),
(444203,0,0,49,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Razorfen Defender - SetInCombatWithZone'),
(444205,0,0,15,3248,1,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Razorfen Defender - Improved Blocking (interrupt previous, not triggered: rfk-rows D1)'),
(444206,0,0,15,7164,1,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Razorfen Defender - Defensive Stance (interrupt previous, not triggered: rfk-rows D1)'),
(450801,0,0,0,0,0,0,0,0,0,0,0,450871,0,0,0,0,0,0,0,0,'Willix - line at WP2'),
(450802,0,0,0,0,0,0,0,0,0,0,0,450872,0,0,0,0,0,0,0,0,'Willix - line at WP6'),
(450803,0,0,0,0,0,0,0,0,0,0,0,450873,0,0,0,0,0,0,0,0,'Willix - line at WP9'),
(450804,0,0,0,0,0,0,0,0,0,0,0,450874,0,0,0,0,0,0,0,0,'Willix - line at WP14'),
(450804,0,1,10,4514,25000,0,0,0,0,0,0,0,0,8,4,2151.419921875,1733.1800537109375,52.099998474121094,0,0,'a Raging Agam\'ar, sent at him'),
(450804,0,2,10,4514,25000,0,0,0,0,0,0,0,0,8,4,2144.462890625,1726.8900146484375,51.93000030517578,0,0,'a Raging Agam\'ar, sent at him'),
(450805,0,0,0,0,0,0,0,0,0,0,0,450875,0,0,0,0,0,0,0,0,'Willix - line at WP25'),
(450806,0,0,0,0,0,0,0,0,0,0,0,450876,0,0,0,0,0,0,0,0,'Willix - line at WP33'),
(450807,0,0,0,0,0,0,0,0,0,0,0,450877,0,0,0,0,0,0,0,0,'Willix - line at WP44'),
(450807,0,1,10,4514,25000,0,0,0,0,0,0,0,0,8,4,1956.4329833984375,1597.969970703125,81.75,0,0,'a Raging Agam\'ar, sent at him'),
(450807,0,2,10,4514,25000,0,0,0,0,0,0,0,0,8,4,1958.970947265625,1599.010009765625,81.44000244140625,0,0,'a Raging Agam\'ar, sent at him'),
(450808,0,0,0,0,0,0,0,0,0,0,0,450878,0,0,0,0,0,0,0,0,'Willix - the end line'),
(450808,0,1,4,147,2,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'questgiver again, and no more (the C++ sets only that)'),
(450808,0,2,7,1144,100,1,0,450801,0,23,16,0,0,0,0,0,0,0,0,0,'Willix the Importer - credit for the group'),
(450808,0,3,62,450801,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the escort ends in success'),
(450808,0,4,20,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,'stops (SetEscortPaused)'),
(450808,0,5,34,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'home on the spot (an evade comes back here)'),
(450809,0,0,114,0,127,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Willix - aggro: a pool of 7 (rfk-rows D11)'),
(450809,0,1,134,0,7,1,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Willix - aggro: one of the 7 drawn, into object data 1: urand(0, 6) (rfk-rows D11)'),
(450809,0,2,0,0,0,0,0,0,0,0,16,450879,0,0,0,0,0,0,0,229561,'Willix - aggro: case 0, the line to the attacker (rfk-rows D11)'),
(450809,0,3,0,0,0,0,0,0,0,0,16,450880,0,0,0,0,0,0,0,531082,'Willix - aggro: case 1, the line to the attacker (rfk-rows D11)'),
(450809,0,4,0,0,0,0,0,0,0,0,16,450881,0,0,0,0,0,0,0,531083,'Willix - aggro: case 2, the line to the attacker (rfk-rows D11)'),
(450809,0,5,0,0,0,0,0,0,0,0,16,450882,0,0,0,0,0,0,0,531084,'Willix - aggro: case 3, the line to the attacker (rfk-rows D11)'),
(478101,0,0,0,2,0,0,0,0,0,0,0,478140,0,0,0,0,0,0,0,0,'Snufflenose gopher - nervously crawls from the crate'),
(478101,0,1,22,35,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Snufflenose gopher - faction 35, as its Reset (rfk-rows D13)'),
(478101,0,2,88,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Snufflenose gopher - stays: the follow paused (rfk-rows D8)'),
(478101,0,3,44,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Snufflenose gopher - phase 2: holding (rfk-rows D8)'),
(478101,0,4,115,478105,3000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Snufflenose gopher - follows in 3 s (rfk-rows D8)'),
(478102,0,0,0,2,0,0,0,0,0,0,0,478141,0,0,0,0,0,0,0,0,'Snufflenose gopher - wiggles its whiskers at the caster'),
(478102,0,1,39,478120,0,0,0,20920,60,128,16,100,0,0,0,0,0,0,0,47018,'Snufflenose gopher - the nearest valid tuber within 60 yd (type 28)'),
(478103,0,0,0,2,0,0,0,0,0,0,0,478141,0,0,0,0,0,0,0,0,'Snufflenose gopher - wiggles its whiskers at the caster'),
(478103,0,1,88,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Snufflenose gopher - follows its owner again (the follow unpaused; rfk-rows D8)'),
(478103,0,2,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Snufflenose gopher - phase 0: following (rfk-rows D8)'),
(478104,0,0,39,478121,0,0,0,20920,10,13,16,100,0,0,0,0,0,0,0,0,'Snufflenose gopher - the tuber it walked to: the one within 10 yd (tubers stand 31.9 yd apart or more)'),
(478104,0,1,44,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Snufflenose gopher - phase 2: holding'),
(478104,0,2,115,478105,5000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Snufflenose gopher - follows in 5 s'),
(478105,0,0,88,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Snufflenose gopher - follows its owner again (rfk-rows D8)'),
(478105,0,1,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Snufflenose gopher - phase 0: following (rfk-rows D8)');
DELETE FROM `creature_movement_template` WHERE (`entry`=4508 AND `point`=1) OR (`entry`=4508 AND `point`=10) OR (`entry`=4508 AND `point`=11) OR (`entry`=4508 AND `point`=12) OR (`entry`=4508 AND `point`=13) OR (`entry`=4508 AND `point`=14) OR (`entry`=4508 AND `point`=15) OR (`entry`=4508 AND `point`=16) OR (`entry`=4508 AND `point`=17) OR (`entry`=4508 AND `point`=18) OR (`entry`=4508 AND `point`=19) OR (`entry`=4508 AND `point`=2) OR (`entry`=4508 AND `point`=20) OR (`entry`=4508 AND `point`=21) OR (`entry`=4508 AND `point`=22) OR (`entry`=4508 AND `point`=23) OR (`entry`=4508 AND `point`=24) OR (`entry`=4508 AND `point`=25) OR (`entry`=4508 AND `point`=26) OR (`entry`=4508 AND `point`=27) OR (`entry`=4508 AND `point`=28) OR (`entry`=4508 AND `point`=29) OR (`entry`=4508 AND `point`=3) OR (`entry`=4508 AND `point`=30) OR (`entry`=4508 AND `point`=31) OR (`entry`=4508 AND `point`=32) OR (`entry`=4508 AND `point`=33) OR (`entry`=4508 AND `point`=34) OR (`entry`=4508 AND `point`=35) OR (`entry`=4508 AND `point`=36) OR (`entry`=4508 AND `point`=37) OR (`entry`=4508 AND `point`=38) OR (`entry`=4508 AND `point`=39) OR (`entry`=4508 AND `point`=4) OR (`entry`=4508 AND `point`=40) OR (`entry`=4508 AND `point`=41) OR (`entry`=4508 AND `point`=42) OR (`entry`=4508 AND `point`=43) OR (`entry`=4508 AND `point`=44) OR (`entry`=4508 AND `point`=45) OR (`entry`=4508 AND `point`=46) OR (`entry`=4508 AND `point`=5) OR (`entry`=4508 AND `point`=6) OR (`entry`=4508 AND `point`=7) OR (`entry`=4508 AND `point`=8) OR (`entry`=4508 AND `point`=9);
INSERT INTO `creature_movement_template` (`entry`,`point`,`position_x`,`position_y`,`position_z`,`orientation`,`waittime`,`wander_distance`,`script_id`,`path_id`) VALUES
(4508,1,2194.3798828125,1791.6500244140625,65.4800033569336,100,5000,0,0,0),
(4508,10,2037.8299560546875,1748.6199951171875,60.27000045776367,100,5000,0,0,0),
(4508,11,2037.510009765625,1728.93994140625,60.849998474121094,100,0,0,0,0),
(4508,12,2044.699951171875,1711.7099609375,59.709999084472656,100,0,0,0,0),
(4508,13,2067.659912109375,1701.8399658203125,57.77000045776367,100,0,0,0,0),
(4508,14,2078.909912109375,1704.5400390625,56.77000045776367,100,0,0,0,0),
(4508,15,2097.64990234375,1715.239990234375,54.7400016784668,100,3000,0,0,0),
(4508,16,2106.43994140625,1720.97998046875,54.40999984741211,100,0,0,0,0),
(4508,17,2123.9599609375,1732.56005859375,52.27000045776367,100,0,0,0,0),
(4508,18,2153.820068359375,1728.72998046875,51.91999816894531,100,0,0,0,0),
(4508,19,2163.489990234375,1706.3299560546875,54.41999816894531,100,0,0,0,0),
(4508,2,2188.56005859375,1805.8699951171875,64.44999694824219,100,0,0,0,0),
(4508,20,2158.75,1695.97998046875,55.70000076293945,100,0,0,0,0),
(4508,21,2142.60009765625,1680.719970703125,58.2400016784668,100,0,0,0,0),
(4508,22,2118.31005859375,1671.5400390625,59.209999084472656,100,0,0,0,0),
(4508,23,2086.02001953125,1672.0400390625,61.2400016784668,100,0,0,0,0),
(4508,24,2068.81005859375,1658.9300537109375,61.2400016784668,100,0,0,0,0),
(4508,25,2062.820068359375,1633.31005859375,64.3499984741211,100,0,0,0,0),
(4508,26,2060.919921875,1600.1099853515625,62.40999984741211,100,3000,0,0,0),
(4508,27,2063.050048828125,1589.1600341796875,63.2599983215332,100,0,0,0,0),
(4508,28,2063.669921875,1577.219970703125,65.88999938964844,100,0,0,0,0),
(4508,29,2057.93994140625,1560.6800537109375,68.4000015258789,100,0,0,0,0),
(4508,3,2186.199951171875,1836.280029296875,59.85900115966797,100,5000,0,0,0),
(4508,30,2052.56005859375,1548.050048828125,73.3499984741211,100,0,0,0,0),
(4508,31,2045.219970703125,1543.4000244140625,76.6500015258789,100,0,0,0,0),
(4508,32,2034.3499755859375,1543.010009765625,79.69999694824219,100,0,0,0,0),
(4508,33,2029.949951171875,1542.93994140625,80.79000091552734,100,0,0,0,0),
(4508,34,2021.3399658203125,1538.6700439453125,80.80000305175781,100,0,0,0,0),
(4508,35,2012.449951171875,1549.47998046875,79.93000030517578,100,0,0,0,0),
(4508,36,2008.050048828125,1554.9200439453125,80.44000244140625,100,0,0,0,0),
(4508,37,2006.5400390625,1562.719970703125,81.11000061035156,100,0,0,0,0),
(4508,38,2003.800048828125,1576.4300537109375,81.56999969482422,100,0,0,0,0),
(4508,39,2000.5699462890625,1590.06005859375,80.62000274658203,100,0,0,0,0),
(4508,4,2163.27001953125,1851.6700439453125,56.72999954223633,100,0,0,0,0),
(4508,40,1998.9599609375,1596.8699951171875,80.22000122070312,100,0,0,0,0),
(4508,41,1991.18994140625,1600.8199462890625,79.38999938964844,100,0,0,0,0),
(4508,42,1980.7099609375,1601.43994140625,79.7699966430664,100,0,0,0,0),
(4508,43,1967.219970703125,1600.1800537109375,80.62000274658203,100,0,0,0,0),
(4508,44,1956.4300537109375,1596.969970703125,81.75,100,0,0,0,0),
(4508,45,1954.8699951171875,1592.02001953125,82.18000030517578,100,3000,0,0,0),
(4508,46,1947.02001953125,1566.4200439453125,81.80000305175781,100,30000,0,0,0),
(4508,5,2140.219970703125,1845.02001953125,48.31999969482422,100,0,0,0,0),
(4508,6,2131.5,1804.2900390625,46.849998474121094,100,0,0,0,0),
(4508,7,2096.179931640625,1789.030029296875,51.130001068115234,100,3000,0,0,0),
(4508,8,2074.4599609375,1780.0899658203125,55.63999938964844,100,0,0,0,0),
(4508,9,2055.1201171875,1768.6700439453125,58.459999084472656,100,0,0,0,0);
DELETE FROM `gameobject_spawn_state` WHERE (`guid`=35698 AND `ord`=0);
INSERT INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
(35698,0,532003,0,0,0,0,0,'Agathelos\'s ward: open where the last keeper opened it (slot 3 = 3; rfk-rows D6)');
DELETE FROM `generic_scripts` WHERE `id` IN (450820,450821,478120,478121);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(450820,0,0,63,450801,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'a group member joins the escort'),
(450821,0,0,70,1144,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Willix the Importer - failed for the group'),
(450821,0,1,4,147,3,1,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'his npc flags back'),
(450821,0,2,18,0,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,1000,'disappears if alive (back at his respawn)'),
(478120,0,0,0,2,0,0,0,0,0,0,16,478142,0,0,0,0,0,0,0,0,'Snufflenose gopher - sniffs at the ground'),
(478120,0,1,88,0,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Snufflenose gopher - stays: the follow paused'),
(478120,0,2,3,2,0,0,3,0,0,0,16,1,0,0,0,1,0,0,-1,0,'walks to the tuber (point 1)'),
(478120,0,3,44,1,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Snufflenose gopher - phase 1: walking to a tuber'),
(478121,0,0,4,9,4,2,0,0,0,0,18,0,0,0,0,0,0,0,0,0,'no longer covered (GO_FLAG_INTERACT_COND off) -- on the tuber (swapped)'),
(478121,0,1,9,0,180,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'the tuber stands for 3 minutes');
DELETE FROM `instance_data_slot` WHERE (`map`=47 AND `slot`=2) OR (`map`=47 AND `slot`=3) OR (`map`=47 AND `slot`=4);
INSERT INTO `instance_data_slot` (`map`,`slot`,`flags`,`name`) VALUES
(47,2,4,'keepers created minus killed (m_uiWardKeepersRemaining, not saved)'),
(47,3,0,'Agathelos\'s ward: 3 = opened by the last keeper (m_auiEncounter[0], saved)'),
(47,4,4,'1 = a keeper died with none counted: the C++ uint8 count wrapped below 0, the ward stays');
DELETE FROM `quest_start_scripts` WHERE `id` IN (1144);
INSERT INTO `quest_start_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1144,0,0,32,230121,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over if his C++ runs'),
(1144,0,1,32,47003,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over if he walks already'),
(1144,0,2,0,0,0,0,0,0,0,0,0,450870,0,0,0,0,0,0,0,0,'Willix - "Woo hoo! Finally getting out of here..." to the player'),
(1144,0,3,22,113,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'faction 113 (escort, neutral, passive), back at his respawn'),
(1144,0,4,4,46,512,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'no longer immune to NPCs (the template has it; a respawn puts it back)'),
(1144,0,5,4,147,3,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'no npc flags while he walks'),
(1144,0,6,25,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'walks'),
(1144,0,7,61,450801,3600,0,0,0,0,0,0,0,0,10047136,450821,0,0,0,0,0,'the escort: an hour, no end by itself, fails with him or his group (the quest asked in a group only: rfk-rows D12)'),
(1144,0,8,90,450820,0,0,0,0,0,0,1,100,0,0,0,0,0,0,0,0,'the starter and the group joined to the escort'),
(1144,0,9,60,2,0,2500,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'walks (the template of his entry, from the start, 2.5 s on)');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(209022,34,4,0,0,0,0),
(229561,1071,1,0,0,0,2),
(230126,1025,2,100,0,0,0),
(230130,1025,1,0,0,0,0),
(531082,1071,1,1,0,0,2),
(531083,1071,1,2,0,0,2),
(531084,1071,1,3,0,0,2),
(531726,1067,0,0,0,0,2);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (4508,4781) AND `ai_name`='';
UPDATE `quest_template` SET `StartScript`=1144 WHERE `entry` IN (1144) AND `StartScript`=0;
