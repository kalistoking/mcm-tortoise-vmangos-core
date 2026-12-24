-- The area triggers that do by rows what the module's C++ does. The core runs a trigger's rows before its C++
-- script, so they are only there with the C++ off.
REPLACE INTO `areatrigger_generic_script` (`trigger_id`,`script_id`,`condition_id`,`flags`,`comment`) VALUES
(3626,4690003,469000,2,'Vaelastrasz\'s room: its event done as the first player walks in, no game master'),
(3626,4690012,532000,0,'Vaelastrasz\'s room: the six bosses after Razorgore loaded again once he is done (after a restart)'),
(3847,4690281,469516,0,'the Orb of Command: a dead player with quest 7761 rewarded and a corpse in the lair is raised and put at the orb');
-- The conditions only these rows use.
REPLACE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(469515,8,7761,0,0,0,0),
(469516,-1,43001,121,469515,0,0);
-- The scripts those rows call, and the scripts those start.
DELETE FROM `generic_scripts` WHERE `id` IN (4690003,4690015,4690281);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(4690003,0,0,37,8,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Vael room - its event done (8 = 3): the technicians run'),
(4690003,0,1,68,4690015,2,13996,1000,0,0,0,16,0,0,0,0,0,0,0,0,0,'Vael room - the room\'s technicians run'),
(4690015,0,0,3,0,0,5,2,0,0,0,16,469,0,0,0,-7608,-888,432,0,531310,'Blackwing Technician - runs up the passage out of Vaelastrasz\'s room (a marked one)'),
(4690281,0,0,152,50,1,469,0,0,0,0,24,0,0,0,0,0,0,0,0,0,'The player - raised at half health, the corpse on map 469'),
(4690281,0,1,6,469,0,0,0,0,0,0,16,0,0,0,0,-7672.31982421875,-1107.050048828125,396.6510009765625,0.785398006439209,0,'The player - at the Orb of Command');
