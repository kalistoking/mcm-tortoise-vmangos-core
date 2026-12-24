-- The area triggers that do by rows what the module's C++ does. The core runs a trigger's rows before its C++
-- script, so they are only there with the C++ off.
REPLACE INTO `areatrigger_generic_script` (`trigger_id`,`script_id`,`condition_id`,`flags`,`comment`) VALUES
(1966,5500515,5500572,3,'Darkshore - the murloc camp, a living player not a GM with 4740 incomplete');
-- The conditions only these rows use.
REPLACE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5500572,9,4740,1,0,0,0);
-- The scripts those rows call, and the scripts those start.
DELETE FROM `generic_scripts` WHERE `id` IN (5500515,5500516);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5500515,0,0,32,5500573,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Murkdeep - a living one within 100 yd of the player: none more (darkshore.cpp:1513-1515)'),
(5500515,0,1,10,10323,1800000,0,0,0,0,0,0,2,5500516,-1,1,4984.77001953125,596.9749755859375,-1.1720000505447388,0,0,'Murkdeep - summoned by the player at the first point, 30 min (darkshore.cpp:1517-1522)'),
(5500516,0,0,32,230121,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Murkdeep - the module loaded: its hook did it'),
(5500516,0,1,107,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Murkdeep - remembers his player (darkshore.cpp:1325)'),
(5500516,0,2,114,0,550531,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Murkdeep - phase 1 next (darkshore.cpp:1321)'),
(5500516,0,3,115,1032304,1001,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Murkdeep - phase 1 in 1 s (darkshore.cpp:1322)');
