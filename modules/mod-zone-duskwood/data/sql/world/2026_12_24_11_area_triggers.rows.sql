-- The area triggers that do by rows what the module's C++ does. The core runs a trigger's rows before its C++
-- script, so they are only there with the C++ off.
REPLACE INTO `areatrigger_generic_script` (`trigger_id`,`script_id`,`condition_id`,`flags`,`comment`) VALUES
(4017,5500230,5500202,3,'Twilight Grove - quest 8735 taken: the Twilight Corrupter (at_twilight_grove)');
-- The conditions only these rows use.
REPLACE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5500202,9,8735,1,0,0,0);
-- The scripts those rows call, and the scripts those start.
DELETE FROM `generic_scripts` WHERE `id` IN (5500230,5500231);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5500230,0,0,32,5500203,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'a living Corrupter within 350 yd: none called (duskwood.cpp:42)'),
(5500230,0,1,10,15625,0,0,0,0,0,0,0,0,5500231,-1,7,-10335.900390625,-489.0509948730469,50.62329864501953,2.5937299728393555,0,'the Twilight Corrupter (duskwood.cpp:45-46)'),
(5500231,0,0,0,4,0,0,0,0,0,0,0,11271,0,0,0,0,0,0,0,0,'Twilight Corrupter - the whisper to the player (duskwood.cpp:55-58)');
