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
DELETE FROM `conditions` WHERE `condition_entry` IN (329125);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(329125,34,7,4,0,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (1000001,444408);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(1000001,10000,33004,11,0,100,1,1,0,0,0,1000001,0,0,'Arugal - hidden once the intro is done'),
(444408,4444,33004,11,0,100,1,1,0,0,0,444408,0,0,'Deathstalker Vincent - lies dead once the intro is done');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (1000001,444408);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1000001,0,0,103,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,43001,'Arugal - hidden: the intro is done (SetVisibility(VISIBILITY_OFF); sfk-rows D5)'),
(444408,0,0,28,7,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,43001,'Deathstalker Vincent - dead');
DELETE FROM `gameobject_spawn_state` WHERE (`guid`=20835 AND `ord`=0) OR (`guid`=33241 AND `ord`=0) OR (`guid`=33785 AND `ord`=0);
INSERT INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
(20835,0,532001,0,0,0,0,0,'Courtyard Door: open once the prisoners are freed (1 = 3)'),
(33241,0,33003,0,0,0,0,0,'Arugal\'s Door: open once Nandos is dead (4 = 3)'),
(33785,0,532003,0,0,0,0,0,'Sorcerer\'s Door: open once Fenrus is dead (3 = 3)');
DELETE FROM `instance_data_slot` WHERE (`map`=33 AND `slot`=1) OR (`map`=33 AND `slot`=2) OR (`map`=33 AND `slot`=3) OR (`map`=33 AND `slot`=4) OR (`map`=33 AND `slot`=5) OR (`map`=33 AND `slot`=6) OR (`map`=33 AND `slot`=7);
INSERT INTO `instance_data_slot` (`map`,`slot`,`flags`,`name`) VALUES
(33,1,16,'the prisoners freed (3)'),
(33,2,16,'Rethilgore (3 dead)'),
(33,3,16,'Fenrus the Devourer (3 dead)'),
(33,4,16,'Wolf Master Nandos (3 dead)'),
(33,5,16,'Arugal\'s intro (3 done)'),
(33,6,20,'Arugal\'s voidwalkers (3 one dead; 0 after a load)'),
(33,7,4,'Arugal\'s voidwalkers dead, counted to 4 (0 after a load)');
