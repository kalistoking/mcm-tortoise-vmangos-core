-- The C++ starts the masquerade from Windsor's own quest accept hook. The start script of quest 6403 also runs when a
-- player shares the quest (the party accept), with that player as its source: its steps failed with console errors,
-- ended the running escort and played the gate scene on the player. Stop unless the source is Windsor (entry 12580).
-- Safe to run twice.
REPLACE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5503087,1016,12580,0,0,0,0);
DELETE FROM `quest_start_scripts` WHERE `id` = 6403 AND `command` = 32 AND `datalong` = 5503087;
INSERT INTO `quest_start_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(6403,0,0,32,5503087,0,1,0,0,0,0,512,0,0,0,0,0,0,0,0,0,'Windsor masquerade - only from Windsor, not a shared quest');
