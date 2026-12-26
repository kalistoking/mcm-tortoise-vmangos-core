-- Maraudon with the rows standing in for instance_maraudon.
--
-- The map had no instance data with the rows (no `instance_data_slot` row), so nothing kept a disarmed Larva
-- Spewer or a dead Celebras the Cursed. The slots are the C++'s two, and like its Load an IN_PROGRESS one starts
-- again from 0.
DELETE FROM `instance_data_slot` WHERE `map`=349 AND `slot` IN (0,1);
INSERT INTO `instance_data_slot` (`map`,`slot`,`flags`,`name`) VALUES
(349,0,1,'the Larva Spewer destroyed (3)'),
(349,1,1,'Celebras the Cursed dead (3)');
-- The Spewed Larva at waypoint 11: the C++ takes slot 0 = 1 as an order, to remove the larva and spew it again
-- while the spewer works. With the instance script the write stays; without it the rows remove the larva and
-- spew it again themselves.
DELETE FROM `conditions` WHERE `condition_entry`=10349019;
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(10349019,-1,349002,43001,0,0,0);
DELETE FROM `creature_movement_scripts` WHERE `id`=54127;
INSERT INTO `creature_movement_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(54127,0,0,37,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,429055,'Spewed Larva set instance data'),
(54127,0,1,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,43001,'Spewed Larva - gone at the end of its path'),
(54127,0,2,39,1353303,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,10349019,'Spewed Larva - spewed again while the spewer works');
