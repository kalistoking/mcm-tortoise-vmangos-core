-- The area triggers that do by rows what the module's C++ does. The core runs a trigger's rows before its C++
-- script, so they are only there with the C++ off.
REPLACE INTO `areatrigger_generic_script` (`trigger_id`,`script_id`,`condition_id`,`flags`,`comment`) VALUES
(1726,5500844,5500831,3,'Lar\'korwi Mate - a living player, not a GM, with 4291 incomplete and no mate within 25 yd (at_scent_larkorwi)'),
(1727,5500845,5500831,3,'Lar\'korwi Mate - a living player, not a GM, with 4291 incomplete and no mate within 25 yd (at_scent_larkorwi)'),
(1728,5500846,5500831,3,'Lar\'korwi Mate - a living player, not a GM, with 4291 incomplete and no mate within 25 yd (at_scent_larkorwi)'),
(1729,5500847,5500831,3,'Lar\'korwi Mate - a living player, not a GM, with 4291 incomplete and no mate within 25 yd (at_scent_larkorwi)'),
(1730,5500848,5500831,3,'Lar\'korwi Mate - a living player, not a GM, with 4291 incomplete and no mate within 25 yd (at_scent_larkorwi)'),
(1731,5500849,5500831,3,'Lar\'korwi Mate - a living player, not a GM, with 4291 incomplete and no mate within 25 yd (at_scent_larkorwi)'),
(1732,5500850,5500831,3,'Lar\'korwi Mate - a living player, not a GM, with 4291 incomplete and no mate within 25 yd (at_scent_larkorwi)'),
(1733,5500851,5500831,3,'Lar\'korwi Mate - a living player, not a GM, with 4291 incomplete and no mate within 25 yd (at_scent_larkorwi)'),
(1734,5500852,5500831,3,'Lar\'korwi Mate - a living player, not a GM, with 4291 incomplete and no mate within 25 yd (at_scent_larkorwi)'),
(1735,5500853,5500831,3,'Lar\'korwi Mate - a living player, not a GM, with 4291 incomplete and no mate within 25 yd (at_scent_larkorwi)'),
(1736,5500854,5500831,3,'Lar\'korwi Mate - a living player, not a GM, with 4291 incomplete and no mate within 25 yd (at_scent_larkorwi)'),
(1737,5500855,5500831,3,'Lar\'korwi Mate - a living player, not a GM, with 4291 incomplete and no mate within 25 yd (at_scent_larkorwi)'),
(1738,5500856,5500831,3,'Lar\'korwi Mate - a living player, not a GM, with 4291 incomplete and no mate within 25 yd (at_scent_larkorwi)'),
(1739,5500857,5500831,3,'Lar\'korwi Mate - a living player, not a GM, with 4291 incomplete and no mate within 25 yd (at_scent_larkorwi)'),
(1740,5500858,5500831,3,'Lar\'korwi Mate - a living player, not a GM, with 4291 incomplete and no mate within 25 yd (at_scent_larkorwi)'),
(1766,5500859,5500831,3,'Lar\'korwi Mate - a living player, not a GM, with 4291 incomplete and no mate within 25 yd (at_scent_larkorwi)');
-- The conditions only these rows use.
REPLACE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5500829,9,4291,1,0,0,0),
(5500830,20,9683,25,0,0,1),
(5500831,-1,5500829,5500830,0,0,0);
-- The scripts those rows call, and the scripts those start.
DELETE FROM `generic_scripts` WHERE `id` IN (5500844,5500845,5500846,5500847,5500848,5500849,5500850,5500851,5500852,5500853,5500854,5500855,5500856,5500857,5500858,5500859);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5500844,0,0,61,5500844,60,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Lar\'korwi trigger 1726 - its 60 s cooldown, else nothing (ungoro_crater.cpp:400)'),
(5500844,0,1,10,9683,120000,0,0,0,0,0,0,0,0,-1,1,-7286.009765625,-2125.06005859375,-272.114013671875,3.299999952316284,0,'Lar\'korwi Mate - at the trigger\'s centre, 2 min (ungoro_crater.cpp:402)'),
(5500845,0,0,61,5500845,60,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Lar\'korwi trigger 1727 - its 60 s cooldown, else nothing (ungoro_crater.cpp:400)'),
(5500845,0,1,10,9683,120000,0,0,0,0,0,0,0,0,-1,1,-7208.419921875,-2027.0899658203125,-271.739990234375,3.299999952316284,0,'Lar\'korwi Mate - at the trigger\'s centre, 2 min (ungoro_crater.cpp:402)'),
(5500846,0,0,61,5500846,60,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Lar\'korwi trigger 1728 - its 60 s cooldown, else nothing (ungoro_crater.cpp:400)'),
(5500846,0,1,10,9683,120000,0,0,0,0,0,0,0,0,-1,1,-7170.02001953125,-1852.7900390625,-272.9880065917969,3.299999952316284,0,'Lar\'korwi Mate - at the trigger\'s centre, 2 min (ungoro_crater.cpp:402)'),
(5500847,0,0,61,5500847,60,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Lar\'korwi trigger 1729 - its 60 s cooldown, else nothing (ungoro_crater.cpp:400)'),
(5500847,0,1,10,9683,120000,0,0,0,0,0,0,0,0,-1,1,-7395.18994140625,-1735.6800537109375,-279.76300048828125,3.299999952316284,0,'Lar\'korwi Mate - at the trigger\'s centre, 2 min (ungoro_crater.cpp:402)'),
(5500848,0,0,61,5500848,60,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Lar\'korwi trigger 1730 - its 60 s cooldown, else nothing (ungoro_crater.cpp:400)'),
(5500848,0,1,10,9683,120000,0,0,0,0,0,0,0,0,-1,1,-7449.89990234375,-2111.570068359375,-271.7659912109375,3.299999952316284,0,'Lar\'korwi Mate - at the trigger\'s centre, 2 min (ungoro_crater.cpp:402)'),
(5500849,0,0,61,5500849,60,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Lar\'korwi trigger 1731 - its 60 s cooldown, else nothing (ungoro_crater.cpp:400)'),
(5500849,0,1,10,9683,120000,0,0,0,0,0,0,0,0,-1,1,-7463.35009765625,-1957.6400146484375,-272.5320129394531,3.299999952316284,0,'Lar\'korwi Mate - at the trigger\'s centre, 2 min (ungoro_crater.cpp:402)'),
(5500850,0,0,61,5500850,60,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Lar\'korwi trigger 1732 - its 60 s cooldown, else nothing (ungoro_crater.cpp:400)'),
(5500850,0,1,10,9683,120000,0,0,0,0,0,0,0,0,-1,1,-7509.580078125,-1946.56005859375,-270.5369873046875,3.299999952316284,0,'Lar\'korwi Mate - at the trigger\'s centre, 2 min (ungoro_crater.cpp:402)'),
(5500851,0,0,61,5500851,60,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Lar\'korwi trigger 1733 - its 60 s cooldown, else nothing (ungoro_crater.cpp:400)'),
(5500851,0,1,10,9683,120000,0,0,0,0,0,0,0,0,-1,1,-7516.8701171875,-1829.760009765625,-272.6470031738281,3.299999952316284,0,'Lar\'korwi Mate - at the trigger\'s centre, 2 min (ungoro_crater.cpp:402)'),
(5500852,0,0,61,5500852,60,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Lar\'korwi trigger 1734 - its 60 s cooldown, else nothing (ungoro_crater.cpp:400)'),
(5500852,0,1,10,9683,120000,0,0,0,0,0,0,0,0,-1,1,-7594.1201171875,-1771.6199951171875,-273.61199951171875,3.299999952316284,0,'Lar\'korwi Mate - at the trigger\'s centre, 2 min (ungoro_crater.cpp:402)'),
(5500853,0,0,61,5500853,60,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Lar\'korwi trigger 1735 - its 60 s cooldown, else nothing (ungoro_crater.cpp:400)'),
(5500853,0,1,10,9683,120000,0,0,0,0,0,0,0,0,-1,1,-7748.89990234375,-1721.1400146484375,-271.90899658203125,3.299999952316284,0,'Lar\'korwi Mate - at the trigger\'s centre, 2 min (ungoro_crater.cpp:402)'),
(5500854,0,0,61,5500854,60,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Lar\'korwi trigger 1736 - its 60 s cooldown, else nothing (ungoro_crater.cpp:400)'),
(5500854,0,1,10,9683,120000,0,0,0,0,0,0,0,0,-1,1,-7768.60986328125,-1957.6300048828125,-272.1260070800781,3.299999952316284,0,'Lar\'korwi Mate - at the trigger\'s centre, 2 min (ungoro_crater.cpp:402)'),
(5500855,0,0,61,5500855,60,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Lar\'korwi trigger 1737 - its 60 s cooldown, else nothing (ungoro_crater.cpp:400)'),
(5500855,0,1,10,9683,120000,0,0,0,0,0,0,0,0,-1,1,-7612.56005859375,-1930.8699951171875,-271.8280029296875,3.299999952316284,0,'Lar\'korwi Mate - at the trigger\'s centre, 2 min (ungoro_crater.cpp:402)'),
(5500856,0,0,61,5500856,60,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Lar\'korwi trigger 1738 - its 60 s cooldown, else nothing (ungoro_crater.cpp:400)'),
(5500856,0,1,10,9683,120000,0,0,0,0,0,0,0,0,-1,1,-7952.2001953125,-1792.010009765625,-272.89300537109375,3.299999952316284,0,'Lar\'korwi Mate - at the trigger\'s centre, 2 min (ungoro_crater.cpp:402)'),
(5500857,0,0,61,5500857,60,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Lar\'korwi trigger 1739 - its 60 s cooldown, else nothing (ungoro_crater.cpp:400)'),
(5500857,0,1,10,9683,120000,0,0,0,0,0,0,0,0,-1,1,-7895.2900390625,-1623.6199951171875,-269.7070007324219,3.299999952316284,0,'Lar\'korwi Mate - at the trigger\'s centre, 2 min (ungoro_crater.cpp:402)'),
(5500858,0,0,61,5500858,60,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Lar\'korwi trigger 1740 - its 60 s cooldown, else nothing (ungoro_crater.cpp:400)'),
(5500858,0,1,10,9683,120000,0,0,0,0,0,0,0,0,-1,1,-7874.18017578125,-1806.300048828125,-271.4590148925781,3.299999952316284,0,'Lar\'korwi Mate - at the trigger\'s centre, 2 min (ungoro_crater.cpp:402)'),
(5500859,0,0,61,5500859,60,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Lar\'korwi trigger 1766 - its 60 s cooldown, else nothing (ungoro_crater.cpp:400)'),
(5500859,0,1,10,9683,120000,0,0,0,0,0,0,0,0,-1,1,-7308.7099609375,-2001.469970703125,-272.45098876953125,3.299999952316284,0,'Lar\'korwi Mate - at the trigger\'s centre, 2 min (ungoro_crater.cpp:402)');
