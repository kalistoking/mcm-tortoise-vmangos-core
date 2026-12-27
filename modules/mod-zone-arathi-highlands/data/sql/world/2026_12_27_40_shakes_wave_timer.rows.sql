-- Shakes O'Breen (2610), quest 667: the 20 s wave timer starts again at every evade, as npc_shakes_o_breen's Reset() does
-- in arathi_highlands.cpp. The rows ran the waves at a fixed 20, 40 and 60 s after the accept.
-- Four timers that count in and out of a fight (type 38), armed one after another by SET_EVENT_TIMER (115): waves 1 to 3
-- (4500055-57) and the success (4500058). The evade event (4500059) sets whichever is running back to 20 s (flag 4: a
-- timer that is not running stays off). The success looks again every second while a naga lives. Safe to run twice.

DELETE FROM `conditions` WHERE `condition_entry` = 4500016;
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(4500016,-1,4500002,4500008,0,0,0);

DELETE FROM `creature_ai_events` WHERE `id` IN (4500055,4500056,4500057,4500058,4500059);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(4500055,2610,0,38,0,100,128,0,0,0,0,4500055,0,0,'Shakes - wave 1 timer'),
(4500056,2610,0,38,0,100,128,0,0,0,0,4500056,0,0,'Shakes - wave 2 timer'),
(4500057,2610,0,38,0,100,128,0,0,0,0,4500057,0,0,'Shakes - wave 3 timer'),
(4500058,2610,0,38,0,100,128,0,0,0,0,4500058,0,0,'Shakes - success timer'),
(4500059,2610,0,7,0,100,1025,0,0,0,0,4500059,0,0,'Shakes - evade: the running wave timer starts again');

DELETE FROM `creature_ai_scripts` WHERE `id` IN (4500055,4500056,4500057,4500058,4500059);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(4500055,0,0,10,2595,60000,0,0,0,0,0,0,33,4500042,-1,1,-2154.05,-1969.74,15.371,5.54,4500002,'wave 1 - raider at spot 0'),
(4500055,0,1,10,2595,60000,0,0,0,0,0,0,33,4500043,-1,1,-2157.61,-1972.53,15.552,5.54,4500002,'wave 1 - raider at spot 1'),
(4500055,0,2,10,2596,60000,0,0,0,0,0,0,33,4500043,-1,1,-2157.53,-1968.9,15.41,5.54,4500002,'wave 1 - sorceress at spot 2'),
(4500055,0,3,115,4500056,20000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,4500002,'wave 2 in 20 s'),
(4500056,0,0,10,2595,60000,0,0,0,0,0,0,33,4500043,-1,1,-2154.05,-1969.74,15.371,5.54,4500002,'wave 2 - raider at spot 0'),
(4500056,0,1,10,2595,60000,0,0,0,0,0,0,33,4500043,-1,1,-2157.61,-1972.53,15.552,5.54,4500002,'wave 2 - raider at spot 1'),
(4500056,0,2,115,4500057,20000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,4500002,'wave 3 in 20 s'),
(4500057,0,0,0,0,0,0,0,0,0,0,0,863,0,0,0,0,0,0,0,4500002,'Shakes - the line before wave 3'),
(4500057,0,1,10,2595,60000,0,0,0,0,0,0,33,4500043,-1,1,-2154.05,-1969.74,15.371,5.54,4500002,'wave 3 - raider at spot 0'),
(4500057,0,2,10,2595,60000,0,0,0,0,0,0,33,4500043,-1,1,-2157.61,-1972.53,15.552,5.54,4500002,'wave 3 - raider at spot 1'),
(4500057,0,3,10,2596,60000,0,0,0,0,0,0,33,4500043,-1,1,-2157.53,-1968.9,15.41,5.54,4500002,'wave 3 - sorceress at spot 2'),
(4500057,0,4,115,4500058,20000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,4500002,'success in 20 s'),
(4500058,0,0,69,4500040,0,0,0,0,0,0,0,4500008,4500045,-1,-1,0,0,0,0,4500016,'no living naga: the stand succeeds'),
(4500058,0,1,115,4500058,1000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,4500002,'else look again in 1 s'),
(4500059,0,0,115,4500055,20000,0,0,0,0,0,0,0,0,0,4,0,0,0,0,0,'evade: wave 1 again in 20 s if it waits'),
(4500059,0,1,115,4500056,20000,0,0,0,0,0,0,0,0,0,4,0,0,0,0,0,'evade: wave 2 again in 20 s if it waits'),
(4500059,0,2,115,4500057,20000,0,0,0,0,0,0,0,0,0,4,0,0,0,0,0,'evade: wave 3 again in 20 s if it waits'),
(4500059,0,3,115,4500058,20000,0,0,0,0,0,0,0,0,0,4,0,0,0,0,0,'evade: the success again in 20 s if it waits');

-- the fixed wave steps and the fixed 80 s step leave the accept script; it arms wave 1 instead
DELETE FROM `quest_start_scripts` WHERE `id` = 667 AND (`delay` > 0 OR `command` = 115);
INSERT INTO `quest_start_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`condition_id`,`comments`) VALUES
(667,0,6,115,4500055,20000,4500002,'Shakes - wave 1 in 20 s');

-- a failed stand stops its timers
DELETE FROM `generic_scripts` WHERE `id` = 4500041 AND `command` = 115;
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`dataint3`,`comments`) VALUES
(4500041,0,0,115,4500055,3,'the stand failed: wave 1 off'),
(4500041,0,0,115,4500056,3,'the stand failed: wave 2 off'),
(4500041,0,0,115,4500057,3,'the stand failed: wave 3 off'),
(4500041,0,0,115,4500058,3,'the stand failed: success off');
