-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
DELETE FROM `creature_ai_scripts` WHERE `id`=392705;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(392705,0,0,37,4,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Wolf Master Nandos - Set Instance Data'),
(392705,0,1,87,0,0,0,0,33241,0,14,16,0,0,0,0,0,0,0,0,43001,'Arugal\'s Door - Nandos dead (4 = 3): an activated door reset (DoUseDoorOrButton; sfk-rows D4)'),
(392705,0,2,11,0,0,0,0,33241,0,14,16,0,0,0,0,0,0,0,0,43001,'Arugal\'s Door - Nandos dead (4 = 3): a ready shut door opened (DoUseDoorOrButton; sfk-rows D4)'),
(392705,0,3,12,0,0,0,0,33241,0,14,16,0,0,0,0,0,0,0,0,43001,'Arugal\'s Door - Nandos dead (4 = 3): a ready open door shut (DoUseDoorOrButton; sfk-rows D4)');
DELETE FROM `creature_ai_scripts` WHERE `id`=462704;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(462704,0,0,37,6,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Arugal s Voidwalker - Set Instance Data'),
(462704,0,1,37,7,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,43001,'Arugal\'s Voidwalker - one more dead, slot 7 (m_uiVoidWalkerKillCount; sfk-rows D2)'),
(462704,0,2,87,0,0,0,0,33785,0,14,16,0,0,0,0,0,0,0,0,329125,'Sorcerer\'s Door - the fourth voidwalker dead (7 = 4): an activated door reset (DoUseDoorOrButton; sfk-rows D4)'),
(462704,0,3,11,0,0,0,0,33785,0,14,16,0,0,0,0,0,0,0,0,329125,'Sorcerer\'s Door - the fourth voidwalker dead (7 = 4): a ready shut door opened (DoUseDoorOrButton; sfk-rows D4)'),
(462704,0,4,12,0,0,0,0,33785,0,14,16,0,0,0,0,0,0,0,0,329125,'Sorcerer\'s Door - the fourth voidwalker dead (7 = 4): a ready open door shut (DoUseDoorOrButton; sfk-rows D4)'),
(462704,0,5,37,7,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,329125,'Arugal\'s Voidwalker - the fourth dead: the count back to 0 (sfk-rows D2)');
DELETE FROM `creature_movement_scripts` WHERE `id`=385012;
INSERT INTO `creature_movement_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(385012,0,0,0,0,0,0,0,0,0,0,0,1332,0,0,0,0,0,0,0,0,'Sorcerer Ashcrombe - Say Text 1'),
(385012,0,0,15,6421,5,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Sorcerer Ashcrombe - Cast Spell Ashcrombe\'s Unlock'),
(385012,5,0,0,0,0,0,0,0,0,0,0,1334,0,0,0,0,0,0,0,0,'Sorcerer Ashcrombe - Say Text 2'),
(385012,5,0,37,1,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Sorcerer Ashcrombe - Set Instance Data'),
(385012,5,1,87,0,0,0,0,20835,0,14,16,0,0,0,0,0,0,0,0,43001,'Courtyard Door - Ashcrombe frees the prisoners (1 = 3): an activated door reset (DoUseDoorOrButton; sfk-rows D4)'),
(385012,5,2,11,0,0,0,0,20835,0,14,16,0,0,0,0,0,0,0,0,43001,'Courtyard Door - Ashcrombe frees the prisoners (1 = 3): a ready shut door opened (DoUseDoorOrButton; sfk-rows D4)'),
(385012,5,3,12,0,0,0,0,20835,0,14,16,0,0,0,0,0,0,0,0,43001,'Courtyard Door - Ashcrombe frees the prisoners (1 = 3): a ready open door shut (DoUseDoorOrButton; sfk-rows D4)'),
(385012,10,0,15,6422,5,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Sorcerer Ashcrombe - Cast Spell Ashcrombe\'s Teleport'),
(385012,11,0,41,0,0,0,0,20835,0,14,2,0,0,0,0,0,0,0,0,0,'Sorcerer Ashcrombe - Remove Courtyard Door'),
(385012,12,0,0,0,0,0,0,0,0,0,0,1343,0,0,0,0,0,0,0,0,'Sorcerer Ashcrombe - Say Text 3 (Emoted)'),
(385012,12,0,18,100,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Sorcerer Ashcrombe - Despawn');
DELETE FROM `creature_movement_scripts` WHERE `id`=384911;
INSERT INTO `creature_movement_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(384911,0,0,0,0,0,0,0,0,0,0,0,1321,0,0,0,0,0,0,0,0,'Deathstalker Adamant - Say Text 1'),
(384911,0,0,0,0,0,0,0,0,0,0,0,1322,0,0,0,0,0,0,0,0,'Deathstalker Adamant - Say Text 2 (Emoted)'),
(384911,0,0,1,69,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Deathstalker Adamant - Emote Crafting'),
(384911,6,0,0,0,0,0,0,0,0,0,0,1323,0,0,0,0,0,0,0,0,'Deathstalker Adamant - Say Text 3'),
(384911,6,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Deathstalker Adamant - Stop Emoting'),
(384911,6,0,37,1,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Deathstalker Adamant - Set Instance Data'),
(384911,6,1,87,0,0,0,0,20835,0,14,16,0,0,0,0,0,0,0,0,43001,'Courtyard Door - Adamant frees the prisoners (1 = 3): an activated door reset (DoUseDoorOrButton; sfk-rows D4)'),
(384911,6,2,11,0,0,0,0,20835,0,14,16,0,0,0,0,0,0,0,0,43001,'Courtyard Door - Adamant frees the prisoners (1 = 3): a ready shut door opened (DoUseDoorOrButton; sfk-rows D4)'),
(384911,6,3,12,0,0,0,0,20835,0,14,16,0,0,0,0,0,0,0,0,43001,'Courtyard Door - Adamant frees the prisoners (1 = 3): a ready open door shut (DoUseDoorOrButton; sfk-rows D4)'),
(384911,10,0,0,0,0,0,0,0,0,0,0,1324,0,0,0,0,0,0,0,0,'Deathstalker Adamant - Say Text 4'),
(384911,10,0,25,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Deathstalker Adamant - Set Run'),
(384911,11,0,41,0,0,0,0,20835,0,14,2,0,0,0,0,0,0,0,0,0,'Deathstalker Adamant - Remove Courtyard Door');
