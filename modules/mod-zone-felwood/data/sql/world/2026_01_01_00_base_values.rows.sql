-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
DELETE FROM `quest_end_scripts` WHERE `id`=4443;
INSERT INTO `quest_end_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(4443,0,0,32,230121,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Corrupted plant 173284 - the module loaded: its hook did it'),
(4443,0,1,76,174622,1500,0,0,0,0,0,0,0,0,0,0,0,0,0,6.2831854820251465,0,'Corrupted plant 173284 - the cleansed 174622 at its place for 25 min (felwood.cpp:777)'),
(4443,0,2,81,0,7200,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Corrupted plant 173284 - gone, back after its spawn\'s 7200 s (felwood.cpp:783-787)'),
(4443,1000,0,4,9,32,1,0,0,0,0,512,0,0,0,0,0,0,0,0,0,'Corrupted plant 173284 - its no-despawn flag back, which the C++ keeps (GameObject.cpp:762, 1113)');
UPDATE `quest_template` SET `SpecialFlags`=2 WHERE `entry`=4261;
