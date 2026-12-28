-- Dusty Rug and Helcular's Grave as the C++ turn-ins behave: the rug locks for its run, the remains wait for their corpse.
DELETE FROM `conditions` WHERE `condition_entry`=1728001;
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(1728001,20,2433,200,1,0,1);
DELETE FROM `quest_end_scripts` WHERE `id` IN (524,553);
INSERT INTO `quest_end_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(524,0,0,61,1728001,29,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Dusty Rug - a map event for the run of 28.5 s: while it runs a turn-in does nothing (hillsbrad_foothills.cpp)'),
(524,0,1,9,30031,120,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Dusty Rug - the Tainted Keg 30031 shown for 120 s'),
(524,0,2,113,1728001,2001,2001,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Dusty Rug - the walk 2 s on, a map timer in ms, the rug its own target'),
(553,0,0,10,2433,0,1,200,0,0,0,0,4,0,-1,7,-741.9819946289062,-621.1859741210938,18.385299682617188,2.0504300594329834,1728001,'Helcular Grave - Helcular Remains rise, none while one, alive or a corpse, is within 200 yd');
