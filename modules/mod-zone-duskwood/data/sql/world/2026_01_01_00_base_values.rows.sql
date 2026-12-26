-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
UPDATE `creature_ai_events` SET `event_flags`=129 WHERE `id`=26301;
UPDATE `creature_ai_events` SET `condition_id`=35024, `event_type`=0, `event_flags`=128, `event_param1`=1500, `event_param2`=1500, `comment`='Commander Felstrom - 1.5 s into the fight, at or below 10 % health: Felstrom Resurrection, once' WHERE `id`=77101;
DELETE FROM `creature_ai_events` WHERE `id`=1562504;
UPDATE `creature_ai_events` SET `event_flags`=137, `event_param1`=6000, `event_param2`=18000, `event_param3`=20000, `event_param4`=30000 WHERE `id`=1562503;
DELETE FROM `creature_ai_events` WHERE `id`=1562501;
DELETE FROM `creature_ai_scripts` WHERE `id`=77101;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(77101,0,0,15,3488,16385,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Commander Felstrom - Felstrom Resurrection on himself (duskwood.cpp:296)');
DELETE FROM `creature_ai_scripts` WHERE `id`=1562501;
DELETE FROM `creature_ai_scripts` WHERE `id`=1562503;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1562503,0,0,15,25805,16384,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Twilight Corrupter - Soul Corruption on himself (duskwood.cpp:119-122)');
DELETE FROM `creature_ai_scripts` WHERE `id`=1562504;
DELETE FROM `creature_ai_scripts` WHERE `id`=1562505;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1562505,0,0,0,0,0,0,0,0,0,0,0,11270,0,0,0,0,0,0,0,0,'Twilight Corrupter - Say Text'),
(1562505,0,1,15,21307,2,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Twilight Corrupter - Swell of Souls on himself, triggered (duskwood.cpp:110)');
UPDATE `creature_template` SET `spell_list_id`=0 WHERE `entry`=412;
DELETE FROM `quest_end_scripts` WHERE `id`=252;
INSERT INTO `quest_end_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(252,0,0,39,5500232,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,230121,'Translation to Ello - no module: the Stitches start (duskwood.cpp:737-746)'),
(252,30,0,10,1436,65000,0,0,0,0,0,0,1,1436,-1,1,-10604.2001953125,-1179.31005859375,27.9950008392334,0.1599999964237213,5500201,'Translation to Ello - Spawn Watcher Cutford');
