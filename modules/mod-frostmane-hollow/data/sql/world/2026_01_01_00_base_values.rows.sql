-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
DELETE FROM `creature_ai_scripts` WHERE `id`=6312901;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(6312901,0,0,0,1,0,0,0,0,0,0,0,6312901,0,0,0,0,0,0,0,0,'Kan\'za the Seer - Aggro line');
DELETE FROM `creature_ai_scripts` WHERE `id`=6313102;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(6313102,0,0,0,1,0,0,0,0,0,0,0,6313102,0,0,0,0,0,0,0,0,'Battlemaster Ubukaz - Aggro line');
DELETE FROM `creature_ai_scripts` WHERE `id`=6313201;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(6313201,0,0,0,1,0,0,0,0,0,0,0,6313201,0,0,0,0,0,0,0,0,'Handler Oboka - Aggro line');
UPDATE `creature_linking` SET `flag`=2 WHERE `guid`=2596501;
UPDATE `creature_linking` SET `flag`=2 WHERE `guid`=2596502;
UPDATE `creature_linking` SET `flag`=2 WHERE `guid`=2596503;
UPDATE `creature_linking` SET `flag`=2 WHERE `guid`=2596499;
UPDATE `creature_linking` SET `flag`=2 WHERE `guid`=2596500;
UPDATE `creature_template` SET `flags_extra`=2 WHERE `entry`=36519;
