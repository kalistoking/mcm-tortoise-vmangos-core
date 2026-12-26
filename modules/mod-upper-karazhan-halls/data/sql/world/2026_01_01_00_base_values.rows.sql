-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
UPDATE `creature_template` SET `loot_id`=2000291 WHERE `entry`=59989;
UPDATE `spell_template` SET `effect1`=77 WHERE `entry`=51083;
UPDATE `spell_template` SET `effect1`=77 WHERE `entry`=51086;
UPDATE `spell_template` SET `effect1`=77 WHERE `entry`=51185;
UPDATE `spell_template` SET `effect1`=77 WHERE `entry`=51199;
UPDATE `spell_template` SET `effect1`=77, `effect2`=77 WHERE `entry`=51203;
UPDATE `spell_template` SET `effect1`=77, `effect2`=77 WHERE `entry`=51205;
UPDATE `spell_template` SET `effect1`=77 WHERE `entry`=51216;
DELETE FROM `aura_event_script` WHERE (`spell_id`=51210 AND `eff_index`=0 AND `event`=3 AND `script_id`=9263101);
INSERT INTO `aura_event_script` (`spell_id`,`eff_index`,`event`,`script_id`,`comment`) VALUES
(51210,0,3,9263101,'Pawns\' Advance tick (1 s, the DBC amplitude) sets the Pawn\'s damage from the Pawn count');
DELETE FROM `conditions` WHERE `condition_entry` IN (10814003,814004,814005,814006,814007,814008,814010,814011,814012,814013,814014,8140149,814015,8140150,8140151,8140152,8140155,8140156,8140157,8140159,814016,8140160,8140161,8140163,8140164,8140165,8140166,8140168,8140169,814017,8140170,8140171,8140172,8140173,8140174,8140176,814018,814019,814020,814021,814022,814023,814024,814025,814026,814027,814028,814029,814030,814031,814036);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(10814003,-1,814004,814005,814006,0,0),
(814004,1,51100,0,0,0,1),
(814005,1,51101,0,0,0,1),
(814006,1,51107,0,0,0,1),
(814007,1,51125,0,0,0,2),
(814008,1,51125,0,0,0,3),
(814010,20,59989,100,0,0,3),
(814011,1,51176,0,0,0,2),
(814012,1,51176,0,0,0,3),
(814013,20,59997,100,0,0,3),
(814014,20,59998,100,0,0,3),
(8140149,1038,100,2,0,0,0),
(814015,-1,814013,814014,0,0,0),
(8140150,-1,116,8140149,0,0,0),
(8140151,35,8140101,0,1,1,0),
(8140152,35,8140101,0,1,1,1),
(8140155,1085,51109,4,1,0,0),
(8140156,35,8140102,0,1,1,0),
(8140157,35,8140102,1,1,1,1),
(8140159,1038,10,2,14,0,0),
(814016,1,51080,0,0,0,1),
(8140160,1038,10,2,14,0,1),
(8140161,20,59997,100,0,1,1),
(8140163,20,59998,100,0,1,1),
(8140164,-1,8140161,8140163,0,0,0),
(8140165,1041,666,2,6,0,2),
(8140166,1041,333,2,6,0,2),
(8140168,20,59981,300,0,0,2),
(8140169,35,8140102,1,1,1,0),
(814017,20,59971,100,0,1,3),
(8140170,-2,8140157,5500918,0,0,0),
(8140171,-1,8140156,8140170,0,0,0),
(8140172,-1,8140156,8140170,0,0,1),
(8140173,-1,814036,8140172,0,0,0),
(8140174,20,59967,100,0,0,2),
(8140176,-1,814004,814005,814006,189002,0),
(814018,20,59968,100,0,1,3),
(814019,20,59970,100,0,1,3),
(814020,20,59971,100,0,1,2),
(814021,20,59968,100,0,1,2),
(814022,20,59970,100,0,1,2),
(814023,-1,814017,814018,814019,0,0),
(814024,-2,814020,814021,814022,0,0),
(814025,20,59971,100,1,0,2),
(814026,20,59968,100,1,0,2),
(814027,20,59970,100,1,0,2),
(814028,20,59972,40,1,0,2),
(814029,1041,74,2,0,0,0),
(814030,1,51228,0,0,0,2),
(814031,-1,814026,814028,0,0,0),
(814036,-1,814023,814030,0,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (5999111);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(5999111,59991,0,17,0,100,1,59990,0,0,0,5999111,0,0,'Kruul - a Nether Infernal summoned (Call from the Twisting Nether): Root and Inferno Effect on it');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (5999111,8140217,8140218,8140219,8140220,8140221);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5999111,0,0,15,22707,6,0,0,0,0,0,5,0,0,0,0,0,0,0,0,0,'Nether Infernal - Root on itself'),
(5999111,0,1,15,51167,6,0,0,0,0,0,5,0,0,0,0,0,0,0,0,0,'Nether Infernal - Inferno Effect on itself'),
(8140217,0,0,15,51229,1,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'the King - King\'s Fury at himself, his other cast cut'),
(8140217,0,1,65,8140102,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the King - a King\'s Fury under way'),
(8140217,0,2,65,8140102,0,1,2,0,0,0,0,0,0,0,0,0,0,0,0,0,'the King - one King\'s Fury less'),
(8140218,0,0,62,8140102,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the map - the count of King\'s Furies ends'),
(8140219,0,0,68,8140001,2,59973,300,0,0,0,0,0,0,0,0,0,0,0,0,0,'Sanv Tas\'dal - every Rift Portal within 300 yd gone'),
(8140220,0,0,14,51096,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Keeper Gnarlmoon - Worgen Dimension off'),
(8140221,0,0,14,51096,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Keeper Gnarlmoon - Worgen Dimension off');
DELETE FROM `generic_scripts` WHERE `id` IN (8140001,8140002,8140003,8140004,8140005,8140006,8140007,8140008,8140009,8140010,8140011,8140012,8140013,8140014,8140015,8140016,8140017,8140018,8140019,8140020,8140022,8140024,8140025,8140026,8140027,8140028,8140029,8140030,8140031,8140101,8140102,8140103,9263101);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(8140001,0,0,18,0,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Upper Karazhan Halls - a summon gone'),
(8140002,8000,0,48,100,1,0,0,0,0,0,16916,0,0,0,0,0,0,0,0,0,'Unstable Magic Zone - dead after 8 s'),
(8140003,0,0,15,51104,2,0,0,0,0,0,18,0,0,0,0,0,0,0,0,116,'Unstable Magic Zone - Unstable Magic, the burst, at a living player'),
(8140004,0,0,15,51112,0,0,0,3,0,4,16,0,0,0,0,0,0,0,0,0,'Echo of Medivh - Pyroblast at a random player in sight'),
(8140005,0,0,15,51113,0,0,0,3,0,4,16,0,0,0,0,0,0,0,0,0,'Echo of Medivh - Flamestrike at a random player in sight'),
(8140006,0,0,15,51114,0,0,0,3,0,4,16,0,0,0,0,0,0,0,0,0,'Echo of Medivh - Frost Nova at a random player in sight'),
(8140007,0,0,15,51116,0,0,0,3,0,4,16,0,0,0,0,0,0,0,0,0,'Echo of Medivh - Arcane Blast at a random player in sight'),
(8140008,0,0,15,51118,0,0,0,3,0,4,16,0,0,0,0,0,0,0,0,0,'Echo of Medivh - Frostbolt at a random player in sight'),
(8140009,0,0,15,51120,0,0,0,3,0,4,16,0,0,0,0,0,0,0,0,0,'Echo of Medivh - Arcane Bolt at a random player in sight'),
(8140010,0,0,15,51122,0,0,0,3,0,4,16,0,0,0,0,0,0,0,0,814007,'Echo of Medivh - Shadow Bolt at a random player in sight, in Shadowform'),
(8140010,0,1,15,51121,0,0,0,3,0,4,16,0,0,0,0,0,0,0,0,814008,'Echo of Medivh - Shadebolt at a random player in sight, out of Shadowform'),
(8140011,0,0,39,8140004,8140005,8140006,0,0,0,0,16,33,33,34,0,0,0,0,0,0,'Echo of Medivh - Pyroblast, Flamestrike or Frost Nova'),
(8140012,0,0,39,8140007,8140008,8140009,0,0,0,0,16,33,33,34,0,0,0,0,0,0,'Echo of Medivh - Arcane Blast, Frostbolt or Arcane Missiles'),
(8140013,0,0,188,0,1,0,0,61946,100,10,18,0,0,0,0,0,0,0,0,0,'Manascale Ley-Seeker - one of the four watchers: into the list of Incantagos'),
(8140013,0,1,35,0,0,0,0,61946,100,10,16,0,0,0,0,0,0,0,0,0,'Manascale Ley-Seeker - faces Incantagos'),
(8140013,0,2,15,51187,0,0,0,61946,100,10,16,0,0,0,0,0,0,0,0,0,'Manascale Ley-Seeker - Targeted Arcane Channeling at Incantagos'),
(8140014,0,0,32,1000,0,1,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Manascale Ley-Seeker - dead: no stack of his'),
(8140014,0,1,15,51176,2,0,0,0,0,0,22,0,0,0,0,0,0,0,0,0,'Incantagos - Draconic Ley Charge, a stack for a living watcher'),
(8140015,0,0,44,1,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Incantagos - phase 1: no watcher left'),
(8140016,1,0,0,2,0,0,0,0,0,0,16,52134,0,0,0,0,0,0,0,814012,'Incantagos - emotes "%s becomes vulnerable to attacks."'),
(8140017,0,0,15,51184,0,0,0,0,0,1,16,0,0,0,0,0,0,0,0,0,'Incantagos - Arcane Missiles at his victim'),
(8140018,0,0,15,51182,0,0,0,0,0,1,16,0,0,0,0,0,0,0,0,0,'Incantagos - Guided Ley-Beam at his victim'),
(8140019,0,0,74,51081,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'a player - the Red Moon, from Keeper Gnarlmoon'),
(8140020,0,0,74,51080,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'a player - the Blue Moon, from Keeper Gnarlmoon'),
(8140022,0,0,49,1,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'an owl - into the fight with the zone'),
(8140024,0,0,26,0,0,0,0,50,0,26,16,0,0,0,0,0,0,0,0,0,'a rift draenei - at the nearest hostile player within 50 yd'),
(8140025,0,0,39,8140026,8140027,8140028,0,0,0,0,16,10,10,80,0,0,0,0,0,0,'Rift Portal - a Shadow-Lost Draenei (1 in 10), a Draenei Netherwalker (1 in 10) or a Rift-Lost Draenei'),
(8140026,0,0,10,59979,30000,0,0,0,0,0,16,0,8140024,-1,2,0,0,0,0,0,'Rift Portal - a Shadow-Lost Draenei for 30 s, at the nearest hostile player'),
(8140027,0,0,10,59978,30000,0,0,0,0,0,16,0,8140024,-1,2,0,0,0,0,0,'Rift Portal - a Draenei Netherwalker for 30 s, at the nearest hostile player'),
(8140028,0,0,10,59975,30000,0,0,0,0,0,16,0,8140024,-1,2,0,0,0,0,0,'Rift Portal - a Rift-Lost Draenei for 30 s, at the nearest hostile player'),
(8140029,0,0,39,8140030,8140031,0,0,0,0,0,16,50,50,0,0,0,0,0,0,0,'Rift Portal - a Draenei Riftwalker or a Draenei Riftstalker'),
(8140030,0,0,10,59977,30000,0,0,0,0,0,16,0,8140024,-1,2,0,0,0,0,0,'Rift Portal - a Draenei Riftwalker for 30 s, at the nearest hostile player'),
(8140031,0,0,10,59976,30000,0,0,0,0,0,16,0,8140024,-1,2,0,0,0,0,0,'Rift Portal - a Draenei Riftstalker for 30 s, at the nearest hostile player'),
(8140101,0,0,62,8140101,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the map - an earlier count ends'),
(8140101,0,1,61,8140101,5,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the map - a count of the players, for 5 s'),
(8140101,0,2,65,8140101,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the map - the count starts at 1'),
(8140101,0,3,68,8140103,5,0,0,0,0,0,4,8140150,0,0,0,0,0,0,0,0,'Keeper Gnarlmoon - every living player within 100 yd adds 1 to the count'),
(8140101,100,0,68,8140102,5,0,0,0,0,0,516,8140150,0,0,0,0,0,0,0,0,'Keeper Gnarlmoon - every living player within 100 yd, in the same order, takes his moon'),
(8140102,0,0,39,8140019,0,0,0,0,0,0,16,100,0,0,0,0,0,0,0,8140151,'a living player - the Red Moon while the count holds'),
(8140102,0,1,39,8140020,0,0,0,0,0,0,16,100,0,0,0,0,0,0,0,8140152,'a living player - the Blue Moon once the count is spent'),
(8140102,0,2,65,8140101,0,2,2,0,0,0,0,0,0,0,0,0,0,0,0,0,'the map - the count down by 2'),
(8140103,0,0,65,8140101,0,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,'the map - one player counted'),
(9263101,0,0,109,0,0,100,0,0,0,0,16,-1,0,0,0,1.2999999523162842,0,1,0,0,'Pawn\'s Advance: main hand = template x max(1, (Pawns within 100 yd incl. self and dead - 1) x 1.3) (C++ spell_pawns_advance)');
DELETE FROM `spell_scripts` WHERE `id` IN (51203,51205);
INSERT INTO `spell_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(51203,0,0,48,6000,0,0,0,0,0,0,5,4,0,0,0,0,0,0,0,9262007,'Overflowing Hatred - 6000 damage unless the victim is Sanv Tas\'dal or a Rift Elemental (spell_overflowing_hatred)'),
(51205,0,0,48,12000,0,0,0,0,0,0,5,64,0,0,0,0,0,0,0,9262006,'Rift Feedback - 12000 damage unless the victim is Sanv Tas\'dal or has Curse of the Rift (spell_rift_feedback)');
UPDATE `creature_template` SET `spell_list_id`=0 WHERE `entry` IN (59967) AND `spell_list_id`=599670;
