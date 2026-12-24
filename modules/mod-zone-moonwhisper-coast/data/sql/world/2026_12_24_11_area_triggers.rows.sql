-- The area triggers that do by rows what the module's C++ does. The core runs a trigger's rows before its C++
-- script, so they are only there with the C++ off.
REPLACE INTO `areatrigger_generic_script` (`trigger_id`,`script_id`,`condition_id`,`flags`,`comment`) VALUES
(5660,6300002,6300008,3,'Moonwhisper Coast: the second caravan, credit 51692'),
(5661,6300003,6300008,3,'Moonwhisper Coast: the third caravan, credit 51693');
-- The conditions only these rows use.
REPLACE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(6300008,-1,6300001,6300002,0,0,0);
-- The scripts those rows call, and the scripts those start.
DELETE FROM `generic_scripts` WHERE `id` IN (6300002,6300003);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(6300002,0,0,8,51692,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the second caravan, trigger 5660: credit 51692 (moonwhisper_coast.cpp:477-479)'),
(6300003,0,0,8,51693,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the third caravan, trigger 5661: credit 51693 (moonwhisper_coast.cpp:480-482)');
