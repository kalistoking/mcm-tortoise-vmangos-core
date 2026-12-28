-- Demetria (12339) and her Scarlet Troopers with npc_demetria switched off: the escort, the formation, the casts and
-- the resurrection as the C++ does them.
DELETE FROM `conditions` WHERE `condition_entry`=1233901;
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(1233901,20,12352,60,0,0,0);
UPDATE `creature_template` SET `spell_list_id`=0 WHERE `entry`=12339;
DELETE FROM `creature_ai_events` WHERE `id` BETWEEN 1233901 AND 1233912 OR `id`=1235205;
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(1233901,12339,0,0,0,100,141,3000,3000,4000,5000,1233901,0,0,'Demetria - Mind Blast on the victim'),
(1233902,12339,0,0,0,100,141,9000,9000,18000,24000,1233902,0,0,'Demetria - Shadow Word Pain on a random enemy'),
(1233903,12339,0,0,0,100,141,15000,15000,15000,18000,1233903,0,0,'Demetria - Mind Flay on a random enemy'),
(1233904,12339,0,0,0,100,141,6000,6000,20000,25000,1233904,0,0,'Demetria - Dominate Mind on a random enemy but the top one'),
(1233905,12339,0,0,0,100,141,0,0,6000,6000,1233905,0,0,'Demetria - Dispel Magic on a crowd controlled friend within 15 yd'),
(1233906,12339,0,0,0,100,141,0,0,6000,6000,1233906,0,0,'Demetria - Dispel Magic on the victim'),
(1233907,12339,0,2,0,100,12,30,0,0,0,1233907,0,0,'Demetria - Psychic Scream once under 30 percent'),
(1233908,12339,0,0,0,100,141,0,0,500,500,1233908,0,0,'Demetria - Shadowform put back in a fight'),
(1233909,12339,0,11,0,100,0,0,0,0,0,1233909,0,0,'Demetria - spawned: Shadowform, the resurrection in 10 s'),
(1233910,12339,0,7,0,100,0,0,0,0,0,1233910,0,0,'Demetria - evade: Shadowform, the resurrection in 10 s'),
(1233911,12339,0,6,0,100,0,0,0,0,0,1233911,0,0,'Demetria - death: her troopers gone'),
(1233912,12339,0,38,0,100,137,0,0,10000,10000,1233912,0,0,'Demetria - resurrects the nearest dead trooper within 40 yd every 10 s'),
(1235205,12352,0,6,0,100,0,0,0,0,0,1235205,0,0,'Scarlet Trooper - death: home where he lies, so he rises there');
DELETE FROM `creature_ai_scripts` WHERE `id` BETWEEN 1233901 AND 1233912 OR `id`=1235205;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1233901,0,0,15,17194,16384,0,0,0,0,1,8,0,0,0,0,0,0,0,0,0,'Demetria - Mind Blast on the victim'),
(1233902,0,0,15,17146,16384,0,0,0,0,4,8,0,0,0,0,0,0,0,0,0,'Demetria - Shadow Word Pain on a random enemy'),
(1233903,0,0,15,17165,16384,0,0,0,0,4,8,0,0,0,0,0,0,0,0,0,'Demetria - Mind Flay on a random enemy'),
(1233904,0,0,15,14515,16384,0,0,0,0,5,24,0,0,0,0,0,0,0,0,0,'Demetria - Dominate Mind on a random enemy but the top one'),
(1233905,0,0,15,17201,16384,0,0,15,0,21,24,0,0,0,0,0,0,0,0,0,'Demetria - Dispel Magic on the friend'),
(1233905,0,1,115,1233906,6000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Demetria - the other dispel waits too'),
(1233906,0,0,15,19476,16384,0,0,0,0,1,8,0,0,0,0,0,0,0,0,0,'Demetria - Dispel Magic on the victim'),
(1233906,0,1,115,1233905,6000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Demetria - the other dispel waits too'),
(1233907,0,0,15,13704,16384,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Demetria - Psychic Scream'),
(1233908,0,0,15,16592,16416,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Demetria - Shadowform'),
(1233909,0,0,74,16592,0,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Demetria - Shadowform aura'),
(1233909,0,1,115,1233912,10000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Demetria - the resurrection in 10 s'),
(1233910,0,0,74,16592,0,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Demetria - Shadowform aura'),
(1233910,0,1,115,1233912,10000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Demetria - the resurrection in 10 s'),
(1233911,0,0,68,1233911,2,12352,300,0,0,0,4,0,0,0,0,0,0,0,0,0,'Demetria - her troopers gone'),
(1233912,0,0,39,1233912,0,0,0,12352,40,129,30,100,0,0,0,0,0,0,0,121,'Demetria - the nearest dead trooper rises'),
(1235205,0,0,34,1,0,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Scarlet Trooper - home at the corpse');
DELETE FROM `generic_scripts` WHERE `id` BETWEEN 1233911 AND 1233929;
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1233911,0,0,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Scarlet Trooper - gone'),
(1233912,0,0,71,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Scarlet Trooper - rises at full health'),
(1233912,0,1,15,20770,8192,0,0,0,0,0,4612,0,0,0,0,0,0,0,0,0,'Scarlet Trooper - the resurrection visual (20770), spell go only'),
(1233912,0,2,72,0,0,0,0,12339,40,10,4624,0,0,0,0,0,0,0,0,0,'Scarlet Trooper - joins Demetria in her fight'),
(1233921,0,0,78,7,0,0,0,0,0,0,0,0,0,0,0,3,0,0,5.89402,0,'Scarlet Trooper 1 - place 1 of the formation'),
(1233922,0,0,78,7,0,0,0,0,0,0,0,0,0,0,0,3,0,0,0.30896,0,'Scarlet Trooper 2 - place 2 of the formation'),
(1233923,0,0,78,7,0,0,0,0,0,0,0,0,0,0,0,3,0,0,1.0071,0,'Scarlet Trooper 3 - place 3 of the formation'),
(1233924,0,0,78,7,0,0,0,0,0,0,0,0,0,0,0,3,0,0,1.70523,0,'Scarlet Trooper 4 - place 4 of the formation'),
(1233925,0,0,78,7,0,0,0,0,0,0,0,0,0,0,0,3,0,0,2.40336,0,'Scarlet Trooper 5 - place 5 of the formation'),
(1233926,0,0,78,7,0,0,0,0,0,0,0,0,0,0,0,3,0,0,3.10149,0,'Scarlet Trooper 6 - place 6 of the formation'),
(1233927,0,0,78,7,0,0,0,0,0,0,0,0,0,0,0,3,0,0,3.79962,0,'Scarlet Trooper 7 - place 7 of the formation'),
(1233928,0,0,78,7,0,0,0,0,0,0,0,0,0,0,0,3,0,0,4.49775,0,'Scarlet Trooper 8 - place 8 of the formation'),
(1233929,0,0,78,7,0,0,0,0,0,0,0,0,0,0,0,3,0,0,5.19589,0,'Scarlet Trooper 9 - place 9 of the formation');
DELETE FROM `creature_movement_scripts` WHERE `id` IN (1233901,1233902);
INSERT INTO `creature_movement_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1233901,0,0,18,500,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1233901,'Demetria - gone when a trooper already lives within 60 yd'),
(1233901,0,1,31,12352,60,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Demetria - and nothing more of the start'),
(1233901,0,2,78,7,0,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Demetria - leads her own formation'),
(1233901,0,3,10,12352,0,0,0,0,0,0,0,0,1233921,-1,8,1631.6381,-5490.6615,100.728,1.0873,0,'Demetria - Scarlet Trooper 1 of 9'),
(1233901,0,4,10,12352,0,0,0,0,0,0,0,0,1233922,-1,8,1629.8609,-5489.6354,100.728,1.0873,0,'Demetria - Scarlet Trooper 2 of 9'),
(1233901,0,5,10,12352,0,0,0,0,0,0,0,0,1233923,-1,8,1627.84,-5489.9918,100.728,1.0873,0,'Demetria - Scarlet Trooper 3 of 9'),
(1233901,0,6,10,12352,0,0,0,0,0,0,0,0,1233924,-1,8,1626.5209,-5491.5638,100.728,1.0873,0,'Demetria - Scarlet Trooper 4 of 9'),
(1233901,0,7,10,12352,0,0,0,0,0,0,0,0,1233925,-1,8,1626.5209,-5493.6159,100.728,1.0873,0,'Demetria - Scarlet Trooper 5 of 9'),
(1233901,0,8,10,12352,0,0,0,0,0,0,0,0,1233926,-1,8,1627.84,-5495.1879,100.728,1.0873,0,'Demetria - Scarlet Trooper 6 of 9'),
(1233901,0,9,10,12352,0,0,0,0,0,0,0,0,1233927,-1,8,1629.8609,-5495.5443,100.728,1.0873,0,'Demetria - Scarlet Trooper 7 of 9'),
(1233901,0,10,10,12352,0,0,0,0,0,0,0,0,1233928,-1,8,1631.6381,-5494.5182,100.728,1.0873,0,'Demetria - Scarlet Trooper 8 of 9'),
(1233901,0,11,10,12352,0,0,0,0,0,0,0,0,1233929,-1,8,1632.34,-5492.5898,100.728,1.0873,0,'Demetria - Scarlet Trooper 9 of 9'),
(1233902,0,0,68,1233911,2,12352,300,0,0,0,4,0,0,0,0,0,0,0,0,0,'Demetria - end of the road: her troopers gone'),
(1233902,0,1,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Demetria - gone');
UPDATE `creature_movement_template` SET `script_id`=1233901 WHERE `entry`=12339 AND `point`=1;
UPDATE `creature_movement_template` SET `script_id`=1233902 WHERE `entry`=12339 AND `point`=100;
