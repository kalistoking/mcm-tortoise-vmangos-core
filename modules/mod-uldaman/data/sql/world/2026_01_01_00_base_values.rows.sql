-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
UPDATE `creature_ai_events` SET `condition_id`=230090 WHERE `id`=707601;
UPDATE `creature_ai_events` SET `condition_id`=70044 WHERE `id`=707602;
UPDATE `creature_ai_events` SET `condition_id`=70044 WHERE `id`=707603;
UPDATE `creature_ai_events` SET `condition_id`=70044 WHERE `id`=707604;
UPDATE `creature_ai_events` SET `condition_id`=230090 WHERE `id`=707701;
UPDATE `creature_ai_events` SET `condition_id`=70044 WHERE `id`=707702;
UPDATE `creature_ai_events` SET `condition_id`=70044 WHERE `id`=707703;
UPDATE `creature_ai_events` SET `condition_id`=230090 WHERE `id`=730901;
UPDATE `creature_ai_events` SET `condition_id`=70044 WHERE `id`=730902;
UPDATE `creature_ai_events` SET `condition_id`=70044 WHERE `id`=730903;
UPDATE `creature_ai_events` SET `event_param3`=10000, `event_param4`=10000 WHERE `id`=1012001;
UPDATE `creature_ai_events` SET `condition_id`=70044 WHERE `id`=1012002;
DELETE FROM `creature_ai_scripts` WHERE `id`=485701;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(485701,0,0,37,1,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Stone Keeper - Set Data ULDAMAN_ENCOUNTER_STONE_KEEPERS to FAIL'),
(485701,0,1,39,7000102,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,43001,'Stone Keeper - evade: the keepers fail (B283)');
DELETE FROM `creature_ai_scripts` WHERE `id`=485702;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(485702,0,0,15,9874,7,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Stone Keeper - Cast Spell Self Destruct'),
(485702,0,0,37,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Stone Keeper - Set Data ULDAMAN_ENCOUNTER_STONE_KEEPERS to IN_PROGRESS'),
(485702,0,1,39,7000111,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,10070022,'Stone Keeper - dead: the next stone keeper wakes (B283)'),
(485702,0,2,11,14411,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,10070038,'Stone Keeper - the last one dead: the keepers\' door opens (B283)'),
(485702,0,3,37,1,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,10070038,'Stone Keeper - the last one dead: done (1 = 3) (B283)');
DELETE FROM `creature_ai_scripts` WHERE `id`=707601;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(707601,0,0,15,10255,0,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Earthen Guardian - Cast Spell Stoned'),
(707601,0,1,22,35,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Earthen Guardian - stone (faction 35) (B283)');
DELETE FROM `creature_ai_scripts` WHERE `id`=707701;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(707701,0,0,15,10255,0,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Earthen Hallshaper - Cast Spell Stoned'),
(707701,0,1,22,35,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Earthen Hallshaper - stone (faction 35) (B283)');
DELETE FROM `creature_ai_scripts` WHERE `id`=730901;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(730901,0,0,15,10255,0,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Earthen Custodian - Cast Spell Stoned'),
(730901,0,1,22,35,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Earthen Custodian - stone (faction 35) (B283)');
UPDATE `creature_template` SET `spell_list_id`=0 WHERE `entry`=4863;
