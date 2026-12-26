-- The area triggers that do by rows what the module's C++ does. The core runs a trigger's rows before its C++
-- script, so they are only there with the C++ off.
REPLACE INTO `areatrigger_generic_script` (`trigger_id`,`script_id`,`condition_id`,`flags`,`comment`) VALUES
(4033,5317022,0,3,'C\'Thun\'s stomach, 4033, the stomach\'s ground: a punt creature (once at a time) (module off; no game master, no dead player)'),
(4034,5317023,0,3,'C\'Thun\'s stomach, 4034, the air above the knockback spot: the player to 4036 (module off; no game master, no dead player)'),
(4036,5317024,0,3,'C\'Thun\'s stomach, 4036, above the stomach: the knockback (module off; no game master, no dead player)'),
(4047,5310043,531765,3,'The twins\' trigger: the intro, once: not started yet (11 = 0; module off; no game master, no dead player)'),
(4052,5310042,0,3,'Sartura\'s trigger: she is pulled into the zone (module off; no game master, no dead player)');
-- The scripts those rows call, and the scripts those start.
DELETE FROM `generic_scripts` WHERE `id` IN (5310042,5310043,5317022,5317024);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5310042,0,0,32,429055,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Sartura trigger - the C++ owns the map: no more'),
(5310042,0,1,32,531027,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Sartura trigger - she is up or done: no more'),
(5310042,0,2,49,1,0,0,0,87648,0,11,18,0,0,0,0,0,0,0,0,0,'Battleguard Sartura - the zone into the fight'),
(5310043,0,0,32,429055,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Twins\' intro trigger - the C++ owns the map: no more'),
(5310043,0,1,32,531766,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Twins\' intro trigger - started already (11 != 0): no more'),
(5310043,0,2,37,11,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'The twins\' intro started (11 = 1)'),
(5310043,0,3,0,3,0,0,0,88072,0,11,18,531120,0,0,0,0,0,0,0,0,'The Master\'s Eye - emote'),
(5310043,2,4,35,1,0,0,0,88072,0,11,6,0,0,0,0,0,0,0,1.5700000524520874,0,'The Master\'s Eye - turns round'),
(5310043,3,5,28,0,0,0,0,88077,0,11,6,0,0,0,0,0,0,0,0,0,'Vek\'lor - rises'),
(5310043,3,6,28,0,0,0,0,88076,0,11,6,0,0,0,0,0,0,0,0,0,'Vek\'nilash - rises'),
(5310043,8,7,18,1,604800,0,0,88072,0,11,6,0,0,0,0,0,0,0,0,0,'The Master\'s Eye - gone'),
(5310043,8,8,0,1,0,0,0,88077,0,11,6,531121,0,0,0,0,0,0,0,0,'Vek\'lor - 1'),
(5310043,15,9,0,1,0,0,0,88076,0,11,6,531122,0,0,0,0,0,0,0,0,'Vek\'nilash - 2'),
(5310043,23,10,0,1,0,0,0,88077,0,11,6,531123,0,0,0,0,0,0,0,0,'Vek\'lor - 3'),
(5310043,26,11,0,1,0,0,0,88076,0,11,6,531124,0,0,0,0,0,0,0,0,'Vek\'nilash - 4'),
(5310043,29,12,0,1,0,0,0,88077,0,11,6,531125,0,0,0,0,0,0,0,0,'Vek\'lor - 5'),
(5310043,32,13,0,1,0,0,0,88076,0,11,6,531126,0,0,0,0,0,0,0,0,'Vek\'nilash - 6'),
(5317022,0,0,32,429055,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'C\'Thun\'s punt trigger - the C++ owns the map: no more'),
(5317022,0,1,32,14351,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'C\'Thun\'s punt trigger - a punt creature stands already (slot 13 = 1): no more'),
(5317022,0,2,37,13,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'C\'Thun\'s punt trigger - a punt creature stands (slot 13 = 1)'),
(5317022,0,3,10,15922,4000,0,0,0,0,0,16,0,0,-1,3,-8546.23046875,1987.6500244140625,-96.52069854736328,0,0,'C\'Thun\'s punt trigger - the punt creature (15922) at 4033 for 4 s'),
(5317024,0,0,32,429055,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'C\'Thun\'s knockback trigger - the C++ owns the map: no more'),
(5317024,0,1,32,33004,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'C\'Thun\'s knockback trigger - C\'Thun is done: the knockback is disabled'),
(5317024,0,2,39,5317025,0,0,0,0,0,0,16,100,0,0,0,0,0,0,0,0,'C\'Thun\'s knockback trigger - the exit trigger and its knockback'),
(5317024,0,3,114,1,2,0,0,0,0,0,16,0,0,0,0,0,0,0,0,531072,'C\'Thun\'s knockback trigger - in the stomach and knocked back (state 2)'),
(5317024,0,4,114,1,4,0,0,0,0,0,16,0,0,0,0,0,0,0,0,533386,'C\'Thun\'s knockback trigger - out and knocked back (state 4)');
