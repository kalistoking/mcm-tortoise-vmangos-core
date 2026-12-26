-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
DELETE FROM `creature_ai_scripts` WHERE `id`=571205;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(571205,0,0,37,5,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,109060,'Zolo - Set Instance Data');
DELETE FROM `creature_ai_scripts` WHERE `id`=571303;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(571303,0,0,37,5,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,109060,'Gasher - Set Instance Data');
DELETE FROM `creature_ai_scripts` WHERE `id`=571405;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(571405,0,0,37,5,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,109060,'Loro - Set Instance Data');
DELETE FROM `creature_ai_scripts` WHERE `id`=571505;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(571505,0,0,37,5,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,109060,'Hukku - Set Instance Data');
DELETE FROM `creature_ai_scripts` WHERE `id`=571604;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(571604,0,0,37,5,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,109060,'Zul Lor - Set Instance Data');
DELETE FROM `creature_ai_scripts` WHERE `id`=571705;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(571705,0,0,37,5,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,109060,'Mijan - Set Instance Data');
DELETE FROM `conditions` WHERE `condition_entry` IN (10109000,10109040,10109041,10109042,10109043,10109044,10109045,10109046,10109047,10109048,10109049,10109050,10109051,109020,109035,109036,109038,109039,109052,109053,109054,109055,109056,109057,109058,109059,109060,531028);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(10109000,-1,230121,230064,0,0,0),
(10109040,-1,10109000,531028,0,0,0),
(10109041,-1,10109000,109031,0,0,0),
(10109042,-1,10109000,109035,0,0,0),
(10109043,-1,10109000,229213,0,0,0),
(10109044,-1,10109000,109036,0,0,0),
(10109045,-1,10109000,109032,0,0,0),
(10109046,-1,10109000,109037,0,0,0),
(10109047,-1,10109000,48002,0,0,0),
(10109048,-1,10109000,109038,0,0,0),
(10109049,-1,10109000,109033,0,0,0),
(10109050,-1,10109000,109039,0,0,0),
(10109051,-1,10109000,109034,0,0,0),
(109020,33,109,0,0,0,0),
(109035,34,11,1,0,0,1),
(109036,34,11,2,0,0,1),
(109038,34,11,4,0,0,1),
(109039,34,11,5,0,0,1),
(109052,20,5712,300,0,0,3),
(109053,20,5713,300,0,0,3),
(109054,20,5714,300,0,0,3),
(109055,20,5715,300,0,0,3),
(109056,20,5716,300,0,0,3),
(109057,20,5717,300,0,0,3),
(109058,-1,109052,109053,109054,109055,0),
(109059,-1,109056,109057,0,0,0),
(109060,-1,109058,109059,0,0,0),
(531028,34,11,0,0,0,1);
DELETE FROM `creature_ai_events` WHERE `id` IN (1536201,1536202,570903,571012,572103,858002);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(1536201,15362,0,11,0,100,1,0,0,0,0,1536201,0,0,'Malfurion Stormrage - spawned: no quest, no gossip'),
(1536202,15362,109020,11,0,100,1,0,0,0,0,1536202,0,0,'Malfurion Stormrage - in the temple: not visible, the walls tremble, then he appears'),
(570903,5709,43001,4,0,100,0,0,0,0,0,570903,0,0,'Shade of Eranikus - aggro: stands, the dragonkin within 300 yd join (the instance)'),
(571012,5710,43001,4,0,100,0,0,0,0,0,571012,0,0,'Jammal\'an - aggro: the trolls within 150 yd join (the instance)'),
(572103,5721,43001,4,0,100,0,0,0,0,0,572103,0,0,'Dreamscythe - aggro: Turn back! (the instance\'s line)'),
(858002,8580,43001,4,0,100,0,0,0,0,0,858002,0,0,'Atal\'alarion - aggro: the yell when he came, else back and hidden (the instance)');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (1536201,1536202,570903,571012,572103,858002);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1536201,0,0,4,147,3,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Malfurion Stormrage - no quest, no gossip'),
(1536202,0,0,103,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Malfurion Stormrage - not visible until he appears'),
(1536202,0,1,0,2,0,0,0,0,0,0,0,11191,0,0,0,0,0,0,0,0,'Malfurion Stormrage - the walls tremble'),
(1536202,0,2,39,1090002,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'Malfurion Stormrage - he appears and speaks'),
(570903,0,0,28,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Shade of Eranikus - stands'),
(570903,0,1,68,1090039,2,5277,300,0,0,0,0,0,0,0,0,0,0,0,0,0,'Shade of Eranikus - the 5277 within 300 yd into the fight'),
(570903,0,2,68,1090039,2,5280,300,0,0,0,0,0,0,0,0,0,0,0,0,0,'Shade of Eranikus - the 5280 within 300 yd into the fight'),
(570903,0,3,68,1090039,2,8319,300,0,0,0,0,0,0,0,0,0,0,0,0,0,'Shade of Eranikus - the 8319 within 300 yd into the fight'),
(570903,0,4,68,1090039,2,5283,300,0,0,0,0,0,0,0,0,0,0,0,0,0,'Shade of Eranikus - the 5283 within 300 yd into the fight'),
(571012,0,0,68,1090039,2,5263,150,0,0,0,0,0,0,0,0,0,0,0,0,0,'Jammal\'an - the 5263 within 150 yd into the fight'),
(571012,0,1,68,1090039,2,5271,150,0,0,0,0,0,0,0,0,0,0,0,0,0,'Jammal\'an - the 5271 within 150 yd into the fight'),
(571012,0,2,68,1090039,2,5273,150,0,0,0,0,0,0,0,0,0,0,0,0,0,'Jammal\'an - the 5273 within 150 yd into the fight'),
(572103,0,0,0,6,0,0,0,0,0,0,0,6220,0,0,0,0,0,0,0,0,'Dreamscythe - Turn back! Do not wake the dreamer!'),
(858002,0,0,0,1,0,0,0,0,0,0,0,6216,0,0,0,0,0,0,0,33003,'Atal\'alarion - \'I\'ll feast on your bones!\''),
(858002,0,1,16,5860,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,33003,'Atal\'alarion - the yell\'s sound'),
(858002,0,2,33,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,230064,'Atal\'alarion - not come yet: back'),
(858002,0,3,4,46,33554946,1,0,0,0,0,0,0,0,0,0,0,0,0,0,230064,'Atal\'alarion - not selectable, spawning, immune to NPCs (hidden)');
DELETE FROM `gameobject_spawn_state` WHERE (`guid`=399323 AND `ord`=0);
INSERT INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
(399323,0,230211,0,0,0,0,0,'Jammal\'an\'s barrier - open once the protectors are done (OnObjectCreate)');
DELETE FROM `gameobject_use_generic_script` WHERE (`entry`=148830 AND `script_id`=1090040) OR (`entry`=148831 AND `script_id`=1090041) OR (`entry`=148832 AND `script_id`=1090042) OR (`entry`=148833 AND `script_id`=1090043) OR (`entry`=148834 AND `script_id`=1090044) OR (`entry`=148835 AND `script_id`=1090045);
INSERT INTO `gameobject_use_generic_script` (`entry`,`script_id`,`condition_id`,`flags`,`comment`) VALUES
(148830,1090040,10109000,2,'Atal\'ai Statue S (148830): used while the statues are open and no go_atalai_light: the order, the light or a trap'),
(148831,1090041,10109000,2,'Atal\'ai Statue N (148831): used while the statues are open and no go_atalai_light: the order, the light or a trap'),
(148832,1090042,10109000,2,'Atal\'ai Statue SW (148832): used while the statues are open and no go_atalai_light: the order, the light or a trap'),
(148833,1090043,10109000,2,'Atal\'ai Statue SE (148833): used while the statues are open and no go_atalai_light: the order, the light or a trap'),
(148834,1090044,10109000,2,'Atal\'ai Statue NW (148834): used while the statues are open and no go_atalai_light: the order, the light or a trap'),
(148835,1090045,10109000,2,'Atal\'ai Statue NE (148835): used while the statues are open and no go_atalai_light: the order, the light or a trap');
DELETE FROM `generic_scripts` WHERE `id` IN (1090002,1090003,1090004,1090005,1090006,1090007,1090008,1090009,1090010,1090011,1090012,1090013,1090014,1090015,1090016,1090017,1090018,1090019,1090020,1090021,1090022,1090023,1090024,1090025,1090026,1090027,1090028,1090029,1090030,1090031,1090032,1090033,1090034,1090035,1090036,1090037,1090038,1090039,1090040,1090041,1090042,1090043,1090044,1090045,1090046,1090047,1090048,1090049,1090050,1090051,1090052);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1090002,0,0,113,1090046,3000,3000,0,0,0,0,20,0,0,0,0,0,0,0,0,0,'Malfurion Stormrage - he appears in 3 s'),
(1090003,0,0,39,1090015,1090016,1090017,0,34521,0,11,1042,0,0,0,0,0,0,0,0,0,'Atal\'ai Statue S (148830) - out of order: one of its three traps (a third each)'),
(1090004,0,0,39,1090018,1090019,1090020,0,34521,0,11,1042,0,0,0,0,0,0,0,0,0,'Atal\'ai Statue N (148831) - out of order: one of its three traps (a third each)'),
(1090005,0,0,39,1090021,1090022,1090023,0,34521,0,11,1042,0,0,0,0,0,0,0,0,0,'Atal\'ai Statue SW (148832) - out of order: one of its three traps (a third each)'),
(1090006,0,0,39,1090024,1090025,1090026,0,34521,0,11,1042,0,0,0,0,0,0,0,0,0,'Atal\'ai Statue SE (148833) - out of order: one of its three traps (a third each)'),
(1090007,0,0,39,1090027,1090028,1090029,0,34521,0,11,1042,0,0,0,0,0,0,0,0,0,'Atal\'ai Statue NW (148834) - out of order: one of its three traps (a third each)'),
(1090008,0,0,39,1090030,1090031,1090032,0,34521,0,11,1042,0,0,0,0,0,0,0,0,0,'Atal\'ai Statue NE (148835) - out of order: one of its three traps (a third each)'),
(1090009,0,0,4,9,16,1,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Atal\'ai Statue S (148830) - used in order: no more interaction'),
(1090009,0,1,9,315000,3600000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Atal\'ai Statue S (148830) - used in order: its small light 315000'),
(1090009,0,2,37,11,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Atal\'ai Statue S (148830) - used in order: the statue counter up (11)'),
(1090010,0,0,4,9,16,1,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Atal\'ai Statue N (148831) - used in order: no more interaction'),
(1090010,0,1,9,315001,3600000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Atal\'ai Statue N (148831) - used in order: its small light 315001'),
(1090010,0,2,37,11,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Atal\'ai Statue N (148831) - used in order: the statue counter up (11)'),
(1090011,0,0,4,9,16,1,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Atal\'ai Statue SW (148832) - used in order: no more interaction'),
(1090011,0,1,9,315002,3600000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Atal\'ai Statue SW (148832) - used in order: its small light 315002'),
(1090011,0,2,37,11,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Atal\'ai Statue SW (148832) - used in order: the statue counter up (11)'),
(1090012,0,0,4,9,16,1,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Atal\'ai Statue SE (148833) - used in order: no more interaction'),
(1090012,0,1,9,315003,3600000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Atal\'ai Statue SE (148833) - used in order: its small light 315003'),
(1090012,0,2,37,11,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Atal\'ai Statue SE (148833) - used in order: the statue counter up (11)'),
(1090013,0,0,4,9,16,1,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Atal\'ai Statue NW (148834) - used in order: no more interaction'),
(1090013,0,1,9,315004,3600000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Atal\'ai Statue NW (148834) - used in order: its small light 315004'),
(1090013,0,2,37,11,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Atal\'ai Statue NW (148834) - used in order: the statue counter up (11)'),
(1090014,0,0,4,9,16,1,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Atal\'ai Statue NE (148835) - used in order: no more interaction'),
(1090014,0,1,9,315005,3600000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Atal\'ai Statue NE (148835) - used in order: its small light 315005'),
(1090014,0,2,37,11,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Atal\'ai Statue NE (148835) - used in order: the statue counter up (11)'),
(1090014,0,3,39,1090033,0,0,0,0,0,0,16,100,0,0,0,0,0,0,0,0,'Atal\'ai Statue NE (148835) - the sixth in order: Atal\'alarion comes'),
(1090015,0,0,13,0,0,0,0,315021,0,14,16,0,0,0,0,0,0,0,0,0,'Atal\'ai Statue S (148830) - trap 177484 (315021) sprung by Atal\'alarion'),
(1090016,0,0,13,0,0,0,0,315022,0,14,16,0,0,0,0,0,0,0,0,0,'Atal\'ai Statue S (148830) - trap 177485 (315022) sprung by Atal\'alarion'),
(1090017,0,0,13,0,0,0,0,315020,0,14,16,0,0,0,0,0,0,0,0,0,'Atal\'ai Statue S (148830) - trap 148837 (315020) sprung by Atal\'alarion'),
(1090018,0,0,13,0,0,0,0,315024,0,14,16,0,0,0,0,0,0,0,0,0,'Atal\'ai Statue N (148831) - trap 177484 (315024) sprung by Atal\'alarion'),
(1090019,0,0,13,0,0,0,0,315025,0,14,16,0,0,0,0,0,0,0,0,0,'Atal\'ai Statue N (148831) - trap 177485 (315025) sprung by Atal\'alarion'),
(1090020,0,0,13,0,0,0,0,315023,0,14,16,0,0,0,0,0,0,0,0,0,'Atal\'ai Statue N (148831) - trap 148837 (315023) sprung by Atal\'alarion'),
(1090021,0,0,13,0,0,0,0,315027,0,14,16,0,0,0,0,0,0,0,0,0,'Atal\'ai Statue SW (148832) - trap 177484 (315027) sprung by Atal\'alarion'),
(1090022,0,0,13,0,0,0,0,315028,0,14,16,0,0,0,0,0,0,0,0,0,'Atal\'ai Statue SW (148832) - trap 177485 (315028) sprung by Atal\'alarion'),
(1090023,0,0,13,0,0,0,0,315026,0,14,16,0,0,0,0,0,0,0,0,0,'Atal\'ai Statue SW (148832) - trap 148837 (315026) sprung by Atal\'alarion'),
(1090024,0,0,13,0,0,0,0,315030,0,14,16,0,0,0,0,0,0,0,0,0,'Atal\'ai Statue SE (148833) - trap 177484 (315030) sprung by Atal\'alarion'),
(1090025,0,0,13,0,0,0,0,315031,0,14,16,0,0,0,0,0,0,0,0,0,'Atal\'ai Statue SE (148833) - trap 177485 (315031) sprung by Atal\'alarion'),
(1090026,0,0,13,0,0,0,0,315029,0,14,16,0,0,0,0,0,0,0,0,0,'Atal\'ai Statue SE (148833) - trap 148837 (315029) sprung by Atal\'alarion'),
(1090027,0,0,13,0,0,0,0,315033,0,14,16,0,0,0,0,0,0,0,0,0,'Atal\'ai Statue NW (148834) - trap 177484 (315033) sprung by Atal\'alarion'),
(1090028,0,0,13,0,0,0,0,315034,0,14,16,0,0,0,0,0,0,0,0,0,'Atal\'ai Statue NW (148834) - trap 177485 (315034) sprung by Atal\'alarion'),
(1090029,0,0,13,0,0,0,0,315032,0,14,16,0,0,0,0,0,0,0,0,0,'Atal\'ai Statue NW (148834) - trap 148837 (315032) sprung by Atal\'alarion'),
(1090030,0,0,13,0,0,0,0,315036,0,14,16,0,0,0,0,0,0,0,0,0,'Atal\'ai Statue NE (148835) - trap 177484 (315036) sprung by Atal\'alarion'),
(1090031,0,0,13,0,0,0,0,315037,0,14,16,0,0,0,0,0,0,0,0,0,'Atal\'ai Statue NE (148835) - trap 177485 (315037) sprung by Atal\'alarion'),
(1090032,0,0,13,0,0,0,0,315035,0,14,16,0,0,0,0,0,0,0,0,0,'Atal\'ai Statue NE (148835) - trap 148837 (315035) sprung by Atal\'alarion'),
(1090033,0,0,0,0,0,0,0,34521,0,11,18,4485,0,0,0,0,0,0,0,0,'Atal\'alarion - the sixth statue: \'My banishment is ended!\''),
(1090033,0,1,103,1,0,0,0,34521,0,11,18,0,0,0,0,0,0,0,0,0,'Atal\'alarion - visible'),
(1090033,0,2,4,46,33554946,2,0,34521,0,11,18,0,0,0,0,0,0,0,0,0,'Atal\'alarion - selectable again'),
(1090033,0,3,9,399337,3600000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Idol of Hakkar - back for an hour'),
(1090033,0,4,9,315010,3600000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Atal\'ai Statue S - its big light 315010'),
(1090033,0,5,9,315011,3600000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Atal\'ai Statue N - its big light 315011'),
(1090033,0,6,9,315012,3600000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Atal\'ai Statue SW - its big light 315012'),
(1090033,0,7,9,315013,3600000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Atal\'ai Statue SE - its big light 315013'),
(1090033,0,8,9,315014,3600000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Atal\'ai Statue NW - its big light 315014'),
(1090033,0,9,9,315015,3600000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Atal\'ai Statue NE - its big light 315015'),
(1090033,0,10,4,9,16,1,0,27898,0,14,18,0,0,0,0,0,0,0,0,0,'Atal\'ai Statue S - no more interaction'),
(1090033,0,11,4,9,16,1,0,27899,0,14,18,0,0,0,0,0,0,0,0,0,'Atal\'ai Statue N - no more interaction'),
(1090033,0,12,4,9,16,1,0,28111,0,14,18,0,0,0,0,0,0,0,0,0,'Atal\'ai Statue SW - no more interaction'),
(1090033,0,13,4,9,16,1,0,28112,0,14,18,0,0,0,0,0,0,0,0,0,'Atal\'ai Statue SE - no more interaction'),
(1090033,0,14,4,9,16,1,0,28113,0,14,18,0,0,0,0,0,0,0,0,0,'Atal\'ai Statue NW - no more interaction'),
(1090033,0,15,4,9,16,1,0,28114,0,14,18,0,0,0,0,0,0,0,0,0,'Atal\'ai Statue NE - no more interaction'),
(1090033,0,16,37,4,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Atal\'alarion - the statues done (4 = 3)'),
(1090034,0,0,103,0,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Atal\'alarion - not visible until the sixth statue'),
(1090034,0,1,4,46,33554946,1,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Atal\'alarion - not selectable, spawning, immune to NPCs (hidden)'),
(1090035,0,0,4,46,33554946,1,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Shade of Eranikus - not selectable, spawning, immune to NPCs (hidden)'),
(1090035,0,1,28,3,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Shade of Eranikus - asleep'),
(1090036,0,0,103,0,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Dreamscythe / Weaver - not visible until Jammal\'an dies'),
(1090036,0,1,4,46,33554946,1,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Dreamscythe / Weaver - not selectable, spawning, immune to NPCs (hidden)'),
(1090036,0,2,20,0,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Dreamscythe / Weaver - idle'),
(1090037,0,0,80,0,0,0,0,399323,0,14,16,0,0,0,0,0,0,0,0,0,'Jammal\'an\'s barrier - open once the six protectors are dead'),
(1090037,0,1,0,6,0,0,0,39737,0,11,18,4490,0,0,0,0,0,0,0,0,'Jammal\'an - \'The shield be down! Rise up Atal\'ai!\''),
(1090037,0,2,16,5861,4,0,0,39737,0,11,18,0,0,0,0,0,0,0,0,0,'Jammal\'an - the zone yell\'s sound'),
(1090038,0,0,4,46,33554946,2,0,39842,0,11,18,0,0,0,0,0,0,0,0,0,'Shade of Eranikus - selectable again'),
(1090038,0,1,103,1,0,0,0,1177976,0,11,18,0,0,0,0,0,0,0,0,0,'Dreamscythe - visible'),
(1090038,0,2,4,46,33554946,2,0,1177976,0,11,18,0,0,0,0,0,0,0,0,0,'Dreamscythe - selectable again'),
(1090038,0,3,20,2,1,0,0,1177976,0,11,18,0,0,0,0,0,0,0,0,0,'Dreamscythe - on his waypoints'),
(1090038,0,4,0,0,0,0,0,1177976,0,11,18,4364,0,0,0,0,0,0,0,0,'Dreamscythe - \'You know not what you do!\''),
(1090038,0,5,103,1,0,0,0,1177977,0,11,18,0,0,0,0,0,0,0,0,0,'Weaver - visible'),
(1090038,0,6,4,46,33554946,2,0,1177977,0,11,18,0,0,0,0,0,0,0,0,0,'Weaver - selectable again'),
(1090038,0,7,20,2,1,0,0,1177977,0,11,18,0,0,0,0,0,0,0,0,0,'Weaver - on his waypoints'),
(1090039,0,0,49,1,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'The pulled creature - in combat with the zone (SetInCombatWithZone)'),
(1090040,0,0,37,4,1,0,0,0,0,0,16,0,0,0,0,0,0,0,0,10109000,'Atal\'ai Statue S (148830) - the statue event in progress (4): order, light or trap'),
(1090040,0,1,39,1090003,0,0,0,0,0,0,16,100,0,0,0,0,0,0,0,10109040,'Atal\'ai Statue S (148830) - out of order: a trap at the statue'),
(1090040,0,2,39,1090009,0,0,0,0,0,0,16,100,0,0,0,0,0,0,0,10109041,'Atal\'ai Statue S (148830) - in order: the statue is lit and counted'),
(1090041,0,0,37,4,1,0,0,0,0,0,16,0,0,0,0,0,0,0,0,10109000,'Atal\'ai Statue N (148831) - the statue event in progress (4): order, light or trap'),
(1090041,0,1,39,1090004,0,0,0,0,0,0,16,100,0,0,0,0,0,0,0,10109042,'Atal\'ai Statue N (148831) - out of order: a trap at the statue'),
(1090041,0,2,39,1090010,0,0,0,0,0,0,16,100,0,0,0,0,0,0,0,10109043,'Atal\'ai Statue N (148831) - in order: the statue is lit and counted'),
(1090042,0,0,37,4,1,0,0,0,0,0,16,0,0,0,0,0,0,0,0,10109000,'Atal\'ai Statue SW (148832) - the statue event in progress (4): order, light or trap'),
(1090042,0,1,39,1090005,0,0,0,0,0,0,16,100,0,0,0,0,0,0,0,10109044,'Atal\'ai Statue SW (148832) - out of order: a trap at the statue'),
(1090042,0,2,39,1090011,0,0,0,0,0,0,16,100,0,0,0,0,0,0,0,10109045,'Atal\'ai Statue SW (148832) - in order: the statue is lit and counted'),
(1090043,0,0,37,4,1,0,0,0,0,0,16,0,0,0,0,0,0,0,0,10109000,'Atal\'ai Statue SE (148833) - the statue event in progress (4): order, light or trap'),
(1090043,0,1,39,1090006,0,0,0,0,0,0,16,100,0,0,0,0,0,0,0,10109046,'Atal\'ai Statue SE (148833) - out of order: a trap at the statue'),
(1090043,0,2,39,1090012,0,0,0,0,0,0,16,100,0,0,0,0,0,0,0,10109047,'Atal\'ai Statue SE (148833) - in order: the statue is lit and counted'),
(1090044,0,0,37,4,1,0,0,0,0,0,16,0,0,0,0,0,0,0,0,10109000,'Atal\'ai Statue NW (148834) - the statue event in progress (4): order, light or trap'),
(1090044,0,1,39,1090007,0,0,0,0,0,0,16,100,0,0,0,0,0,0,0,10109048,'Atal\'ai Statue NW (148834) - out of order: a trap at the statue'),
(1090044,0,2,39,1090013,0,0,0,0,0,0,16,100,0,0,0,0,0,0,0,10109049,'Atal\'ai Statue NW (148834) - in order: the statue is lit and counted'),
(1090045,0,0,37,4,1,0,0,0,0,0,16,0,0,0,0,0,0,0,0,10109000,'Atal\'ai Statue NE (148835) - the statue event in progress (4): order, light or trap'),
(1090045,0,1,39,1090008,0,0,0,0,0,0,16,100,0,0,0,0,0,0,0,10109050,'Atal\'ai Statue NE (148835) - out of order: a trap at the statue'),
(1090045,0,2,39,1090014,0,0,0,0,0,0,16,100,0,0,0,0,0,0,0,10109051,'Atal\'ai Statue NE (148835) - in order: the statue is lit and counted'),
(1090046,0,0,103,1,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Malfurion Stormrage - seen'),
(1090046,0,1,1,15,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Malfurion Stormrage - roars'),
(1090046,0,2,15,20761,2,0,0,0,0,0,20,0,0,0,0,0,0,0,0,1000,'Malfurion Stormrage - the resurrection visual'),
(1090046,0,3,113,1090047,1500,1500,0,0,0,0,20,0,0,0,0,0,0,0,0,0,'Malfurion Stormrage - bows in 1.5 s'),
(1090047,0,0,1,2,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Malfurion Stormrage - bows'),
(1090047,0,1,113,1090048,2000,2000,0,0,0,0,20,0,0,0,0,0,0,0,0,0,'Malfurion Stormrage - his first line in 2 s'),
(1090048,0,0,0,0,0,0,0,0,0,0,16,11193,0,0,0,0,0,0,0,0,'Malfurion Stormrage - his first line'),
(1090048,0,1,113,1090049,10000,10000,0,0,0,0,20,0,0,0,0,0,0,0,0,0,'Malfurion Stormrage - his second line in 10 s'),
(1090049,0,0,0,0,0,0,0,0,0,0,16,11194,0,0,0,0,0,0,0,0,'Malfurion Stormrage - his second line'),
(1090049,0,1,113,1090050,10000,10000,0,0,0,0,20,0,0,0,0,0,0,0,0,0,'Malfurion Stormrage - his third line in 10 s'),
(1090050,0,0,0,0,0,0,0,0,0,0,16,11195,0,0,0,0,0,0,0,0,'Malfurion Stormrage - his third line'),
(1090050,0,1,113,1090051,8000,8000,0,0,0,0,20,0,0,0,0,0,0,0,0,0,'Malfurion Stormrage - his fourth line in 8 s'),
(1090051,0,0,0,0,0,0,0,0,0,0,16,11196,0,0,0,0,0,0,0,0,'Malfurion Stormrage - his fourth line'),
(1090051,0,1,113,1090052,5000,5000,0,0,0,0,20,0,0,0,0,0,0,0,0,0,'Malfurion Stormrage - his quest and gossip in 5 s'),
(1090052,0,0,4,147,3,1,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Malfurion Stormrage - his quest and gossip');
DELETE FROM `instance_data_slot` WHERE (`map`=109 AND `slot`=10) OR (`map`=109 AND `slot`=11) OR (`map`=109 AND `slot`=4) OR (`map`=109 AND `slot`=5) OR (`map`=109 AND `slot`=6) OR (`map`=109 AND `slot`=7) OR (`map`=109 AND `slot`=8) OR (`map`=109 AND `slot`=9);
INSERT INTO `instance_data_slot` (`map`,`slot`,`flags`,`name`) VALUES
(109,10,20,'the eternal flames lit (0-3), never loaded; a 3 saves the encounters'),
(109,11,4,'statues used right (0-6), never saved'),
(109,4,17,'Atal\'alarion, the statues (1 in progress, 3 done)'),
(109,5,17,'the protectors (3 done once all six are dead)'),
(109,6,17,'Jammal\'an (1 in progress, 3 done)'),
(109,7,17,'Malfurion'),
(109,8,17,'the Avatar of Hakkar'),
(109,9,17,'the Shade of Eranikus (1 in progress, 3 done)');
DELETE FROM `instance_hook_script` WHERE (`map`=109 AND `event`=0 AND `entry`=5709 AND `script_id`=1090035) OR (`map`=109 AND `event`=0 AND `entry`=5720 AND `script_id`=1090036) OR (`map`=109 AND `event`=0 AND `entry`=5721 AND `script_id`=1090036) OR (`map`=109 AND `event`=0 AND `entry`=8580 AND `script_id`=1090034) OR (`map`=109 AND `event`=1 AND `entry`=5710 AND `script_id`=1090038) OR (`map`=109 AND `event`=1 AND `entry`=5712 AND `script_id`=1090037) OR (`map`=109 AND `event`=1 AND `entry`=5713 AND `script_id`=1090037) OR (`map`=109 AND `event`=1 AND `entry`=5714 AND `script_id`=1090037) OR (`map`=109 AND `event`=1 AND `entry`=5715 AND `script_id`=1090037) OR (`map`=109 AND `event`=1 AND `entry`=5716 AND `script_id`=1090037) OR (`map`=109 AND `event`=1 AND `entry`=5717 AND `script_id`=1090037);
INSERT INTO `instance_hook_script` (`map`,`event`,`entry`,`script_id`,`condition_id`,`comment`) VALUES
(109,0,5709,1090035,229237,'Shade of Eranikus - created before Jammal\'an is dead: asleep'),
(109,0,5720,1090036,229237,'Weaver - created before Jammal\'an is dead: hidden'),
(109,0,5721,1090036,229237,'Dreamscythe - created before Jammal\'an is dead: hidden'),
(109,0,8580,1090034,230064,'Atal\'alarion - created before the sixth statue: hidden'),
(109,1,5710,1090038,0,'Jammal\'an - dead: Eranikus wakes to selectable, the dragons come'),
(109,1,5712,1090037,109060,'Zolo - dead: the barrier and the yell once all six are dead'),
(109,1,5713,1090037,109060,'Gasher - dead: the barrier and the yell once all six are dead'),
(109,1,5714,1090037,109060,'Loro - dead: the barrier and the yell once all six are dead'),
(109,1,5715,1090037,109060,'Hukku - dead: the barrier and the yell once all six are dead'),
(109,1,5716,1090037,109060,'Zul\'Lor - dead: the barrier and the yell once all six are dead'),
(109,1,5717,1090037,109060,'Mijan - dead: the barrier and the yell once all six are dead');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(109031,34,11,0,0,0,0),
(109032,34,11,2,0,0,0),
(109033,34,11,4,0,0,0),
(109034,34,11,5,0,0,0),
(109037,34,11,3,0,0,1),
(229213,34,11,1,0,0,0),
(230211,-1,43001,33004,0,0,0),
(33004,34,5,3,0,0,0);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (15362) AND `ai_name`='';
