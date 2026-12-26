-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
UPDATE `creature_ai_events` SET `condition_id`=766810, `event_flags`=1, `comment`='Servant of Razelikh - Fel Curse while the Spirit Shock is up: the victim player kills it' WHERE `id`=766802;
UPDATE `creature_ai_events` SET `condition_id`=766810, `event_flags`=1, `comment`='Servant of Grol - Fel Curse while the Spirit Shock is up: the victim player kills it' WHERE `id`=766902;
UPDATE `creature_ai_events` SET `condition_id`=766810, `event_flags`=1, `comment`='Servant of Allistarj - Fel Curse while the Spirit Shock is up: the victim player kills it' WHERE `id`=767002;
UPDATE `creature_ai_events` SET `condition_id`=766810, `event_flags`=1, `comment`='Servant of Sevine - Fel Curse while the Spirit Shock is up: the victim player kills it' WHERE `id`=767102;
DELETE FROM `creature_ai_scripts` WHERE `id`=766801;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(766801,0,0,52,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Servant of Razelikh - Set Invincibility at 1%');
DELETE FROM `creature_ai_scripts` WHERE `id`=766802;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(766802,0,0,32,11000085,0,1,0,0,0,1,16,0,0,0,0,0,0,0,0,0,'over unless the victim is a player, a pet kills nothing (blasted_lands.cpp:119)'),
(766802,0,1,52,0,1,0,0,0,0,1,16,0,0,0,0,0,0,0,0,0,'the floor off, the kill below is not clamped (blasted_lands.cpp:120)'),
(766802,0,2,48,100,1,0,0,0,0,1,18,0,0,0,0,0,0,0,0,0,'the victim player deals the servant its whole health, the kill credit is the player (DoKillUnit, blasted_lands.cpp:120)');
DELETE FROM `creature_ai_scripts` WHERE `id`=766803;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(766803,0,0,52,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Servant of Razelikh - Set Invincibility at 1%');
DELETE FROM `creature_ai_scripts` WHERE `id`=766901;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(766901,0,0,52,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Servant of Grol - Set Invincibility at 1%');
DELETE FROM `creature_ai_scripts` WHERE `id`=766902;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(766902,0,0,32,11000085,0,1,0,0,0,1,16,0,0,0,0,0,0,0,0,0,'over unless the victim is a player, a pet kills nothing (blasted_lands.cpp:119)'),
(766902,0,1,52,0,1,0,0,0,0,1,16,0,0,0,0,0,0,0,0,0,'the floor off, the kill below is not clamped (blasted_lands.cpp:120)'),
(766902,0,2,48,100,1,0,0,0,0,1,18,0,0,0,0,0,0,0,0,0,'the victim player deals the servant its whole health, the kill credit is the player (DoKillUnit, blasted_lands.cpp:120)');
DELETE FROM `creature_ai_scripts` WHERE `id`=766903;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(766903,0,0,52,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Servant of Grol - Set Invincibility at 1%');
DELETE FROM `creature_ai_scripts` WHERE `id`=767001;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(767001,0,0,52,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Servant of Allistarj - Set Invincibility at 1%');
DELETE FROM `creature_ai_scripts` WHERE `id`=767002;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(767002,0,0,32,11000085,0,1,0,0,0,1,16,0,0,0,0,0,0,0,0,0,'over unless the victim is a player, a pet kills nothing (blasted_lands.cpp:119)'),
(767002,0,1,52,0,1,0,0,0,0,1,16,0,0,0,0,0,0,0,0,0,'the floor off, the kill below is not clamped (blasted_lands.cpp:120)'),
(767002,0,2,48,100,1,0,0,0,0,1,18,0,0,0,0,0,0,0,0,0,'the victim player deals the servant its whole health, the kill credit is the player (DoKillUnit, blasted_lands.cpp:120)');
DELETE FROM `creature_ai_scripts` WHERE `id`=767003;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(767003,0,0,52,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Servant of Allistarj - Set Invincibility at 1%');
DELETE FROM `creature_ai_scripts` WHERE `id`=767101;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(767101,0,0,52,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Servant of Sevine - Set Invincibility at 1%');
DELETE FROM `creature_ai_scripts` WHERE `id`=767102;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(767102,0,0,32,11000085,0,1,0,0,0,1,16,0,0,0,0,0,0,0,0,0,'over unless the victim is a player, a pet kills nothing (blasted_lands.cpp:119)'),
(767102,0,1,52,0,1,0,0,0,0,1,16,0,0,0,0,0,0,0,0,0,'the floor off, the kill below is not clamped (blasted_lands.cpp:120)'),
(767102,0,2,48,100,1,0,0,0,0,1,18,0,0,0,0,0,0,0,0,0,'the victim player deals the servant its whole health, the kill credit is the player (DoKillUnit, blasted_lands.cpp:120)');
DELETE FROM `creature_ai_scripts` WHERE `id`=767103;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(767103,0,0,52,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Servant of Sevine - Set Invincibility at 1%');
DELETE FROM `conditions` WHERE `condition_entry` IN (2800026,766810);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(2800026,1041,14,2,0,0,2),
(766810,1,10794,0,0,0,2);
DELETE FROM `creature_ai_events` WHERE `id` IN (766804,766805,766806,766904,766905,766906,767004,767005,767006,767104,767105,767106);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(766804,7668,2800026,0,0,100,129,0,0,0,0,766804,0,0,'Servant of Razelikh - Spirit Shock on every update in combat at 14 percent health or less'),
(766805,7668,0,37,0,100,1,0,256,0,0,766805,0,0,'Servant of Razelikh - a hit that leaves no health: phase 1, the floor below lets it land'),
(766806,7668,509001,37,2,100,1,10,258,0,0,0,0,0,'Servant of Razelikh - in combat a hit that would leave it under 10 percent is zeroed'),
(766904,7669,2800026,0,0,100,129,0,0,0,0,766904,0,0,'Servant of Grol - Spirit Shock on every update in combat at 14 percent health or less'),
(766905,7669,0,37,0,100,1,0,256,0,0,766905,0,0,'Servant of Grol - a hit that leaves no health: phase 1, the floor below lets it land'),
(766906,7669,509001,37,2,100,1,10,258,0,0,0,0,0,'Servant of Grol - in combat a hit that would leave it under 10 percent is zeroed'),
(767004,7670,2800026,0,0,100,129,0,0,0,0,767004,0,0,'Servant of Allistarj - Spirit Shock on every update in combat at 14 percent health or less'),
(767005,7670,0,37,0,100,1,0,256,0,0,767005,0,0,'Servant of Allistarj - a hit that leaves no health: phase 1, the floor below lets it land'),
(767006,7670,509001,37,2,100,1,10,258,0,0,0,0,0,'Servant of Allistarj - in combat a hit that would leave it under 10 percent is zeroed'),
(767104,7671,2800026,0,0,100,129,0,0,0,0,767104,0,0,'Servant of Sevine - Spirit Shock on every update in combat at 14 percent health or less'),
(767105,7671,0,37,0,100,1,0,256,0,0,767105,0,0,'Servant of Sevine - a hit that leaves no health: phase 1, the floor below lets it land'),
(767106,7671,509001,37,2,100,1,10,258,0,0,0,0,0,'Servant of Sevine - in combat a hit that would leave it under 10 percent is zeroed');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (766804,766805,766904,766905,767004,767005,767104,767105);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(766804,0,0,15,10794,4,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Spirit Shock on itself, up or not, the checks of DoCastSpellIfCan only (blasted_lands.cpp:93-96)'),
(766805,0,0,44,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Servant of Razelikh - phase 1: the hit that leaves no health lands (blasted_lands.cpp:106 lets it through)'),
(766904,0,0,15,10794,4,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Spirit Shock on itself, up or not, the checks of DoCastSpellIfCan only (blasted_lands.cpp:93-96)'),
(766905,0,0,44,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Servant of Grol - phase 1: the hit that leaves no health lands (blasted_lands.cpp:106 lets it through)'),
(767004,0,0,15,10794,4,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Spirit Shock on itself, up or not, the checks of DoCastSpellIfCan only (blasted_lands.cpp:93-96)'),
(767005,0,0,44,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Servant of Allistarj - phase 1: the hit that leaves no health lands (blasted_lands.cpp:106 lets it through)'),
(767104,0,0,15,10794,4,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Spirit Shock on itself, up or not, the checks of DoCastSpellIfCan only (blasted_lands.cpp:93-96)'),
(767105,0,0,44,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Servant of Sevine - phase 1: the hit that leaves no health lands (blasted_lands.cpp:106 lets it through)');
DELETE FROM `gameobject_use_generic_script` WHERE (`entry`=141812 AND `script_id`=14181201) OR (`entry`=141857 AND `script_id`=14185701) OR (`entry`=141858 AND `script_id`=14185801) OR (`entry`=141859 AND `script_id`=14185901);
INSERT INTO `gameobject_use_generic_script` (`entry`,`script_id`,`condition_id`,`flags`,`comment`) VALUES
(141812,14181201,230121,0,'Stone of Binding for Razelikh: Fel Curse on the servant while no script holds the stone, the goober use goes on'),
(141857,14185701,230121,0,'Stone of Binding for Grol: Fel Curse on the servant while no script holds the stone, the goober use goes on'),
(141858,14185801,230121,0,'Stone of Binding for Allistarj: Fel Curse on the servant while no script holds the stone, the goober use goes on'),
(141859,14185901,230121,0,'Stone of Binding for Sevine: Fel Curse on the servant while no script holds the stone, the goober use goes on');
DELETE FROM `generic_scripts` WHERE `id` IN (14181201,14185701,14185801,14185901);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(14181201,0,0,15,12938,2,0,0,7668,30,10,22,0,0,0,0,0,0,0,0,0,'Stone of Binding - the nearest live Servant of Razelikh within 30 yd casts Fel Curse on itself (blasted_lands.cpp:52 and :65)'),
(14185701,0,0,15,12938,2,0,0,7669,30,10,22,0,0,0,0,0,0,0,0,0,'Stone of Binding - the nearest live Servant of Grol within 30 yd casts Fel Curse on itself (blasted_lands.cpp:52 and :65)'),
(14185801,0,0,15,12938,2,0,0,7670,30,10,22,0,0,0,0,0,0,0,0,0,'Stone of Binding - the nearest live Servant of Allistarj within 30 yd casts Fel Curse on itself (blasted_lands.cpp:52 and :65)'),
(14185901,0,0,15,12938,2,0,0,7671,30,10,22,0,0,0,0,0,0,0,0,0,'Stone of Binding - the nearest live Servant of Sevine within 30 yd casts Fel Curse on itself (blasted_lands.cpp:52 and :65)');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(509001,43,0,0,0,0,2);
