-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
UPDATE `gameobject` SET `spawn_flags`=1 WHERE `guid`=5022595;
UPDATE `gameobject` SET `spawn_flags`=1 WHERE `guid`=5022604;
UPDATE `gameobject` SET `spawn_flags`=1 WHERE `guid`=5022605;
UPDATE `gameobject` SET `spawn_flags`=1 WHERE `guid`=5022606;
UPDATE `gameobject` SET `spawn_flags`=1 WHERE `guid`=5022607;
UPDATE `gameobject` SET `spawn_flags`=1 WHERE `guid`=5022608;
UPDATE `gameobject` SET `spawn_flags`=1 WHERE `guid`=5025716;
UPDATE `gameobject` SET `spawn_flags`=1 WHERE `guid`=5025717;
UPDATE `gameobject` SET `spawn_flags`=1 WHERE `guid`=5025718;
UPDATE `gameobject` SET `spawn_flags`=1 WHERE `guid`=5025719;
UPDATE `gameobject` SET `spawn_flags`=1 WHERE `guid`=5025720;
UPDATE `gameobject` SET `spawn_flags`=1 WHERE `guid`=5025721;
UPDATE `gameobject` SET `spawn_flags`=1 WHERE `guid`=5025722;
UPDATE `gameobject` SET `spawn_flags`=1 WHERE `guid`=5025723;
UPDATE `gameobject` SET `spawn_flags`=1 WHERE `guid`=5025724;
UPDATE `gameobject` SET `spawn_flags`=1 WHERE `guid`=5025725;
UPDATE `gameobject` SET `spawn_flags`=1 WHERE `guid`=5025726;
UPDATE `gameobject` SET `spawn_flags`=1 WHERE `guid`=5025727;
UPDATE `gameobject` SET `spawn_flags`=1 WHERE `guid`=5025728;
UPDATE `gameobject` SET `spawn_flags`=1 WHERE `guid`=5025729;
UPDATE `gameobject` SET `spawn_flags`=1 WHERE `guid`=5025730;
UPDATE `gameobject` SET `spawn_flags`=1 WHERE `guid`=5025731;
UPDATE `gameobject` SET `spawn_flags`=1 WHERE `guid`=5025732;
UPDATE `gameobject` SET `spawn_flags`=1 WHERE `guid`=5025733;
UPDATE `gameobject` SET `spawn_flags`=1 WHERE `guid`=5025734;
UPDATE `gameobject_template` SET `type`=2, `data3`=4800040 WHERE `entry`=2020173;
DELETE FROM `broadcast_text` WHERE `entry` IN (4800042);
INSERT INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
(4800042,'Blow up the keg','Blow up the keg',0,0,0,0,0,0,0,0,0);
DELETE FROM `conditions` WHERE `condition_entry` IN (4800030,4800031,4800032,4800033,4800034,4800035,4800036);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(4800030,9,41677,1,0,0,0),
(4800031,9,41677,1,0,0,1),
(4800032,1071,0,48,0,0,2),
(4800033,1071,0,48,0,0,3),
(4800034,-2,4800031,4800032,0,0,0),
(4800035,-1,4800030,4800033,0,0,0),
(4800036,1071,1,2,1,0,3);
DELETE FROM `creature_ai_events` WHERE `id` IN (4800001,4800002,4800003,4800004,4800005);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(4800001,62162,0,38,0,100,128,0,0,0,0,4800001,0,0,'Duke Sherwood - the show timer'),
(4800002,62162,0,11,0,100,1,0,0,0,0,4800002,0,0,'Duke Sherwood - spawned'),
(4800003,62162,0,7,0,100,1024,0,0,0,0,4800003,0,0,'Duke Sherwood - evade'),
(4800004,62162,0,6,0,100,0,0,0,0,0,4800004,0,0,'Duke Sherwood - death'),
(4800005,62162,0,4,0,100,0,0,0,0,0,4800005,0,0,'Duke Sherwood - aggro');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (4800001,4800002,4800003,4800004,4800005);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(4800001,0,0,39,4800010,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'Duke Sherwood - the show is due'),
(4800002,0,0,21,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - an active object'),
(4800002,0,1,115,4800001,5400000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - the first show in 90 minutes'),
(4800002,0,2,39,4800009,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'Duke Sherwood - clean up'),
(4800003,0,0,115,4800001,5400000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - the next show in 90 minutes'),
(4800003,0,1,39,4800009,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'Duke Sherwood - clean up'),
(4800004,0,0,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - dead: no show runs'),
(4800005,0,0,106,1,4,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - attacks nobody');
DELETE FROM `gameobject_use_generic_script` WHERE (`entry`=2020173 AND `script_id`=4800052);
INSERT INTO `gameobject_use_generic_script` (`entry`,`script_id`,`condition_id`,`flags`,`comment`) VALUES
(2020173,4800052,4800034,2,'Dark Iron Gunpowder Keg - no gossip without the quest or while pending');
DELETE FROM `generic_scripts` WHERE `id` IN (4800009,4800010,4800011,4800012,4800013,4800014,4800015,4800016,4800017,4800018,4800019,4800021,4800022,4800023,4800024,4800025,4800026,4800027,4800028,4800029,4800051,4800052,4800053,4800080,4800081,4800082,4800083,4800084,4800085,4800086,4800087,4800088,4800089,4800090,4800091,4800092,4800093,4800094);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(4800009,0,0,68,4800019,2,62691,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - cleanup: despawn every 62691 of the map'),
(4800009,0,1,68,4800019,2,62692,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - cleanup: despawn every 62692 of the map'),
(4800009,0,2,68,4800019,2,62693,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - cleanup: despawn every 62693 of the map'),
(4800009,0,3,68,4800019,2,62694,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - cleanup: despawn every 62694 of the map'),
(4800009,0,4,68,4800019,2,62695,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - cleanup: despawn every 62695 of the map'),
(4800009,0,5,68,4800019,2,62696,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - cleanup: despawn every 62696 of the map'),
(4800009,0,6,68,4800019,2,62702,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - cleanup: despawn every 62702 of the map'),
(4800009,0,7,68,4800019,2,62703,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - cleanup: despawn every 62703 of the map'),
(4800009,0,8,68,4800019,2,62704,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - cleanup: despawn every 62704 of the map'),
(4800009,0,9,68,4800019,2,62705,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - cleanup: despawn every 62705 of the map'),
(4800009,0,10,107,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - cleanup: forget the winner'),
(4800009,0,11,107,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - cleanup: forget the defeated'),
(4800009,0,12,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - cleanup: no show runs'),
(4800009,0,13,114,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - cleanup: the jouster count back to 0'),
(4800010,0,0,39,4800011,4800016,0,0,0,0,0,0,20,80,0,0,0,0,0,0,0,'Duke Sherwood - pick a pairing'),
(4800011,0,0,114,0,48,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - a show runs'),
(4800011,0,1,10,62705,60000,0,0,0,0,0,4,2,4800017,-1,8,-7554.14990234375,1074.199951171875,50.00310134887695,5.452280044555664,0,'Duke Sherwood - summon the winner 62705'),
(4800011,0,2,10,62704,60000,0,0,0,0,0,4,2,4800018,-1,8,-7519.58984375,985.3400268554688,47.42430114746094,2.2423601150512695,0,'Duke Sherwood - summon the defeated 62704'),
(4800011,0,3,39,4800090,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'Duke Sherwood - the rest, after both summons ran their scripts'),
(4800012,0,0,114,0,48,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - a show runs'),
(4800012,0,1,10,62703,60000,0,0,0,0,0,4,2,4800017,-1,8,-7554.14990234375,1074.199951171875,50.00310134887695,5.452280044555664,0,'Duke Sherwood - summon the winner 62703'),
(4800012,0,2,10,62702,60000,0,0,0,0,0,4,2,4800018,-1,8,-7519.58984375,985.3400268554688,47.42430114746094,2.2423601150512695,0,'Duke Sherwood - summon the defeated 62702'),
(4800012,0,3,39,4800091,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'Duke Sherwood - the rest, after both summons ran their scripts'),
(4800013,0,0,114,0,48,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - a show runs'),
(4800013,0,1,10,62691,60000,0,0,0,0,0,4,2,4800017,-1,8,-7554.14990234375,1074.199951171875,50.00310134887695,5.452280044555664,0,'Duke Sherwood - summon the winner 62691'),
(4800013,0,2,10,62692,60000,0,0,0,0,0,4,2,4800018,-1,8,-7519.58984375,985.3400268554688,47.42430114746094,2.2423601150512695,0,'Duke Sherwood - summon the defeated 62692'),
(4800013,0,3,39,4800092,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'Duke Sherwood - the rest, after both summons ran their scripts'),
(4800014,0,0,114,0,48,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - a show runs'),
(4800014,0,1,10,62694,60000,0,0,0,0,0,4,2,4800017,-1,8,-7554.14990234375,1074.199951171875,50.00310134887695,5.452280044555664,0,'Duke Sherwood - summon the winner 62694'),
(4800014,0,2,10,62695,60000,0,0,0,0,0,4,2,4800018,-1,8,-7519.58984375,985.3400268554688,47.42430114746094,2.2423601150512695,0,'Duke Sherwood - summon the defeated 62695'),
(4800014,0,3,39,4800093,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'Duke Sherwood - the rest, after both summons ran their scripts'),
(4800015,0,0,114,0,48,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - a show runs'),
(4800015,0,1,10,62696,60000,0,0,0,0,0,4,2,4800017,-1,8,-7554.14990234375,1074.199951171875,50.00310134887695,5.452280044555664,0,'Duke Sherwood - summon the winner 62696'),
(4800015,0,2,10,62693,60000,0,0,0,0,0,4,2,4800018,-1,8,-7519.58984375,985.3400268554688,47.42430114746094,2.2423601150512695,0,'Duke Sherwood - summon the defeated 62693'),
(4800015,0,3,39,4800094,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'Duke Sherwood - the rest, after both summons ran their scripts'),
(4800016,0,0,39,4800012,4800013,4800014,4800015,0,0,0,1024,0,0,0,0,0,0,0,0,0,'Duke Sherwood - pick one of pairings 1-4'),
(4800017,0,0,59,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Jouster - passive'),
(4800017,0,1,4,46,197376,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Jouster - immune to players and creatures, not attackable, pacified'),
(4800017,0,2,107,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,'Duke Sherwood - remember the winner'),
(4800017,0,3,114,1,1,1,0,0,0,0,1,0,0,0,0,0,0,0,0,0,'Duke Sherwood - count the winner'),
(4800018,0,0,59,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Jouster - passive'),
(4800018,0,1,4,46,197376,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Jouster - immune to players and creatures, not attackable, pacified'),
(4800018,0,2,107,1,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,'Duke Sherwood - remember the defeated'),
(4800018,0,3,114,1,1,1,0,0,0,0,1,0,0,0,0,0,0,0,0,0,'Duke Sherwood - count the defeated'),
(4800019,0,0,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Jouster - despawn'),
(4800021,0,0,32,4800032,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - no show runs: end'),
(4800021,0,1,25,1,0,0,0,0,0,131,18,0,0,0,0,0,0,0,0,0,'Winner - to the ready spot, runs'),
(4800021,0,2,3,0,0,324,3,0,0,131,18,0,0,0,0,-7534.89013671875,1064.02001953125,49.945899963378906,4.729720115661621,0,'Winner - to the ready spot, moves'),
(4800021,0,3,25,1,0,0,0,1,0,131,18,0,0,0,0,0,0,0,0,0,'Defeated - to the ready spot, runs'),
(4800021,0,4,3,0,0,324,3,1,0,131,18,0,0,0,0,-7540.10986328125,996.8519897460938,48.8202018737793,1.5582900047302246,0,'Defeated - to the ready spot, moves'),
(4800021,0,5,0,0,0,0,0,2589385,0,11,18,6269001,0,0,0,0,0,0,0,0,'Jousting Spectator - say: the dust'),
(4800022,0,0,32,4800032,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - no show runs: end'),
(4800022,0,1,0,1,0,0,0,0,0,0,0,6216215,0,0,0,0,0,0,0,0,'Duke Sherwood - yell: determine'),
(4800023,0,0,32,4800032,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - no show runs: end'),
(4800023,0,1,0,1,0,0,0,0,0,0,0,6216216,0,0,0,0,0,0,0,0,'Duke Sherwood - yell: onward'),
(4800023,0,2,0,0,0,0,0,2589385,0,11,18,6269002,0,0,0,0,0,0,0,0,'Jousting Spectator - say: the charge'),
(4800023,0,3,25,1,0,0,0,0,0,131,18,0,0,0,0,0,0,0,0,0,'Winner - charge, runs'),
(4800023,0,4,3,0,0,324,3,0,0,131,18,0,0,0,0,-7534.830078125,1030.02001953125,49.185298919677734,4.729720115661621,0,'Winner - charge, moves'),
(4800023,0,5,25,1,0,0,0,1,0,131,18,0,0,0,0,0,0,0,0,0,'Defeated - charge, runs'),
(4800023,0,6,3,0,0,324,3,1,0,131,18,0,0,0,0,-7540.22998046875,1029.8900146484375,49.32780075073242,1.5582900047302246,0,'Defeated - charge, moves'),
(4800024,0,0,32,4800032,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - no show runs: end'),
(4800024,0,1,39,4800028,0,0,0,0,0,131,18,100,0,0,0,0,0,0,0,0,'Winner - the slam'),
(4800025,0,0,32,4800032,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - no show runs: end'),
(4800025,0,1,39,4800029,0,0,0,0,0,131,18,100,0,0,0,0,0,0,0,0,'Winner - the kill'),
(4800026,0,0,32,4800032,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - no show runs: end'),
(4800026,0,1,0,0,0,0,0,2589385,0,11,18,6269003,0,0,0,0,0,0,0,0,'Jousting Spectator - say: the praise'),
(4800027,0,0,32,4800032,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - no show runs: end'),
(4800027,0,1,18,0,0,0,0,0,0,131,18,0,0,0,0,0,0,0,0,0,'Winner - despawn'),
(4800027,0,2,18,0,0,0,0,1,0,131,18,0,0,0,0,0,0,0,0,0,'Defeated - despawn'),
(4800027,0,3,107,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - forget the winner'),
(4800027,0,4,107,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - forget the defeated'),
(4800027,0,5,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - the show is over'),
(4800027,0,6,115,4800001,5400000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - the next show in 90 minutes'),
(4800028,0,0,15,42035,6,0,0,1,0,131,272,0,0,0,0,0,0,0,0,0,'Winner - cast Jousting Slam on the defeated'),
(4800029,0,0,48,0,0,0,2,1,0,131,272,0,0,0,0,0,0,0,0,0,'Winner - kill the defeated (no damage line, no combat)'),
(4800051,0,0,15,27745,4,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Keg helper - cast the explosion on himself'),
(4800051,0,1,125,0,0,0,0,0,0,0,0,0,0,0,0,0.5,0,0,0,0,'Keg helper - scale 0.5'),
(4800051,0,2,3,2,200,256,5,0,0,0,0,0,0,0,0,1.5,0,0,6.28318977355957,0,'Keg helper - 1.5 yd off the keg at a random angle, straight, at speed 2'),
(4800052,0,0,32,4800034,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Dark Iron Gunpowder Keg - a use with nothing to show: end'),
(4800053,0,0,10,8662,2000,0,0,0,0,0,0,262144,4800051,-1,3,0,0,0.6000000238418579,6.28318977355957,0,'Dark Iron Gunpowder Keg - summon the helper 0.6 yd above, 2 s'),
(4800053,0,1,81,0,300,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Dark Iron Gunpowder Keg - despawn, back in 300 s'),
(4800053,0,2,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Dark Iron Gunpowder Keg - nothing pending'),
(4800080,0,0,32,4800032,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - no show runs: end'),
(4800080,0,1,0,1,0,0,0,0,0,0,0,6216217,0,0,0,0,0,0,0,0,'Duke Sherwood - yell: the victory of pairing 0'),
(4800080,0,2,25,1,0,0,0,0,0,131,18,0,0,0,0,0,0,0,0,0,'Winner - to the victory spot, runs'),
(4800080,0,3,3,0,0,324,3,0,0,131,18,0,0,0,0,-7534.5498046875,996.18701171875,48.6973991394043,4.729720115661621,0,'Winner - to the victory spot, moves'),
(4800081,0,0,32,4800032,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - no show runs: end'),
(4800081,0,1,0,1,0,0,0,0,0,0,0,6216218,0,0,0,0,0,0,0,0,'Duke Sherwood - yell: the victory of pairing 1'),
(4800081,0,2,25,1,0,0,0,0,0,131,18,0,0,0,0,0,0,0,0,0,'Winner - to the victory spot, runs'),
(4800081,0,3,3,0,0,324,3,0,0,131,18,0,0,0,0,-7534.5498046875,996.18701171875,48.6973991394043,4.729720115661621,0,'Winner - to the victory spot, moves'),
(4800082,0,0,32,4800032,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - no show runs: end'),
(4800082,0,1,0,1,0,0,0,0,0,0,0,6216219,0,0,0,0,0,0,0,0,'Duke Sherwood - yell: the victory of pairing 2'),
(4800082,0,2,25,1,0,0,0,0,0,131,18,0,0,0,0,0,0,0,0,0,'Winner - to the victory spot, runs'),
(4800082,0,3,3,0,0,324,3,0,0,131,18,0,0,0,0,-7534.5498046875,996.18701171875,48.6973991394043,4.729720115661621,0,'Winner - to the victory spot, moves'),
(4800083,0,0,32,4800032,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - no show runs: end'),
(4800083,0,1,0,1,0,0,0,0,0,0,0,6216220,0,0,0,0,0,0,0,0,'Duke Sherwood - yell: the victory of pairing 3'),
(4800083,0,2,25,1,0,0,0,0,0,131,18,0,0,0,0,0,0,0,0,0,'Winner - to the victory spot, runs'),
(4800083,0,3,3,0,0,324,3,0,0,131,18,0,0,0,0,-7534.5498046875,996.18701171875,48.6973991394043,4.729720115661621,0,'Winner - to the victory spot, moves'),
(4800084,0,0,32,4800032,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - no show runs: end'),
(4800084,0,1,0,1,0,0,0,0,0,0,0,6216221,0,0,0,0,0,0,0,0,'Duke Sherwood - yell: the victory of pairing 4'),
(4800084,0,2,25,1,0,0,0,0,0,131,18,0,0,0,0,0,0,0,0,0,'Winner - to the victory spot, runs'),
(4800084,0,3,3,0,0,324,3,0,0,131,18,0,0,0,0,-7534.5498046875,996.18701171875,48.6973991394043,4.729720115661621,0,'Winner - to the victory spot, moves'),
(4800085,0,0,32,4800032,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - no show runs: end'),
(4800085,0,1,0,1,0,0,0,0,0,0,0,6216222,0,0,0,0,0,0,0,0,'Duke Sherwood - yell: the glory of pairing 0'),
(4800085,0,2,25,1,0,0,0,0,0,131,18,0,0,0,0,0,0,0,0,0,'Winner - to the exit, runs'),
(4800085,0,3,3,0,0,324,3,0,0,131,18,0,0,0,0,-7519.58984375,985.3400268554688,48.40299987792969,5.529270172119141,0,'Winner - to the exit, moves'),
(4800086,0,0,32,4800032,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - no show runs: end'),
(4800086,0,1,0,1,0,0,0,0,0,0,0,6216223,0,0,0,0,0,0,0,0,'Duke Sherwood - yell: the glory of pairing 1'),
(4800086,0,2,25,1,0,0,0,0,0,131,18,0,0,0,0,0,0,0,0,0,'Winner - to the exit, runs'),
(4800086,0,3,3,0,0,324,3,0,0,131,18,0,0,0,0,-7519.58984375,985.3400268554688,48.40299987792969,5.529270172119141,0,'Winner - to the exit, moves'),
(4800087,0,0,32,4800032,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - no show runs: end'),
(4800087,0,1,0,1,0,0,0,0,0,0,0,6216224,0,0,0,0,0,0,0,0,'Duke Sherwood - yell: the glory of pairing 2'),
(4800087,0,2,25,1,0,0,0,0,0,131,18,0,0,0,0,0,0,0,0,0,'Winner - to the exit, runs'),
(4800087,0,3,3,0,0,324,3,0,0,131,18,0,0,0,0,-7519.58984375,985.3400268554688,48.40299987792969,5.529270172119141,0,'Winner - to the exit, moves'),
(4800088,0,0,32,4800032,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - no show runs: end'),
(4800088,0,1,0,1,0,0,0,0,0,0,0,6216225,0,0,0,0,0,0,0,0,'Duke Sherwood - yell: the glory of pairing 3'),
(4800088,0,2,25,1,0,0,0,0,0,131,18,0,0,0,0,0,0,0,0,0,'Winner - to the exit, runs'),
(4800088,0,3,3,0,0,324,3,0,0,131,18,0,0,0,0,-7519.58984375,985.3400268554688,48.40299987792969,5.529270172119141,0,'Winner - to the exit, moves'),
(4800089,0,0,32,4800032,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - no show runs: end'),
(4800089,0,1,0,1,0,0,0,0,0,0,0,6216226,0,0,0,0,0,0,0,0,'Duke Sherwood - yell: the glory of pairing 4'),
(4800089,0,2,25,1,0,0,0,0,0,131,18,0,0,0,0,0,0,0,0,0,'Winner - to the exit, runs'),
(4800089,0,3,3,0,0,324,3,0,0,131,18,0,0,0,0,-7519.58984375,985.3400268554688,48.40299987792969,5.529270172119141,0,'Winner - to the exit, moves'),
(4800090,0,0,115,4800001,30000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,4800036,'Duke Sherwood - a jouster missing: try again in 30 s'),
(4800090,0,1,39,4800009,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,4800036,'Duke Sherwood - a jouster missing: clean up'),
(4800090,0,2,32,4800036,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - a jouster missing: end'),
(4800090,0,3,114,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - both jousters counted: the count back to 0'),
(4800090,0,4,0,1,0,0,0,0,0,0,0,6216210,0,0,0,0,0,0,0,0,'Duke Sherwood - yell: the intro of pairing 0'),
(4800090,0,5,113,4800021,4500,4500,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - step 0 at 4500 ms'),
(4800090,0,6,113,4800022,16000,16000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - step 1 at 16000 ms'),
(4800090,0,7,113,4800023,24500,24500,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - step 2 at 24500 ms'),
(4800090,0,8,113,4800024,28251,28251,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - step 3 at 28251 ms'),
(4800090,0,9,113,4800025,28751,28751,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - step 4 at 28751 ms'),
(4800090,0,10,113,4800080,31751,31751,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - step 5 at 31751 ms'),
(4800090,0,11,113,4800026,34000,34000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - step 6 at 34000 ms'),
(4800090,0,12,113,4800085,36500,36500,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - step 7 at 36500 ms'),
(4800090,0,13,113,4800027,43000,43000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - step 8 at 43000 ms'),
(4800091,0,0,115,4800001,30000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,4800036,'Duke Sherwood - a jouster missing: try again in 30 s'),
(4800091,0,1,39,4800009,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,4800036,'Duke Sherwood - a jouster missing: clean up'),
(4800091,0,2,32,4800036,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - a jouster missing: end'),
(4800091,0,3,114,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - both jousters counted: the count back to 0'),
(4800091,0,4,0,1,0,0,0,0,0,0,0,6216211,0,0,0,0,0,0,0,0,'Duke Sherwood - yell: the intro of pairing 1'),
(4800091,0,5,113,4800021,4500,4500,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - step 0 at 4500 ms'),
(4800091,0,6,113,4800022,16000,16000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - step 1 at 16000 ms'),
(4800091,0,7,113,4800023,24500,24500,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - step 2 at 24500 ms'),
(4800091,0,8,113,4800024,28251,28251,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - step 3 at 28251 ms'),
(4800091,0,9,113,4800025,28751,28751,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - step 4 at 28751 ms'),
(4800091,0,10,113,4800081,31751,31751,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - step 5 at 31751 ms'),
(4800091,0,11,113,4800026,34000,34000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - step 6 at 34000 ms'),
(4800091,0,12,113,4800086,36500,36500,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - step 7 at 36500 ms'),
(4800091,0,13,113,4800027,43000,43000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - step 8 at 43000 ms'),
(4800092,0,0,115,4800001,30000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,4800036,'Duke Sherwood - a jouster missing: try again in 30 s'),
(4800092,0,1,39,4800009,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,4800036,'Duke Sherwood - a jouster missing: clean up'),
(4800092,0,2,32,4800036,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - a jouster missing: end'),
(4800092,0,3,114,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - both jousters counted: the count back to 0'),
(4800092,0,4,0,1,0,0,0,0,0,0,0,6216212,0,0,0,0,0,0,0,0,'Duke Sherwood - yell: the intro of pairing 2'),
(4800092,0,5,113,4800021,4500,4500,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - step 0 at 4500 ms'),
(4800092,0,6,113,4800022,16000,16000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - step 1 at 16000 ms'),
(4800092,0,7,113,4800023,24500,24500,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - step 2 at 24500 ms'),
(4800092,0,8,113,4800024,28251,28251,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - step 3 at 28251 ms'),
(4800092,0,9,113,4800025,28751,28751,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - step 4 at 28751 ms'),
(4800092,0,10,113,4800082,31751,31751,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - step 5 at 31751 ms'),
(4800092,0,11,113,4800026,34000,34000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - step 6 at 34000 ms'),
(4800092,0,12,113,4800087,36500,36500,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - step 7 at 36500 ms'),
(4800092,0,13,113,4800027,43000,43000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - step 8 at 43000 ms'),
(4800093,0,0,115,4800001,30000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,4800036,'Duke Sherwood - a jouster missing: try again in 30 s'),
(4800093,0,1,39,4800009,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,4800036,'Duke Sherwood - a jouster missing: clean up'),
(4800093,0,2,32,4800036,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - a jouster missing: end'),
(4800093,0,3,114,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - both jousters counted: the count back to 0'),
(4800093,0,4,0,1,0,0,0,0,0,0,0,6216213,0,0,0,0,0,0,0,0,'Duke Sherwood - yell: the intro of pairing 3'),
(4800093,0,5,113,4800021,4500,4500,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - step 0 at 4500 ms'),
(4800093,0,6,113,4800022,16000,16000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - step 1 at 16000 ms'),
(4800093,0,7,113,4800023,24500,24500,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - step 2 at 24500 ms'),
(4800093,0,8,113,4800024,28251,28251,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - step 3 at 28251 ms'),
(4800093,0,9,113,4800025,28751,28751,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - step 4 at 28751 ms'),
(4800093,0,10,113,4800083,31751,31751,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - step 5 at 31751 ms'),
(4800093,0,11,113,4800026,34000,34000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - step 6 at 34000 ms'),
(4800093,0,12,113,4800088,36500,36500,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - step 7 at 36500 ms'),
(4800093,0,13,113,4800027,43000,43000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - step 8 at 43000 ms'),
(4800094,0,0,115,4800001,30000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,4800036,'Duke Sherwood - a jouster missing: try again in 30 s'),
(4800094,0,1,39,4800009,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,4800036,'Duke Sherwood - a jouster missing: clean up'),
(4800094,0,2,32,4800036,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - a jouster missing: end'),
(4800094,0,3,114,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - both jousters counted: the count back to 0'),
(4800094,0,4,0,1,0,0,0,0,0,0,0,6216214,0,0,0,0,0,0,0,0,'Duke Sherwood - yell: the intro of pairing 4'),
(4800094,0,5,113,4800021,4500,4500,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - step 0 at 4500 ms'),
(4800094,0,6,113,4800022,16000,16000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - step 1 at 16000 ms'),
(4800094,0,7,113,4800023,24500,24500,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - step 2 at 24500 ms'),
(4800094,0,8,113,4800024,28251,28251,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - step 3 at 28251 ms'),
(4800094,0,9,113,4800025,28751,28751,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - step 4 at 28751 ms'),
(4800094,0,10,113,4800084,31751,31751,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - step 5 at 31751 ms'),
(4800094,0,11,113,4800026,34000,34000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - step 6 at 34000 ms'),
(4800094,0,12,113,4800089,36500,36500,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - step 7 at 36500 ms'),
(4800094,0,13,113,4800027,43000,43000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Duke Sherwood - step 8 at 43000 ms');
DELETE FROM `gossip_menu` WHERE (`entry`=4800040 AND `text_id`=30589);
INSERT INTO `gossip_menu` (`entry`,`text_id`,`script_id`,`condition_id`) VALUES
(4800040,30589,0,4800030);
DELETE FROM `gossip_menu_option` WHERE (`menu_id`=4800040 AND `id`=0);
INSERT INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
(4800040,0,7,'Blow up the keg',4800042,1,1,0,0,4800050,0,0,'',0,4800030);
DELETE FROM `gossip_scripts` WHERE `id` IN (4800050);
INSERT INTO `gossip_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(4800050,0,0,32,4800035,0,1,0,0,0,0,1,0,0,0,0,0,0,0,0,0,'Dark Iron Gunpowder Keg - the quest done or the keg pending: end'),
(4800050,0,1,114,0,48,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,'Dark Iron Gunpowder Keg - pending'),
(4800050,0,2,187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Player - close the gossip'),
(4800050,0,3,8,60070,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Player - kill credit 60070'),
(4800050,0,4,76,2000838,6,4,0,0,0,0,1,0,0,0,0,0,0,0.6000000238418579,6.2831854820251465,0,'Dark Iron Gunpowder Keg - the flame 0.6 yd above, 6 s'),
(4800050,0,5,4,9,5,1,0,2000838,1,128,3,0,0,0,0,0,0,0,0,122,'Keg flame - in use, interact by condition'),
(4800050,0,6,21,1,0,0,0,2000838,1,128,3,0,0,0,0,0,0,0,0,122,'Keg flame - an active object'),
(4800050,0,7,4,9,16,1,0,0,0,0,1,0,0,0,0,0,0,0,0,0,'Dark Iron Gunpowder Keg - no interaction'),
(4800050,0,8,113,4800053,5000,5000,0,0,0,0,5,0,0,0,0,0,0,0,0,0,'Dark Iron Gunpowder Keg - the explosion in 5 s');
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (62162) AND `ai_name`='';
