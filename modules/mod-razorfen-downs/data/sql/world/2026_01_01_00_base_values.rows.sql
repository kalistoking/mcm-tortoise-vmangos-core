-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
UPDATE `gameobject` SET `spawntimesecsmin`=0, `spawntimesecsmax`=0 WHERE `guid`=32045;
DELETE FROM `broadcast_text` WHERE `entry` IN (851670,851671,851672,851673,851674,851675,851676,851677);
INSERT INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
(851670,'All right, stay close. These fiends will jump right out of the shadows at you if you let your guard down.','All right, stay close. These fiends will jump right out of the shadows at you if you let your guard down.',0,0,0,0,0,0,0,0,0),
(851671,'Okay, here we go. It\'s going to take about five minutes to shut this thing down through the ritual. Once I start, keep the vermin off of me or it will be the end of us all!','Okay, here we go. It\'s going to take about five minutes to shut this thing down through the ritual. Once I start, keep the vermin off of me or it will be the end of us all!',0,0,0,0,0,0,0,0,0),
(851672,'You\'ll rue the day you crossed me, $N','You\'ll rue the day you crossed me, $N',0,0,0,0,0,0,0,0,0),
(851673,'Incoming $N - look sharp, friends!','Incoming $N - look sharp, friends!',0,0,0,0,0,0,0,0,0),
(851674,'Three minutes left -- I can feel the energy starting to build! Keep up the solid defense!','Three minutes left -- I can feel the energy starting to build! Keep up the solid defense!',1,0,0,0,0,0,0,0,0),
(851675,'Just two minutes to go! We\'re half way there, but don\'t let your guard down!','Just two minutes to go! We\'re half way there, but don\'t let your guard down!',1,0,0,0,0,0,0,0,0),
(851676,'One more minute! Hold on now, the ritual is about to take hold!','One more minute! Hold on now, the ritual is about to take hold!',1,0,0,0,0,0,0,0,0),
(851677,'That\'s it -- we made it! The ritual is set in motion, and idol fires are about to go out for good! You truly are the heroes I thought you would be!','That\'s it -- we made it! The ritual is set in motion, and idol fires are about to go out for good! You truly are the heroes I thought you would be!',1,0,0,4,0,0,0,0,0);
DELETE FROM `conditions` WHERE `condition_entry` IN (10129053,10129058,129009,129010,129014,129015,129030,129032,129033,129035,129036,129042,129046,129060,129061);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(10129053,-1,129042,509001,0,0,0),
(10129058,-1,999,129061,129060,0,0),
(129009,34,1,9,0,0,0),
(129010,34,1,10,0,0,0),
(129014,34,1,14,0,0,0),
(129015,34,1,15,0,0,0),
(129030,1007,185,175,0,0,0),
(129032,-1,129030,129031,0,0,0),
(129033,1007,171,180,0,0,0),
(129035,-1,129033,129034,0,0,0),
(129036,0,129,0,0,0,1),
(129042,36,851601,0,0,0,0),
(129046,9,3525,1,0,0,1),
(129060,1025,0,50000,0,0,1),
(129061,1025,4,100,3525,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (1468601,734901,735101,851601,851602,851603,851604,851605,851606,851607,851608);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(1468601,14686,0,0,0,100,9,8000,8000,8000,8000,1468601,0,0,'Lady Falther\'ess - Mind Blast'),
(734901,7349,0,6,0,100,0,0,0,0,0,734901,0,0,'Tomb Fiend - dead: the gong count'),
(735101,7351,0,6,0,100,0,0,0,0,0,735101,0,0,'Tomb Reaver - dead: the gong count'),
(851601,8516,129042,29,0,100,1,2,23,0,0,851601,0,0,'Belnistrasz - waypoint 24 reached: says START_RIT, stops, the ritual begins'),
(851602,8516,129042,29,0,100,1,2,24,0,0,851602,0,0,'Belnistrasz - waypoint 25 reached: the end of the escort'),
(851603,8516,230121,0,2,100,1,1000,1000,2000,3000,851603,0,0,'Belnistrasz - Fireball every 2-3 s (first after 1 s)'),
(851604,8516,230121,0,2,100,1,6000,6000,10000,15000,851604,0,0,'Belnistrasz - Frost Nova every 10-15 s (first after 6 s)'),
(851605,8516,230121,0,0,100,1,5000,5000,5000,5000,851605,0,0,'Belnistrasz - +100 health every 5 s (in combat)'),
(851606,8516,230121,1,0,100,1,5000,5000,5000,5000,851606,0,0,'Belnistrasz - +100 health every 5 s (out of combat)'),
(851607,8516,230121,4,1,100,0,0,0,0,0,851607,0,0,'Belnistrasz - hit during the ritual: one of two lines to the attacker'),
(851608,8516,129042,1,0,100,2176,5000,5000,5000,5000,851608,0,0,'Belnistrasz - the escort\'s lost check: 1 s after the start, then every 5 s, out of combat only (esc:28, :308-327)');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (1468601,734901,735101,851601,851602,851603,851604,851605,851606,851607,851608);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1468601,0,0,15,8105,0,0,0,0,0,1,8,0,0,0,0,0,0,0,0,0,'Lady Falther\'ess - Mind Blast'),
(734901,0,0,37,1,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Tomb Fiend - one more (slot 1)'),
(734901,0,1,39,734950,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'Tomb Fiend - the gong waves read the count'),
(735101,0,0,37,1,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Tomb Reaver - one more (slot 1)'),
(735101,0,1,39,734950,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'Tomb Reaver - the gong waves read the count'),
(851601,0,0,0,0,0,0,0,0,0,0,0,851671,0,0,0,0,0,0,0,0,'Belnistrasz - "Okay, here we go..."'),
(851601,0,1,20,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,'stops'),
(851601,0,2,34,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'home on the spot (an evade comes back here)'),
(851601,0,3,39,851620,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'the ritual (the C++ phases 0-10)'),
(851602,0,0,62,851601,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the escort ends in success'),
(851602,0,1,4,147,2,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'questgiver again (the C++ sets it before DisappearAndDie)'),
(851602,0,2,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'disappears (back at his respawn, a week on)'),
(851603,0,0,15,9053,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,'Fireball on his victim'),
(851604,0,0,15,11831,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,'Frost Nova on his victim'),
(851605,0,0,94,100,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'+100 health (never past the maximum)'),
(851606,0,0,94,100,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'+100 health (never past the maximum)'),
(851607,0,0,0,0,0,0,0,0,0,0,0,851672,851673,0,0,0,0,0,0,0,'Belnistrasz - one of his two aggro lines'),
(851607,0,1,106,1,4,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Belnistrasz - held for the ritual: no target, no turning, no evade (esc:91-97, :170-247)'),
(851608,0,0,62,851601,0,0,0,851601,0,23,16,0,0,0,0,0,0,0,0,10129058,'Belnistrasz - the starter or his group lost: the escort fails (esc:311-321)'),
(851608,0,1,115,851608,5001,0,0,0,0,0,0,0,0,0,0,0,0,0,0,129042,'Belnistrasz - the next lost check in 5 s (esc:323)');
DELETE FROM `creature_movement_template` WHERE (`entry`=8516 AND `point`=1) OR (`entry`=8516 AND `point`=10) OR (`entry`=8516 AND `point`=11) OR (`entry`=8516 AND `point`=12) OR (`entry`=8516 AND `point`=13) OR (`entry`=8516 AND `point`=14) OR (`entry`=8516 AND `point`=15) OR (`entry`=8516 AND `point`=16) OR (`entry`=8516 AND `point`=17) OR (`entry`=8516 AND `point`=18) OR (`entry`=8516 AND `point`=19) OR (`entry`=8516 AND `point`=2) OR (`entry`=8516 AND `point`=20) OR (`entry`=8516 AND `point`=21) OR (`entry`=8516 AND `point`=22) OR (`entry`=8516 AND `point`=23) OR (`entry`=8516 AND `point`=24) OR (`entry`=8516 AND `point`=25) OR (`entry`=8516 AND `point`=3) OR (`entry`=8516 AND `point`=4) OR (`entry`=8516 AND `point`=5) OR (`entry`=8516 AND `point`=6) OR (`entry`=8516 AND `point`=7) OR (`entry`=8516 AND `point`=8) OR (`entry`=8516 AND `point`=9);
INSERT INTO `creature_movement_template` (`entry`,`point`,`position_x`,`position_y`,`position_z`,`orientation`,`waittime`,`wander_distance`,`script_id`,`path_id`) VALUES
(8516,1,2603.179931640625,725.2589721679688,54.69269943237305,100,0,0,0,0),
(8516,10,2488.070068359375,802.4550170898438,42.9833984375,100,0,0,0,0),
(8516,11,2486.639892578125,826.6489868164062,43.63629913330078,100,0,0,0,0),
(8516,12,2492.639892578125,835.166015625,45.1427001953125,100,0,0,0,0),
(8516,13,2505.02001953125,847.5640258789062,47.64870071411133,100,0,0,0,0),
(8516,14,2538.9599609375,877.3619995117188,47.6781005859375,100,0,0,0,0),
(8516,15,2546.070068359375,885.6719970703125,47.67890167236328,100,0,0,0,0),
(8516,16,2548.02001953125,897.583984375,47.727699279785156,100,0,0,0,0),
(8516,17,2544.2900390625,909.1160278320312,46.2505989074707,100,0,0,0,0),
(8516,18,2523.60009765625,920.3060302734375,45.871700286865234,100,0,0,0,0),
(8516,19,2522.68994140625,933.5460205078125,47.576900482177734,100,0,0,0,0),
(8516,2,2587.1298828125,734.3920288085938,55.23099899291992,100,0,0,0,0),
(8516,20,2531.6298828125,959.8930053710938,49.41109848022461,100,0,0,0,0),
(8516,21,2540.22998046875,973.3380126953125,50.12409973144531,100,0,0,0,0),
(8516,22,2547.2099609375,977.489013671875,49.97589874267578,100,0,0,0,0),
(8516,23,2558.75,969.2429809570312,50.73529815673828,100,0,0,0,0),
(8516,24,2575.60009765625,950.1380004882812,52.84600067138672,100,3000,0,0,0),
(8516,25,2575.60009765625,950.1380004882812,52.84600067138672,100,0,0,0,0),
(8516,3,2570.68994140625,753.572021484375,54.58549880981445,100,0,0,0,0),
(8516,4,2558.510009765625,747.6599731445312,54.44820022583008,100,0,0,0,0),
(8516,5,2544.22998046875,772.9240112304688,47.925498962402344,100,0,0,0,0),
(8516,6,2530.080078125,797.4749755859375,45.970001220703125,100,0,0,0,0),
(8516,7,2521.830078125,799.1270141601562,44.30609893798828,100,0,0,0,0),
(8516,8,2502.610107421875,789.2219848632812,39.50740051269531,100,0,0,0,0),
(8516,9,2495.25,789.406005859375,39.499000549316406,100,0,0,0,0);
DELETE FROM `event_scripts` WHERE `id` IN (3130);
INSERT INTO `event_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(3130,0,0,37,1,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Gong - one more (slot 1)'),
(3130,0,1,39,734950,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'Gong - the gong waves read the count');
DELETE FROM `generic_scripts` WHERE `id` IN (734950,734951,851620,851621,851622,851623,851624,851625,851626,851627,851628,851629,851630,851631);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(734950,0,0,4,9,16,2,0,32045,0,14,18,0,0,0,0,0,0,0,0,129009,'Gong - usable again (9)'),
(734950,0,1,4,9,16,2,0,32045,0,14,18,0,0,0,0,0,0,0,0,129014,'Gong - usable again (14)'),
(734950,0,2,4,9,16,1,0,32045,0,14,18,0,0,0,0,0,0,0,0,129001,'Gong - locked (1)'),
(734950,0,3,10,7349,0,0,0,0,0,0,16,1,734951,-1,7,2502.639892578125,844.1400146484375,46.895999908447266,0.6330000162124634,129001,'Gong waves - a Tomb Fiend at (2503, 844)'),
(734950,0,4,10,7349,0,0,0,0,0,0,16,196609,734951,-1,7,2502.639892578125,844.1400146484375,46.895999908447266,5,129001,'Gong waves - a Tomb Fiend near (2503, 844)'),
(734950,0,5,10,7349,0,0,0,0,0,0,16,196609,734951,-1,7,2502.639892578125,844.1400146484375,46.895999908447266,5,129001,'Gong waves - a Tomb Fiend near (2503, 844)'),
(734950,0,6,10,7349,0,0,0,0,0,0,16,196609,734951,-1,7,2502.639892578125,844.1400146484375,46.895999908447266,5,129001,'Gong waves - a Tomb Fiend near (2503, 844)'),
(734950,0,7,10,7349,0,0,0,0,0,0,16,196609,734951,-1,7,2546.330078125,887.4550170898438,47.689998626708984,5,129001,'Gong waves - a Tomb Fiend near (2546, 887)'),
(734950,0,8,10,7349,0,0,0,0,0,0,16,196609,734951,-1,7,2546.330078125,887.4550170898438,47.689998626708984,5,129001,'Gong waves - a Tomb Fiend near (2546, 887)'),
(734950,0,9,10,7349,0,0,0,0,0,0,16,196609,734951,-1,7,2546.330078125,887.4550170898438,47.689998626708984,5,129001,'Gong waves - a Tomb Fiend near (2546, 887)'),
(734950,0,10,10,7349,0,0,0,0,0,0,16,196609,734951,-1,7,2546.330078125,887.4550170898438,47.689998626708984,5,129001,'Gong waves - a Tomb Fiend near (2546, 887)'),
(734950,0,11,4,9,16,1,0,32045,0,14,18,0,0,0,0,0,0,0,0,129010,'Gong - locked (10)'),
(734950,0,12,10,7351,0,0,0,0,0,0,16,1,734951,-1,7,2502.639892578125,844.1400146484375,46.895999908447266,0.6330000162124634,129010,'Gong waves - a Tomb Reaver at (2503, 844)'),
(734950,0,13,10,7351,0,0,0,0,0,0,16,196609,734951,-1,7,2502.639892578125,844.1400146484375,46.895999908447266,5,129010,'Gong waves - a Tomb Reaver near (2503, 844)'),
(734950,0,14,10,7351,0,0,0,0,0,0,16,196609,734951,-1,7,2546.330078125,887.4550170898438,47.689998626708984,5,129010,'Gong waves - a Tomb Reaver near (2546, 887)'),
(734950,0,15,10,7351,0,0,0,0,0,0,16,196609,734951,-1,7,2546.330078125,887.4550170898438,47.689998626708984,5,129010,'Gong waves - a Tomb Reaver near (2546, 887)'),
(734950,0,16,4,9,16,1,0,32045,0,14,18,0,0,0,0,0,0,0,0,129015,'Gong - locked (15)'),
(734950,0,17,10,7355,0,0,0,0,0,0,16,1,734951,-1,7,2502.639892578125,844.1400146484375,46.895999908447266,0.6330000162124634,129015,'Gong waves - Tuten\'kash at (2503, 844)'),
(734951,0,0,3,3,0,1,2,0,0,0,16,0,0,0,0,2533.47998046875,870.02001953125,47.678001403808594,5,0,'Gong wave - runs to the gong, then wanders back as its template does'),
(851620,1,0,106,1,4,0,0,0,0,0,16,0,0,0,0,0,0,0,0,10129053,'held if a fight is on already: no target, no turning, no evade until the finish'),
(851620,1,1,42,0,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,129042,'no melee (the C++ refuses AttackStart while it runs)'),
(851620,1,2,43,0,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,129042,'no combat movement'),
(851620,1,3,44,1,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,129042,'phase 1: the ritual (no spells, the aggro line)'),
(851620,1,4,15,12774,0,0,0,0,0,0,20,0,0,0,0,0,0,0,0,129042,'Idol Shutdown on himself'),
(851620,2,0,39,851621,851622,851623,0,0,0,0,16,34,33,33,0,0,0,0,0,129042,'a spawner at one of three places, at random'),
(851620,41,0,39,851621,851622,851623,0,0,0,0,16,34,33,33,0,0,0,0,0,129042,'a spawner at one of three places, at random'),
(851620,61,0,0,1,0,0,0,0,0,0,16,851674,0,0,0,0,0,0,0,129042,'Belnistrasz - "Three minutes left..."'),
(851620,81,0,39,851621,851622,851623,0,0,0,0,16,34,33,33,0,0,0,0,0,129042,'a spawner at one of three places, at random'),
(851620,121,0,39,851621,851622,851623,0,0,0,0,16,34,33,33,0,0,0,0,0,129042,'a spawner at one of three places, at random'),
(851620,121,1,0,1,0,0,0,0,0,0,16,851675,0,0,0,0,0,0,0,129042,'Belnistrasz - "Just two minutes to go!..."'),
(851620,161,0,39,851621,851622,851623,0,0,0,0,16,34,33,33,0,0,0,0,0,129042,'a spawner at one of three places, at random'),
(851620,181,0,0,1,0,0,0,0,0,0,16,851676,0,0,0,0,0,0,0,129042,'Belnistrasz - "One more minute!..."'),
(851620,221,0,39,851624,851625,851626,0,0,0,0,16,34,33,33,0,0,0,0,0,129042,'a spawner at one of three places, at random: Plaguemaw'),
(851620,241,0,0,1,0,0,0,0,0,0,16,851677,0,0,0,0,0,0,0,129042,'Belnistrasz - "That\'s it -- we made it!..."'),
(851620,244,0,7,3525,0,2,0,851601,0,23,16,0,0,0,0,0,0,0,0,129042,'Extinguishing the Idol - credit for the group'),
(851620,244,1,14,12774,0,0,0,0,0,0,20,0,0,0,0,0,0,0,0,129042,'Idol Shutdown off'),
(851620,244,2,76,152097,3600,0,0,0,0,0,16,0,0,0,0,2577.199951171875,947.0780029296875,53.167598724365234,2.3561899662017822,129042,'the brazier (152097) stands for an hour'),
(851620,244,3,81,32029,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,129042,'the idol fire 151951 (guid 32029) out (back at its own respawn)'),
(851620,244,4,81,32031,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,129042,'the idol fire 151973 (guid 32031) out (back at its own respawn)'),
(851620,244,5,81,32027,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,129042,'the idol fire 151952 (guid 32027) out (back at its own respawn)'),
(851620,244,6,81,32030,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,129042,'the idol fire 151952 (guid 32030) out (back at its own respawn)'),
(851620,244,7,106,0,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,129042,'the hold released (a no-op if none): he fights or evades again'),
(851620,244,8,44,0,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,129042,'phase 0'),
(851620,244,9,42,1,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,129042,'melee back'),
(851620,244,10,43,1,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,129042,'combat movement back'),
(851620,244,11,60,2,24,0,0,0,0,0,16,0,0,0,0,0,0,0,0,129042,'walks on to WP25'),
(851620,247,0,62,851601,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,129042,'the escort ends in success (if WP25 has not)'),
(851620,247,1,4,147,2,1,0,0,0,0,16,0,0,0,0,0,0,0,0,129042,'questgiver again'),
(851620,247,2,18,0,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,129042,'disappears (back at his respawn, a week on)'),
(851621,0,0,10,8611,10000,0,0,0,0,0,16,0,851627,-1,3,2582.7900390625,954.3920288085938,52.48210144042969,3.7873599529266357,129042,'the spawner at (2583, 954) for a wave'),
(851622,0,0,10,8611,10000,0,0,0,0,0,16,0,851627,-1,3,2569.419921875,956.3800048828125,52.27320098876953,5.427969932556152,129042,'the spawner at (2569, 956) for a wave'),
(851623,0,0,10,8611,10000,0,0,0,0,0,16,0,851627,-1,3,2570.6201171875,942.3930053710938,53.74330139160156,0.7155799865722656,129042,'the spawner at (2571, 942) for a wave'),
(851624,0,0,10,8611,10000,0,0,0,0,0,16,0,851628,-1,3,2582.7900390625,954.3920288085938,52.48210144042969,3.7873599529266357,129042,'the spawner at (2583, 954) for Plaguemaw'),
(851625,0,0,10,8611,10000,0,0,0,0,0,16,0,851628,-1,3,2569.419921875,956.3800048828125,52.27320098876953,5.427969932556152,129042,'the spawner at (2569, 956) for Plaguemaw'),
(851626,0,0,10,8611,10000,0,0,0,0,0,16,0,851628,-1,3,2570.6201171875,942.3930053710938,53.74330139160156,0.7155799865722656,129042,'the spawner at (2571, 942) for Plaguemaw'),
(851627,0,0,10,7333,60000,0,0,0,0,0,16,458752,851629,-1,4,2,0,0,0,0,'a Withered Battle Boar'),
(851627,0,1,10,7333,60000,0,0,0,0,0,16,458752,851629,-1,4,2,0,0,0,0,'a Withered Battle Boar'),
(851627,0,2,10,7329,60000,0,0,0,0,0,16,458752,851629,-1,4,2,0,0,0,0,'a Withered Quilguard'),
(851627,0,3,10,7335,60000,0,0,0,0,0,16,458752,851629,-1,4,2,0,0,0,0,'a Death\'s Head Geomancer'),
(851628,0,0,10,7356,60000,0,0,0,0,0,16,0,0,-1,4,0,0,0,0,0,'Plaguemaw the Rotting (where the spawner stands)'),
(851629,0,0,26,0,0,0,0,15,0,26,16,0,0,0,0,0,0,0,0,0,'attacks the nearest hostile player within 15 yd'),
(851629,0,1,75,100,0,0,0,15,0,26,16,0,0,0,0,0,0,0,0,0,'+100 threat on that player'),
(851630,0,0,70,3525,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Extinguishing the Idol - failed for the group'),
(851630,0,1,4,147,2,1,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'questgiver again'),
(851630,0,2,14,12774,0,0,0,0,0,0,20,0,0,0,0,0,0,0,0,1000,'Idol Shutdown off'),
(851630,0,3,18,0,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,1000,'disappears if alive (back at his respawn)'),
(851631,0,0,63,851601,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'a group member joins the escort');
DELETE FROM `gossip_menu` WHERE (`entry`=869600 AND `text_id`=2113) OR (`entry`=869601 AND `text_id`=2114) OR (`entry`=869602 AND `text_id`=2115);
INSERT INTO `gossip_menu` (`entry`,`text_id`,`script_id`,`condition_id`) VALUES
(869600,2113,0,129036),
(869601,2114,0,0),
(869602,2115,0,0);
DELETE FROM `gossip_menu_option` WHERE (`menu_id`=869600 AND `id`=0) OR (`menu_id`=869600 AND `id`=1);
INSERT INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
(869600,0,0,'Teach me the cooking recipe',0,1,1,869601,0,869601,0,0,NULL,0,129032),
(869600,1,0,'Teach me the alchemy recipe',0,1,1,869602,0,869602,0,0,NULL,0,129035);
DELETE FROM `gossip_scripts` WHERE `id` IN (869601,869602);
INSERT INTO `gossip_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(869601,0,0,15,13029,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Henry Stern - the cooking recipe: the recipe on the player'),
(869602,0,0,15,13030,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Henry Stern - the alchemy recipe: the recipe on the player');
DELETE FROM `instance_data_slot` WHERE (`map`=129 AND `slot`=1);
INSERT INTO `instance_data_slot` (`map`,`slot`,`flags`,`name`) VALUES
(129,1,4,'the gong: waves rung and their dead (1, 9, 10, 14, 15)');
DELETE FROM `quest_start_scripts` WHERE `id` IN (3525);
INSERT INTO `quest_start_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(3525,0,0,32,230121,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over if his C++ runs'),
(3525,0,1,32,129042,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over if he walks already'),
(3525,0,2,0,0,0,0,0,0,0,0,0,851670,0,0,0,0,0,0,0,0,'Belnistrasz - "All right, stay close..." to the player'),
(3525,0,3,22,250,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'faction 250 (escort, neutral, active)'),
(3525,0,4,4,147,2,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'no npc flags while he walks'),
(3525,0,5,25,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'walks'),
(3525,0,6,61,851601,1800,0,0,0,0,0,0,0,0,230130,851630,0,0,0,0,0,'the escort: 30 min, no end by itself, fails when he dies, the lost check is event 851608'),
(3525,0,7,90,851631,0,0,0,0,0,0,1,100,0,0,0,0,0,0,0,0,'the starter and the group joined to the escort'),
(3525,0,8,60,2,0,2500,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'walks (the template of his entry, from the start, 2.5 s on)'),
(3525,0,9,115,851608,1001,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the first lost check 1 s after the start (esc:28)');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(129001,34,1,1,0,0,0),
(509001,43,0,0,0,0,2);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (7349,7351,8516,14686) AND `ai_name`='';
UPDATE `creature_template` SET `gossip_menu_id`=869600 WHERE `entry` IN (8696) AND `gossip_menu_id`=0;
UPDATE `quest_template` SET `StartScript`=3525 WHERE `entry` IN (3525) AND `StartScript`=0;
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(230130,1025,1,0,0,0,0);
