-- The city guards' pull of the C++: every 2 s each guard within 30 yd of an attacker, at most 7 yd above or below it
-- or in line of sight, gets 1 threat on it and a longer leash.
-- 5502735: at most 7 yd of height apart (531040) or in line of sight (189002). 5502736: that, and the guard is out of
-- combat (999).
DELETE FROM `conditions` WHERE `condition_entry` IN (5502735,5502736);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5502735,-2,531040,189002,0,0,0),
(5502736,-1,5502735,999,0,0,0);
DELETE FROM `creature_ai_scripts` WHERE `id`=5502752 AND `priority`>0;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5502752,0,1,68,5502786,2,68,30,0,0,0,4,0,0,0,0,0,0,0,0,0,'Scourge attacker - pulls every Stormwind City Guard within 30 yd'),
(5502752,0,2,68,5502786,2,1756,30,0,0,0,4,0,0,0,0,0,0,0,0,0,'Scourge attacker - pulls every Stormwind Royal Guard within 30 yd'),
(5502752,0,3,68,5502786,2,1976,30,0,0,0,4,0,0,0,0,0,0,0,0,0,'Scourge attacker - pulls every Stormwind City Patroller within 30 yd'),
(5502752,0,4,68,5502786,2,5624,30,0,0,0,4,0,0,0,0,0,0,0,0,0,'Scourge attacker - pulls every Undercity Guardian within 30 yd'),
(5502752,0,5,68,5502786,2,7980,30,0,0,0,4,0,0,0,0,0,0,0,0,0,'Scourge attacker - pulls every Deathguard Elite within 30 yd');
DELETE FROM `generic_scripts` WHERE `id`=5502786;
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5502786,0,0,75,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5502735,'City guard - in combat: 1 threat on the Scourge attacker'),
(5502786,0,1,26,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5502736,'City guard - out of combat: attacks the Scourge attacker'),
(5502786,0,2,157,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5502735,'City guard - a longer leash');
