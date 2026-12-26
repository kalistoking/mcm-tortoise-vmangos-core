-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
UPDATE `creature_spells` SET `delayInitialMin_1`=1, `delayInitialMax_1`=3, `delayRepeatMax_1`=15 WHERE `entry`=49620;
DELETE FROM `conditions` WHERE `condition_entry` IN (1150001,1150002,1150003,1150004,1150005,1150006,1150008,1150060,1150061,1150062,1150063,1150064,1150065,1150066,1150067,1150068);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(1150001,1025,4,100,1249,0,0),
(1150002,36,1150020,0,0,0,0),
(1150003,-1,1150001,999,1150002,0,0),
(1150004,-2,230130,1150003,0,0,0),
(1150005,1047,1150020,70044,0,0,0),
(1150006,-1,509001,3314,0,0,0),
(1150008,35,1150020,1,1,0,1),
(1150060,8,1248,0,0,0,0),
(1150061,9,1248,2,0,0,0),
(1150062,-2,1150060,1150061,0,0,0),
(1150063,1022,1249,1,0,0,0),
(1150064,20,4962,20,0,0,3),
(1150065,-2,1150064,1150002,0,0,0),
(1150066,-1,1150062,1150063,1150065,0,0),
(1150067,-1,1150062,1150063,1150065,0,1),
(1150068,-1,1150065,3314,0,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (1150030,1150031,1150032,1150033,1150034,1150035,1150036,1150037);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(1150030,4962,1150002,29,0,100,1,2,3,0,0,1150030,0,0,'Tapoke Slim Jahn - the mailbox: run, faction 189'),
(1150031,4962,1150002,29,0,100,1,2,9,0,0,1150031,0,0,'Tapoke Slim Jahn - the gate: the escape failed'),
(1150032,4962,1150008,4,0,100,0,0,0,0,0,1150032,0,0,'Tapoke Slim Jahn - aggro: Call Friends'),
(1150033,4962,1150002,2,0,100,0,20,0,0,0,1150033,0,0,'Tapoke Slim Jahn - 20 pct while he runs: the surrender'),
(1150034,4962,0,11,0,100,1,2,0,0,0,1150034,0,0,'Tapoke Slim Jahn - respawned: Mikhail says he is back'),
(1150035,4971,0,11,0,100,1,0,0,0,0,1150035,0,0,'Slim Friend - spawned: the poison aura'),
(1150036,4962,0,6,0,100,0,0,0,0,0,1150036,0,0,'Tapoke Slim Jahn - death: his friend unsummoned'),
(1150037,4971,0,31,0,100,1,1150020,1,0,0,1150037,0,0,'Slim Friend - the escape\'s surrender (map event 1150020, data 1)');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (1150030,1150031,1150032,1150033,1150034,1150035,1150036,1150037);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1150030,0,0,25,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the mailbox: he runs (wetlands.cpp:244)'),
(1150030,0,1,22,189,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'attackable, the template faction back at the respawn (wetlands.cpp:246)'),
(1150031,0,0,62,1150020,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the gate: the escape failed, the failure script runs (wetlands.cpp:249-256)'),
(1150032,0,0,32,1150005,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over while a friend of his is out (wetlands.cpp:265-266)'),
(1150032,0,1,15,16457,0,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Call Friends, the line only when it casts (wetlands.cpp:269-271)'),
(1150032,0,2,0,0,0,0,0,0,0,0,0,5827,0,0,0,0,0,0,0,1150002,'only while he runs (wetlands.cpp:271-272)'),
(1150033,0,0,39,1150011,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'the surrender (wetlands.cpp:389-412)'),
(1150034,0,0,0,0,0,0,0,4963,20,10,18,4169,0,0,0,0,0,0,0,0,'Mikhail within 20 yd says he is back (wetlands.cpp:232-235)'),
(1150035,0,0,15,3616,0,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'the poison aura on himself (wetlands.cpp:86)'),
(1150035,0,1,63,1150020,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1150002,'while the escape runs he joins its map event, so its surrender reaches him (wetlands.cpp:395)'),
(1150036,0,0,56,4971,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'his friend unsummoned at his death (wetlands.cpp:217)'),
(1150036,0,1,62,1150020,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1150002,'the escape failed at his death, the failure script runs (wetlands.cpp:219, ScriptedEscortAI.cpp:175)'),
(1150037,0,0,73,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'he stops fighting (wetlands.cpp:397, :399)'),
(1150037,0,1,14,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'he loses his auras (wetlands.cpp:398)'),
(1150037,0,2,4,46,514,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'not attackable (wetlands.cpp:400)'),
(1150037,0,3,0,0,0,0,0,0,0,0,0,5828,0,0,0,0,0,0,0,0,'he gives up (wetlands.cpp:402)');
DELETE FROM `creature_movement_special` WHERE (`id`=1150050 AND `point`=1) OR (`id`=1150050 AND `point`=10) OR (`id`=1150050 AND `point`=2) OR (`id`=1150050 AND `point`=3) OR (`id`=1150050 AND `point`=4) OR (`id`=1150050 AND `point`=5) OR (`id`=1150050 AND `point`=6) OR (`id`=1150050 AND `point`=7) OR (`id`=1150050 AND `point`=8) OR (`id`=1150050 AND `point`=9);
INSERT INTO `creature_movement_special` (`id`,`point`,`position_x`,`position_y`,`position_z`,`orientation`,`waittime`,`wander_distance`,`script_id`,`path_id`) VALUES
(1150050,1,-3804.219970703125,-830.5360107421875,10.093099594116211,100,0,0,0,0),
(1150050,10,-3659.1298828125,-839.593017578125,9.897780418395996,100,0,0,0,0),
(1150050,2,-3803.929931640625,-833.7109985351562,10.082300186157227,100,0,0,0,0),
(1150050,3,-3802.18994140625,-836.1160278320312,10.07759952545166,100,0,0,0,0),
(1150050,4,-3795.97998046875,-836.2119750976562,10.07759952545166,100,1,0,0,0),
(1150050,5,-3766.6298828125,-838.9840087890625,11.041099548339844,100,0,0,0,0),
(1150050,6,-3730.39990234375,-840.0659790039062,12.059499740600586,100,0,0,0,0),
(1150050,7,-3707.89990234375,-851.156005859375,10.711299896240234,100,0,0,0,0),
(1150050,8,-3685.949951171875,-846.7039794921875,10.128999710083008,100,0,0,0,0),
(1150050,9,-3663.169921875,-837.2969970703125,9.899279594421387,100,0,0,0,0);
DELETE FROM `creature_spells` WHERE `entry` IN (49710);
INSERT INTO `creature_spells` (`entry`,`name`,`spellId_1`,`probability_1`,`castTarget_1`,`targetParam1_1`,`targetParam2_1`,`castFlags_1`,`delayInitialMin_1`,`delayInitialMax_1`,`delayRepeatMin_1`,`delayRepeatMax_1`,`scriptId_1`,`spellId_2`,`probability_2`,`castTarget_2`,`targetParam1_2`,`targetParam2_2`,`castFlags_2`,`delayInitialMin_2`,`delayInitialMax_2`,`delayRepeatMin_2`,`delayRepeatMax_2`,`scriptId_2`,`spellId_3`,`probability_3`,`castTarget_3`,`targetParam1_3`,`targetParam2_3`,`castFlags_3`,`delayInitialMin_3`,`delayInitialMax_3`,`delayRepeatMin_3`,`delayRepeatMax_3`,`scriptId_3`,`spellId_4`,`probability_4`,`castTarget_4`,`targetParam1_4`,`targetParam2_4`,`castFlags_4`,`delayInitialMin_4`,`delayInitialMax_4`,`delayRepeatMin_4`,`delayRepeatMax_4`,`scriptId_4`,`spellId_5`,`probability_5`,`castTarget_5`,`targetParam1_5`,`targetParam2_5`,`castFlags_5`,`delayInitialMin_5`,`delayInitialMax_5`,`delayRepeatMin_5`,`delayRepeatMax_5`,`scriptId_5`,`spellId_6`,`probability_6`,`castTarget_6`,`targetParam1_6`,`targetParam2_6`,`castFlags_6`,`delayInitialMin_6`,`delayInitialMax_6`,`delayRepeatMin_6`,`delayRepeatMax_6`,`scriptId_6`,`spellId_7`,`probability_7`,`castTarget_7`,`targetParam1_7`,`targetParam2_7`,`castFlags_7`,`delayInitialMin_7`,`delayInitialMax_7`,`delayRepeatMin_7`,`delayRepeatMax_7`,`scriptId_7`,`spellId_8`,`probability_8`,`castTarget_8`,`targetParam1_8`,`targetParam2_8`,`castFlags_8`,`delayInitialMin_8`,`delayInitialMax_8`,`delayRepeatMin_8`,`delayRepeatMax_8`,`scriptId_8`) VALUES
(49710,'Wetlands - Slim\'s Friend',7992,100,1,0,0,32,5,9,8,16,0,15582,100,1,0,0,0,0,1,2,6,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0);
DELETE FROM `generic_scripts` WHERE `id` IN (1150010,1150011,1150012,1150014,1150015,1150016,1150021);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1150010,0,0,32,1000,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over when Tapoke is dead (the C++ finds only a living one, wetlands.cpp:438)'),
(1150010,0,1,70,1249,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,1150006,'he is in combat: 1249 failed for a starter with no group (wetlands.cpp:454-457)'),
(1150010,0,2,32,999,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over while he is in combat (ScriptedEscortAI.cpp:470)'),
(1150010,0,3,32,1150002,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over while an escape runs (ScriptedEscortAI.cpp:476)'),
(1150010,0,4,4,147,2,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'no quest giver while he runs (ScriptedEscortAI.cpp:513)'),
(1150010,0,5,61,1150020,3600,5,1310720,0,0,0,0,0,0,1150004,1150021,0,0,0,0,0,'the escape: an hour, fails when he dies, or out of combat when the starter (in a group every member) is dead, 100 yd away or off 1249, read every 5 s (ScriptedEscortAI.cpp:214-243, :307-327)'),
(1150010,0,6,25,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'he walks (Start(false), wetlands.cpp:452, ScriptedEscortAI.cpp:519)'),
(1150010,0,7,15,6634,0,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Stealth on himself (JustStartedEscort, wetlands.cpp:381)'),
(1150010,0,8,52,20,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'no blow takes him below 20 pct while he runs: the surrender (wetlands.cpp:389-391)'),
(1150010,0,9,60,3,0,750,0,0,0,0,0,0,1150050,0,0,0,0,0,0,0,'his path 1150050, straight lines, the first move after 750 ms (wetlands.cpp:193, :196)'),
(1150010,0,10,56,4971,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'his friend unsummoned once the start goes on (wetlands.cpp:461)'),
(1150011,0,0,66,1150020,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the friend gives up: his own rows on the escape\'s event (wetlands.cpp:395-403)'),
(1150011,0,1,20,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,'Tapoke stands: the path dropped (SetEscortPaused, wetlands.cpp:405)'),
(1150011,0,2,34,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'home on the spot: no walk back to the path'),
(1150011,0,3,22,35,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'friendly to all, the template faction back at the respawn (wetlands.cpp:407)'),
(1150011,0,4,14,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'his auras gone, Stealth with them (wetlands.cpp:408)'),
(1150011,0,5,73,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'out of the fight (wetlands.cpp:409-410)'),
(1150011,0,6,4,46,524288,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'in combat again with no one, as the zeroed blow leaves him: no health back (Unit.cpp:807, Creature.cpp:1157)'),
(1150011,0,7,65,1150020,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'beaten: data 1 of the escape set, his aggro silent until it ends (wetlands.cpp:270-271, :404)'),
(1150011,0,8,106,1,4,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'held there: no target, no swing, no evade until he vanishes (wetlands.cpp:291)'),
(1150011,0,9,25,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'walk (wetlands.cpp:412)'),
(1150011,0,10,35,0,0,0,0,1150020,0,23,16,0,0,0,0,0,0,0,0,0,'he faces the starter (wetlands.cpp:305)'),
(1150011,0,11,68,1150012,2,4971,30,1150020,0,23,16,0,0,0,0,0,0,0,0,0,'the friend faces the starter (wetlands.cpp:307-310)'),
(1150011,0,12,113,1150014,2000,2000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'2000 ms on, the next phase, as the C++ timer (wetlands.cpp:313)'),
(1150012,0,0,35,0,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'the friend faces the starter (wetlands.cpp:310)'),
(1150014,0,0,56,4971,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1150002,'2 s on: the friend unsummoned (wetlands.cpp:319)'),
(1150014,0,1,1,20,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1150002,'beg (wetlands.cpp:321)'),
(1150014,0,2,0,0,0,0,0,0,0,0,0,1743,0,0,0,0,0,0,0,1150002,'he gives in (wetlands.cpp:322)'),
(1150014,0,3,113,1150015,4000,4000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'4000 ms on, the next phase, as the C++ timer (wetlands.cpp:323)'),
(1150015,0,0,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1150002,'6 s on: talk (wetlands.cpp:328)'),
(1150015,0,1,0,0,0,0,0,0,0,0,0,1744,0,0,0,0,0,0,0,1150002,'the notes (wetlands.cpp:329)'),
(1150015,0,2,113,1150016,6000,6000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'6000 ms on, the next phase, as the C++ timer (wetlands.cpp:330)'),
(1150016,0,0,7,1249,0,2,0,1150020,0,23,16,0,0,0,0,0,0,0,0,1150002,'12 s on: the group credit by the event object (GroupEventHappens, wetlands.cpp:337)'),
(1150016,0,1,52,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1150002,'mortal again'),
(1150016,0,2,34,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1150002,'home back at the spawn point'),
(1150016,0,3,18,1000,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1150002,'gone in 1 s, back at the inn 2 s later, the spawn keeps 300 s (wetlands.cpp:343-345)'),
(1150016,0,4,62,1150020,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1150002,'the escape over, success'),
(1150021,0,0,70,1249,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'1249 failed for the group (GroupEventFailHappens, wetlands.cpp:254, ScriptedEscortAI.cpp:175)'),
(1150021,0,1,56,4971,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the friend unsummoned (wetlands.cpp:217, :256)'),
(1150021,0,2,4,147,2,1,0,0,0,0,0,0,0,0,0,0,0,0,0,1000,'quest giver again (ScriptedEscortAI.cpp:274)'),
(1150021,0,3,52,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'mortal again'),
(1150021,0,4,34,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'home back at the spawn point'),
(1150021,0,5,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1000,'gone, back at the spawn after its 300 s (DisappearAndDie, ScriptedEscortAI.cpp:275, :345)');
DELETE FROM `gossip_menu` WHERE (`entry`=1150070 AND `text_id`=1713);
INSERT INTO `gossip_menu` (`entry`,`text_id`,`script_id`,`condition_id`) VALUES
(1150070,1713,0,1150066);
DELETE FROM `gossip_menu_option` WHERE (`menu_id`=1150070 AND `id`=0);
INSERT INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
(1150070,0,0,'GOSSIP_OPTION_QUESTGIVER',0,2,2,0,0,0,0,0,'',0,1150067);
DELETE FROM `quest_start_scripts` WHERE `id` IN (1249);
INSERT INTO `quest_start_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1249,0,0,32,230121,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over when the module holds the name npc_mikhail: its C++ hook starts the escape (wetlands.cpp:430-458)'),
(1249,0,1,70,1249,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,1150068,'no live Tapoke within 20 yd of Mikhail or an escape running: 1249 failed for a starter with no group (wetlands.cpp:449, :454-457)'),
(1249,0,2,68,1150010,2,4962,20,0,0,0,0,0,0,0,0,0,0,0,0,0,'the start on Tapoke 4962 within 20 yd of Mikhail (wetlands.cpp:449, :464)');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(230130,1025,1,0,0,0,0),
(509001,43,0,0,0,0,2),
(70044,0,0,0,0,0,1);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (4962,4971) AND `ai_name`='';
UPDATE `creature_template` SET `gossip_menu_id`=1150070 WHERE `entry` IN (4963) AND `gossip_menu_id`=0;
UPDATE `creature_template` SET `spell_list_id`=49710 WHERE `entry` IN (4971) AND `spell_list_id`=0;
UPDATE `quest_template` SET `StartScript`=1249 WHERE `entry` IN (1249) AND `StartScript`=0;
