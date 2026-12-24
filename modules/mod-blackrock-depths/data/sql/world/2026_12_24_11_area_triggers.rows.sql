-- The area triggers that do by rows what the module's C++ does. The core runs a trigger's rows before its C++
-- script, so they are only there with the C++ off.
REPLACE INTO `areatrigger_generic_script` (`trigger_id`,`script_id`,`condition_id`,`flags`,`comment`) VALUES
(1526,2300125,10230228,1,'Ring of Law: the first player in starts the event, Grimstone summoned at the gate'),
(1526,2300126,10230229,1,'Ring of Law: a player back after a wipe, the gate shut and the boss set on him'),
(1786,2300024,230080,3,'Shadowforge bridge: two Anvilrage Guardsmen at the first player across, alive and no game master');
-- The conditions only these rows use.
REPLACE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(230080,34,33,3,0,0,1),
(10230229,-1,822002,289432,43001,0,0);
-- The scripts those rows call, and the scripts those start.
DELETE FROM `generic_scripts` WHERE `id` IN (2300022,2300023,2300123,2300124,2300125,2300126);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(2300022,0,0,0,1,0,0,0,0,0,0,16,5271,0,0,0,0,0,0,0,0,'Anvilrage Guardsman - "You can\'t hide from us. Prepare to burn!"'),
(2300022,0,1,3,2,0,0,2,0,0,0,16,1,0,0,0,0,0,0,-1,0,'Anvilrage Guardsman - at the player'),
(2300023,0,0,3,2,0,0,2,0,0,0,16,1,0,0,0,2,0,0,-1,0,'Anvilrage Guardsman - the second, at the player too'),
(2300123,0,0,4,46,2,1,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Grimstone - spawning'),
(2300123,1,1,0,0,0,0,0,0,0,0,16,230164,0,0,0,0,0,0,0,0,'Grimstone - "You have been sentenced to death for crimes against the Dark Iron nation!"'),
(2300123,1,2,80,1,0,0,0,15309,0,14,16,0,0,0,0,0,0,0,0,0,'Grimstone - the jail entrance shut'),
(2300123,1,3,60,2,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Grimstone - walks his path'),
(2300124,0,0,26,0,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,1000,'Ring boss - at the player back in the ring'),
(2300125,0,0,37,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Ring of Law - in progress (0)'),
(2300125,0,1,37,49,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Ring of Law - the dead back to 0 (49)'),
(2300125,0,2,37,50,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Ring of Law - the fighters seen back to 0 (50)'),
(2300125,0,3,37,51,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Ring of Law - the boss up back to 0 (51)'),
(2300125,0,4,37,52,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Ring of Law - the wipe back to 0 (52)'),
(2300125,0,5,37,55,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Ring of Law - the fight on back to 0 (55)'),
(2300125,0,6,10,10096,0,1,200,0,0,0,16,4,2300123,-1,7,625.5590209960938,-205.6179962158203,-52.73500061035156,2.6089999675750732,0,'Grimstone - in at the ring gate (one at a time)'),
(2300126,0,0,80,1,0,0,0,15309,0,14,16,0,0,0,0,0,0,0,0,0,'Ring of Law - a player back: the jail entrance shut'),
(2300126,0,1,37,52,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Ring of Law - a player back: no longer wiped (52)'),
(2300126,0,2,37,55,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Ring of Law - a player back: the fight on again (55)'),
(2300126,0,3,68,2300124,2,9027,100,0,0,0,16,0,0,0,0,0,0,0,0,1000,'Gorosh the Dervish - at the player back in the ring'),
(2300126,0,4,68,2300124,2,9028,100,0,0,0,16,0,0,0,0,0,0,0,0,1000,'Grizzle - at the player back in the ring'),
(2300126,0,5,68,2300124,2,9029,100,0,0,0,16,0,0,0,0,0,0,0,0,1000,'Eviscerator - at the player back in the ring'),
(2300126,0,6,68,2300124,2,9030,100,0,0,0,16,0,0,0,0,0,0,0,0,1000,'Ok\'thor the Breaker - at the player back in the ring'),
(2300126,0,7,68,2300124,2,9031,100,0,0,0,16,0,0,0,0,0,0,0,0,1000,'Anub\'shiah - at the player back in the ring'),
(2300126,0,8,68,2300124,2,9032,100,0,0,0,16,0,0,0,0,0,0,0,0,1000,'Hedrum the Creeper - at the player back in the ring'),
(2300126,0,9,68,2300124,2,16059,100,0,0,0,16,0,0,0,0,0,0,0,0,1000,'Theldren - at the player back in the ring');
