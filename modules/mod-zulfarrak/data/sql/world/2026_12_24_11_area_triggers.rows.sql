-- The area triggers that do by rows what the module's C++ does. The core runs a trigger's rows before its C++
-- script, so they are only there with the C++ off.
REPLACE INTO `areatrigger_generic_script` (`trigger_id`,`script_id`,`condition_id`,`flags`,`comment`) VALUES
(962,2090005,209021,0,'Zum\'rah\'s sanctum: the witch doctor turns on a player near while he is not hostile to him');
-- The scripts those rows call, and the scripts those start.
DELETE FROM `generic_scripts` WHERE `id` IN (2090005);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(2090005,0,0,32,309321,0,0,0,7271,30,10,16,0,0,0,0,0,0,0,0,0,'Witch Doctor Zum\'rah - over while he is hostile to the player (the faction test)'),
(2090005,0,1,37,4,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Witch Doctor Zum\'rah - hostile (4 = 1)'),
(2090005,0,2,22,37,0,0,0,7271,30,10,18,0,0,0,0,0,0,0,0,0,'Witch Doctor Zum\'rah - hostile'),
(2090005,0,3,0,0,0,0,0,7271,30,10,18,3622,0,0,0,0,0,0,0,0,'Witch Doctor Zum\'rah - "How dare you enter my sanctum!"');
