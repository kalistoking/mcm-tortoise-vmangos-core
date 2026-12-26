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
