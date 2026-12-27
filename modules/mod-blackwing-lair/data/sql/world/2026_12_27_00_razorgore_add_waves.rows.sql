-- Razorgore's add waves: the four add pops of a wave come in the same update, as in the C++ (a loop over the four
-- spots). They came a second apart, so the wave a fight ended in went on after the troops had fled.
-- Each pop counts the summons of the one before. Steps due at once run in the order they were queued, and a pop's
-- summons are three script starts deep at most, so the next pop is started three deep as well, after them, and counts them.
DELETE FROM `generic_scripts` WHERE `id` IN (4690290,4690291,4690292,4690293,4690294,4690295);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(4690290,0,0,39,4690291,0,0,0,0,0,0,16,100,0,0,0,0,0,0,0,0,'Add pop 1 - its summons first (1 of 2)'),
(4690291,0,0,39,4690067,0,0,0,0,0,0,16,100,0,0,0,0,0,0,0,0,'Add pop 1 - its summons first (2 of 2), then pop 2'),
(4690292,0,0,39,4690293,0,0,0,0,0,0,16,100,0,0,0,0,0,0,0,0,'Add pop 2 - its summons first (1 of 2)'),
(4690293,0,0,39,4690080,0,0,0,0,0,0,16,100,0,0,0,0,0,0,0,0,'Add pop 2 - its summons first (2 of 2), then pop 3'),
(4690294,0,0,39,4690295,0,0,0,0,0,0,16,100,0,0,0,0,0,0,0,0,'Add pop 3 - its summons first (1 of 2)'),
(4690295,0,0,39,4690093,0,0,0,0,0,0,16,100,0,0,0,0,0,0,0,0,'Add pop 3 - its summons first (2 of 2), then pop 4');
DELETE FROM `generic_scripts` WHERE `id` IN (4690055,4690068,4690081) AND `priority` = 3;
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(4690055,0,3,39,4690290,0,0,0,0,0,0,16,100,0,0,0,0,0,0,0,0,'Add pop 1 - the next pop in the same update, once this one has summoned'),
(4690068,0,3,39,4690292,0,0,0,0,0,0,16,100,0,0,0,0,0,0,0,0,'Add pop 2 - the next pop in the same update, once this one has summoned'),
(4690081,0,3,39,4690294,0,0,0,0,0,0,16,100,0,0,0,0,0,0,0,0,'Add pop 3 - the next pop in the same update, once this one has summoned');
