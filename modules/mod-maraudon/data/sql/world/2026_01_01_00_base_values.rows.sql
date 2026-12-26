-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
DELETE FROM `creature_ai_scripts` WHERE `id`=1353302;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1353302,0,0,37,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,10349018,'Spewed Larva - Set Instance Data'),
(1353302,0,1,39,1353303,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,349002,'Spewed Larva - back in 4 s while the spewer works (A7)');
DELETE FROM `conditions` WHERE `condition_entry` IN (10349018,349006,349008,349010,349011,349013,349014,349015);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(10349018,-1,349002,429055,0,0,0),
(349006,36,1371601,0,0,0,0),
(349008,1025,4,100,7046,0,0),
(349010,-1,999,349008,0,0,0),
(349011,-2,230130,349010,0,0,0),
(349013,50,1371690,122,0,0,0),
(349014,9,7046,1,0,0,2),
(349015,-1,230000,349014,0,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (1220101,1220102,1220103,1220104,1220105,1220301,1220302,1220303,1222501,1222502,1222503,1222504,1222505,1328201,1328202,1328203,1328204,1353304,1371601,1371602,1371604,1371605,1371606,1371607,1371614);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(1220101,12201,0,0,0,100,1,8000,8000,14000,14000,1220101,0,0,'Princess Theradras - Dust Field'),
(1220102,12201,0,0,0,100,1,2000,2000,10000,10000,1220102,0,0,'Princess Theradras - Boulder on a random attacker'),
(1220103,12201,0,0,0,100,1,23000,23000,20000,20000,1220103,0,0,'Princess Theradras - Repulsive Gaze on its victim'),
(1220104,12201,0,0,0,100,1,5000,5000,18000,18000,1220104,0,0,'Princess Theradras - Thrash'),
(1220105,12201,0,6,0,100,0,0,0,0,0,1220105,0,0,'Princess Theradras - Zaetar\'s Spirit'),
(1220301,12203,0,0,0,100,1,8000,8000,15000,15000,1220301,0,0,'Landslide - Knock Away on its victim'),
(1220302,12203,0,0,0,100,1,2000,2000,8000,8000,1220302,0,0,'Landslide - Trample'),
(1220303,12203,0,2,0,100,1,49,0,60000,60000,1220303,0,0,'Landslide - Landslide under half health, every minute'),
(1222501,12225,349003,11,0,100,1,0,0,0,0,1222501,0,0,'Celebras the Cursed - the Redeemed hidden while he lives'),
(1222502,12225,0,6,0,100,0,0,0,0,0,1222502,0,0,'Celebras the Cursed - done; the Redeemed appears'),
(1222503,12225,0,0,0,100,1,8000,8000,8000,8000,1222503,0,0,'Celebras the Cursed - Wrath on a random attacker'),
(1222504,12225,0,0,0,100,1,2000,2000,20000,20000,1222504,0,0,'Celebras the Cursed - Entangling Roots on its victim'),
(1222505,12225,0,0,0,100,1,30000,30000,20000,20000,1222505,0,0,'Celebras the Cursed - Corrupt Forces'),
(1328201,13282,0,0,2,100,9,7000,7000,9000,9000,1328201,0,0,'Noxxion - Toxic Volley on its victim'),
(1328202,13282,0,0,2,100,9,16000,16000,12000,12000,1328202,0,0,'Noxxion - Uppercut on its victim'),
(1328203,13282,0,0,2,100,1,19000,19000,40000,40000,1328203,0,0,'Noxxion - his spawn, and he stands aside'),
(1328204,13282,0,6,0,100,0,0,0,0,0,1328204,0,0,'Noxxion - himself again as he dies'),
(1353304,13533,532000,11,0,100,1,0,0,0,0,1353304,0,0,'Spewed Larva - gone as it spawns once the spewer is disarmed'),
(1371601,13716,349006,29,0,100,1,2,0,0,0,1371601,0,0,'Celebras the Redeemed - waypoint 0 reached: faces 5.342, home on the spot'),
(1371602,13716,349006,29,0,100,1,2,1,0,0,1371602,0,0,'Celebras the Redeemed - waypoint 1 reached: says 8953, walks'),
(1371604,13716,349006,29,0,100,1,2,3,0,0,1371604,0,0,'Celebras the Redeemed - waypoint 3 reached: says 8954 to the player; the tome comes'),
(1371605,13716,349006,29,0,100,1,2,4,0,0,1371605,0,0,'Celebras the Redeemed - waypoint 4 reached: waits for the tome, facing 3.009'),
(1371606,13716,349006,29,0,100,1,2,5,0,0,1371606,0,0,'Celebras the Redeemed - waypoint 5 reached: the aura: shown for 6 min, he says 8949'),
(1371607,13716,349006,29,0,100,1,2,6,0,0,1371607,0,0,'Celebras the Redeemed - waypoint 6 reached: says 8955, uses the creator: the staff is whole'),
(1371614,13716,349006,29,0,100,1,2,13,0,0,1371614,0,0,'Celebras the Redeemed - waypoint 13 reached: the end of the escort');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (1220101,1220102,1220103,1220104,1220105,1220301,1220302,1220303,1222501,1222502,1222503,1222504,1222505,1328201,1328202,1328203,1328204,1353304,1371601,1371602,1371604,1371605,1371606,1371607,1371614);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1220101,0,0,15,21909,0,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Princess Theradras - Dust Field'),
(1220102,0,0,15,21832,0,0,0,0,0,4,16,0,0,0,0,0,0,0,0,0,'Princess Theradras - Boulder on a random attacker'),
(1220103,0,0,15,21869,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,'Princess Theradras - Repulsive Gaze on its victim'),
(1220104,0,0,15,3391,0,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Princess Theradras - Thrash'),
(1220105,0,0,10,12238,600000,0,0,0,0,0,0,0,0,-1,3,28.066999435424805,61.875,-123.40499877929688,4.670000076293945,0,'Princess Theradras - Zaetar\'s Spirit for 10 min'),
(1220301,0,0,15,18670,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,'Landslide - Knock Away on its victim'),
(1220302,0,0,15,5568,0,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Landslide - Trample'),
(1220303,0,0,5,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Landslide - casting stopped for Landslide'),
(1220303,0,1,15,21808,0,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Landslide - Landslide'),
(1222501,0,0,39,1222550,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'Celebras the Redeemed - hidden, a second on'),
(1222502,0,0,37,1,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Celebras the Cursed - slot 1 done'),
(1222502,0,1,71,0,0,0,0,55105,0,11,2,0,0,0,0,0,0,0,0,0,'Celebras the Redeemed - there now'),
(1222503,0,0,15,21807,0,0,0,0,0,4,16,0,0,0,0,0,0,0,0,0,'Celebras the Cursed - Wrath on a random attacker'),
(1222504,0,0,15,12747,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,'Celebras the Cursed - Entangling Roots on its victim'),
(1222505,0,0,5,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Celebras the Cursed - casting stopped for Corrupt Forces'),
(1222505,0,1,15,21968,0,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Celebras the Cursed - Corrupt Forces'),
(1328201,0,0,15,21687,0,0,0,0,0,1,8,0,0,0,0,0,0,0,0,0,'Noxxion - Toxic Volley on its victim'),
(1328202,0,0,15,22916,0,0,0,0,0,1,8,0,0,0,0,0,0,0,0,0,'Noxxion - Uppercut on its victim'),
(1328203,0,0,5,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Noxxion - casting stopped'),
(1328203,0,1,44,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Noxxion - aside (phase 1)'),
(1328203,0,2,22,35,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Noxxion - friendly while aside'),
(1328203,0,3,4,46,33554432,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Noxxion - not selectable while aside'),
(1328203,0,4,23,11686,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Noxxion - his other shape while aside'),
(1328203,0,5,10,13456,90000,0,0,0,0,0,0,589824,0,1,2,8,0,0,0,0,'Noxxion - a Noxxion\'s Spawn within 8 yd (1 of 5), at his victim'),
(1328203,0,6,10,13456,90000,0,0,0,0,0,0,589824,0,1,2,8,0,0,0,0,'Noxxion - a Noxxion\'s Spawn within 8 yd (2 of 5), at his victim'),
(1328203,0,7,10,13456,90000,0,0,0,0,0,0,589824,0,1,2,8,0,0,0,0,'Noxxion - a Noxxion\'s Spawn within 8 yd (3 of 5), at his victim'),
(1328203,0,8,10,13456,90000,0,0,0,0,0,0,589824,0,1,2,8,0,0,0,0,'Noxxion - a Noxxion\'s Spawn within 8 yd (4 of 5), at his victim'),
(1328203,0,9,10,13456,90000,0,0,0,0,0,0,589824,0,1,2,8,0,0,0,0,'Noxxion - a Noxxion\'s Spawn within 8 yd (5 of 5), at his victim'),
(1328203,0,10,39,1328203,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'Noxxion - back in 15 s'),
(1328204,0,0,23,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Noxxion - demorph'),
(1328204,0,1,22,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Noxxion - his own faction'),
(1328204,0,2,4,46,33554432,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Noxxion - selectable'),
(1353304,0,0,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Spewed Larva - no spewer, no larva'),
(1371601,0,0,35,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5.342043876647949,0,'Celebras the Redeemed - faces 5.342'),
(1371601,0,1,34,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Celebras the Redeemed - home on the spot'),
(1371602,0,0,0,0,0,0,0,0,0,0,0,8953,0,0,0,0,0,0,0,0,'Celebras the Redeemed - "For so long I have drifted in my cursed form. You have freed"'),
(1371602,0,1,25,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Celebras the Redeemed - walks'),
(1371604,0,0,0,0,0,0,0,1371601,0,23,16,8954,0,0,0,0,0,0,0,0,'Celebras the Redeemed - "Please do as I instruct you, $n."'),
(1371604,0,1,39,1371620,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'Celebras the Redeemed - the tome sequence (the C++ phases 2-4)'),
(1371605,0,0,20,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,'Celebras the Redeemed - stops'),
(1371605,0,1,35,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,3.0094120502471924,0,'Celebras the Redeemed - faces 3.009'),
(1371605,0,2,34,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Celebras the Redeemed - home on the spot (an evade comes back here)'),
(1371606,0,0,9,1262070,360,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'The DB aura (guid 1262070) - shown for 6 min'),
(1371606,0,1,0,0,0,0,0,0,0,0,0,8949,0,0,0,0,0,0,0,0,'Celebras the Redeemed - "Shal myrinan ishnu daldorah..."'),
(1371607,0,0,0,0,0,0,0,0,0,0,0,8955,0,0,0,0,0,0,0,0,'Celebras the Redeemed - "My scepter will once again become whole!"'),
(1371607,0,1,13,0,0,0,0,32917,0,14,0,0,0,0,0,0,0,0,0,0,'Doodad_MaraudonStaffCreator01 (guid 32917) - used'),
(1371614,0,0,62,1371601,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Celebras the Redeemed - the escort ends in success');
DELETE FROM `creature_movement_template` WHERE (`entry`=13716 AND `point`=1) OR (`entry`=13716 AND `point`=10) OR (`entry`=13716 AND `point`=11) OR (`entry`=13716 AND `point`=12) OR (`entry`=13716 AND `point`=13) OR (`entry`=13716 AND `point`=14) OR (`entry`=13716 AND `point`=2) OR (`entry`=13716 AND `point`=3) OR (`entry`=13716 AND `point`=4) OR (`entry`=13716 AND `point`=5) OR (`entry`=13716 AND `point`=6) OR (`entry`=13716 AND `point`=7) OR (`entry`=13716 AND `point`=8) OR (`entry`=13716 AND `point`=9);
INSERT INTO `creature_movement_template` (`entry`,`point`,`position_x`,`position_y`,`position_z`,`orientation`,`waittime`,`wander_distance`,`script_id`,`path_id`) VALUES
(13716,1,653.7100219726562,86.3499984741211,-86.84950256347656,100,0,0,0,0),
(13716,10,649.3369750976562,65.66169738769531,-86.74349975585938,100,3000,0,0,0),
(13716,11,655.7020263671875,67.1958999633789,-86.82839965820312,100,0,0,0,0),
(13716,12,657.9019775390625,80.61389923095703,-86.83360290527344,100,0,0,0,0),
(13716,13,653.7100219726562,86.3499984741211,-86.84950256347656,100,0,0,0,0),
(13716,14,651.822998046875,88.48629760742188,-86.85420227050781,100,0,0,0,0),
(13716,2,654.18798828125,85.7842025756836,-86.84829711914062,100,8000,0,0,0),
(13716,3,657.9019775390625,80.61389923095703,-86.83360290527344,100,0,0,0,0),
(13716,4,657.2139892578125,73.26000213623047,-86.82959747314453,100,0,0,0,0),
(13716,5,656.6300048828125,73.29940032958984,-86.82959747314453,100,3000,0,0,0),
(13716,6,653.7269897460938,73.84619903564453,-85.87000274658203,100,4000,0,0,0),
(13716,7,656.6300048828125,73.29940032958984,-86.82959747314453,100,0,0,0,0),
(13716,8,655.7020263671875,67.1958999633789,-86.82839965820312,100,0,0,0,0),
(13716,9,648.5269775390625,65.12640380859375,-86.76309967041016,100,0,0,0,0);
DELETE FROM `gameobject` WHERE `guid` IN (1371690);
INSERT INTO `gameobject` (`guid`,`id`,`map`,`position_x`,`position_y`,`position_z`,`orientation`,`rotation0`,`rotation1`,`rotation2`,`rotation3`,`spawntimesecsmin`,`spawntimesecsmax`,`animprogress`,`state`,`spawn_flags`,`visibility_mod`,`patch_min`,`patch_max`) VALUES
(1371690,178965,349,652.1749877929688,74.06900024414062,-85.3343276977539,5.66349983215332,0,0,0.30490899085998535,-0.9523820281028748,-60,-60,100,1,0,0,0,10);
DELETE FROM `gameobject_scripts` WHERE `id` IN (1371690);
INSERT INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1371690,0,0,32,349015,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Incantation of Celebras - over if his C++ runs or the quest is not open'),
(1371690,0,1,0,0,0,0,0,0,0,0,0,8949,0,0,0,0,0,0,0,0,'The reader - "Shal myrinan ishnu daldorah..."'),
(1371690,0,2,81,1371690,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Incantation of Celebras (guid 1371690) - gone'),
(1371690,0,3,39,1371622,0,0,0,13716,40,10,22,100,0,0,0,0,0,0,0,0,'Celebras the Redeemed (the nearest within 40 yd) - walks on');
DELETE FROM `gameobject_spawn_state` WHERE (`guid`=32892 AND `ord`=0);
INSERT INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
(32892,0,532000,2,0,0,0,0,'Larva Spewer: destroyed once disarmed (0 = 3)');
DELETE FROM `gameobject_use_generic_script` WHERE (`entry`=178905 AND `script_id`=3490060);
INSERT INTO `gameobject_use_generic_script` (`entry`,`script_id`,`condition_id`,`flags`,`comment`) VALUES
(178905,3490060,43001,0,'Vylestem Vine (178905): healed with the vial (21885) and no instance_maraudon: taken off the map');
DELETE FROM `generic_scripts` WHERE `id` IN (1222550,1328203,1353303,1371620,1371621,1371622,1371623,1371624,3490060);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1222550,1,0,18,0,604800,0,0,55105,0,11,18,0,0,0,0,0,0,0,0,0,'Celebras the Redeemed - not there yet (7 days)'),
(1328203,15,0,22,14,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Noxxion - hostile again, 15 s on'),
(1328203,15,1,4,46,33554432,2,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Noxxion - selectable again'),
(1328203,15,2,23,11172,1,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Noxxion - his own shape again'),
(1328203,15,3,44,0,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Noxxion - back in the fight (phase 0)'),
(1353303,0,0,89,0,0,0,0,32892,0,14,16,0,0,0,0,0,0,0,0,43001,'Larva Spewer - the spewing, its custom animation (instance_maraudon.cpp:178)'),
(1353303,4,0,71,0,0,0,0,54127,0,11,18,0,0,0,0,0,0,0,0,0,'Spewed Larva - spewed again, 4 s on'),
(1371620,4,0,0,0,0,0,0,0,0,0,16,8950,0,0,0,0,0,0,0,349006,'Celebras the Redeemed - "Read this tome..."'),
(1371620,5,0,9,1371690,60,0,0,0,0,0,0,0,0,0,0,0,0,0,0,349006,'The tome (guid 1371690) - appears for 60 s'),
(1371620,6,0,0,0,0,0,0,0,0,0,16,8951,0,0,0,0,0,0,0,349013,'Celebras the Redeemed - begins to channel (the emote; not if the tome is read already)'),
(1371620,36,0,39,1371621,0,0,0,0,0,0,16,100,0,0,0,0,0,0,0,349013,'Celebras the Redeemed - nobody read it: the timeout'),
(1371621,0,0,81,1371690,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,349013,'The tome (guid 1371690) - gone'),
(1371621,0,1,69,1371601,0,0,0,0,0,0,0,-1,0,-1,-1,0,0,0,0,0,'The escort - no success script'),
(1371621,0,2,62,1371601,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'The escort - ends (with nothing to run)'),
(1371621,0,3,4,147,3,1,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Celebras the Redeemed - gossip and quests again'),
(1371621,0,4,18,0,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Celebras the Redeemed - disappears (back at his respawn)'),
(1371622,1,0,0,0,0,0,0,0,0,0,16,8948,0,0,0,0,0,0,0,349006,'Celebras the Redeemed - "Together, the two parts shall become one, once again."'),
(1371622,2,0,60,2,5,0,0,0,0,0,16,0,0,0,0,0,0,0,0,349006,'Celebras the Redeemed - walks on to WP5'),
(1371623,3,0,4,147,3,1,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Celebras the Redeemed - gossip and quests again'),
(1371623,3,1,7,7046,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'The Scepter of Celebras - credit for the player alone'),
(1371624,0,0,70,7046,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'The Scepter of Celebras - failed'),
(1371624,0,1,4,147,3,1,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Celebras the Redeemed - gossip and quests again'),
(1371624,0,2,18,0,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,1000,'Celebras the Redeemed - disappears if alive (back at his respawn)'),
(3490060,0,0,41,0,0,0,0,0,0,0,20,0,0,0,0,0,0,0,0,0,'Corrupted Vine - healed: off the map (instance_maraudon OnGameObjectCreate)');
DELETE FROM `quest_start_scripts` WHERE `id` IN (7046);
INSERT INTO `quest_start_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(7046,0,0,32,230121,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Celebras the Redeemed - over if his C++ runs'),
(7046,0,1,32,349006,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Celebras the Redeemed - over if he walks already'),
(7046,0,2,0,0,0,0,0,0,0,0,0,8952,0,0,0,0,0,0,0,0,'Celebras the Redeemed - "You wish to learn of the stone? Follow me."'),
(7046,0,3,25,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Celebras the Redeemed - runs'),
(7046,0,4,4,147,3,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Celebras the Redeemed - no npc flags while he walks'),
(7046,0,5,61,1371601,1800,0,0,0,0,0,0,0,1371623,349011,1371624,0,0,0,0,0,'Celebras the Redeemed - the escort: 30 min, ends at WP13, fails with him or the player'),
(7046,0,6,60,2,0,5000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Celebras the Redeemed - walks (the template of his entry, from the start, 5 s on)');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(230130,1025,1,0,0,0,0),
(429055,1063,0,0,0,0,0);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (12201,12203,12225,13282,13716) AND `ai_name`='';
UPDATE `quest_template` SET `StartScript`=7046 WHERE `entry` IN (7046) AND `StartScript`=0;
