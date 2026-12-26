-- Lord Victor Nefarius: his template flag "immune to players" is dropped as he turns hostile. This core lets no
-- creature with that flag attack a player, so with it he took no victim after the barrier.
DELETE FROM `generic_scripts` WHERE `id` = 4690903 AND `command` = 4 AND `datalong` = 46 AND `datalong2` = 256;
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(4690903,0,0,4,46,256,2,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Lord Victor Nefarius - no longer immune to players');
