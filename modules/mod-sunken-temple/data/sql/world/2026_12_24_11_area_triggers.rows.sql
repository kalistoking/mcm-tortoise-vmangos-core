-- The area triggers that do by rows what the module's C++ does. The core runs a trigger's rows before its C++
-- script, so they are only there with the C++ off.
REPLACE INTO `areatrigger_generic_script` (`trigger_id`,`script_id`,`condition_id`,`flags`,`comment`) VALUES
(4016,1090001,10109010,1,'Shade of Eranikus: Malfurion Stormrage for a player on the scepter quest line, alive');
-- The conditions only these rows use.
REPLACE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(109012,1022,8733,0,0,0,0),
(109013,20,15362,50,0,0,1),
(10109010,-1,45,109012,109013,0,0);
-- The scripts those rows call, and the scripts those start.
DELETE FROM `generic_scripts` WHERE `id` IN (1090001);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1090001,0,0,10,15362,0,0,0,0,0,0,16,0,0,-1,5,-662.1060180664062,-11.168999671936035,-90.83509826660156,1.5199999809265137,0,'Shade of Eranikus trigger - Malfurion Stormrage');
