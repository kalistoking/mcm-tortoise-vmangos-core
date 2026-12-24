-- The area triggers that do by rows what the module's C++ does. The core runs a trigger's rows before its C++
-- script, so they are only there with the C++ off.
REPLACE INTO `areatrigger_generic_script` (`trigger_id`,`script_id`,`condition_id`,`flags`,`comment`) VALUES
(3587,5500440,5500426,0,'Irontree Woods - a Hunter with 7632 complete and no Hastat near: the ancients (at_irontree_wood)');
-- The conditions only these rows use.
REPLACE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5500410,8,7632,0,0,0,0),
(5500414,9,7632,2,0,0,0),
(5500424,-2,5500414,5500410,0,0,0),
(5500425,20,14526,100,0,0,1),
(5500426,-1,96,5500424,5500425,0,0);
-- The scripts those rows call, and the scripts those start.
DELETE FROM `generic_scripts` WHERE `id` IN (5500440);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5500440,0,0,10,14524,600000,0,0,0,0,0,0,0,0,-1,3,6194.5498046875,-1176.3499755859375,369.0559997558594,1.1097999811172485,0,'the ancient 14524 - 10 min (felwood.cpp:829)'),
(5500440,0,1,10,14525,600000,0,0,0,0,0,0,0,0,-1,3,6197.1201171875,-1135.4200439453125,366.30999755859375,5.280250072479248,0,'the ancient 14525 - 10 min (felwood.cpp:830)'),
(5500440,0,2,10,14526,600000,0,0,0,0,0,0,0,0,-1,3,6245.91015625,-1165.97998046875,366.32501220703125,2.6059799194335938,0,'the ancient 14526 - 10 min (felwood.cpp:831)');
