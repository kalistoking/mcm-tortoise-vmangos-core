-- Rows of this module: a dragon outside its spawn's area evades at once, as the C++ does (EnterEvadeIfOutOfHomeArea at every update
-- in combat, spawn flag 0x20). The four dragons share the four spawns, one on each: Seradane 356, Bough Shadow 438, Twilight Grove 856,
-- Dream Bough 1111; no grove touches another, so outside all four is outside the home area. Idempotent.
DELETE FROM `conditions` WHERE `condition_entry` IN (5503556,5503557,5503558,5503559,5503560);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5503556,4,356,0,0,0,1),
(5503557,4,438,0,0,0,1),
(5503558,4,856,0,0,0,1),
(5503559,4,1111,0,0,0,1),
(5503560,-1,5503556,5503557,5503558,5503559,0);

DELETE FROM `creature_ai_scripts` WHERE `id` = 5503599;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5503599,0,0,33,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Dragon of Nightmare - outside the home area: evade');

-- ids before the dragons' other events: the evade ends the update's work, so no special fires at it
DELETE FROM `creature_ai_events` WHERE `id` IN (5503497,5503498,5503499,5503500);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(5503497,14887,5503560,0,0,100,129,0,0,0,0,5503599,0,0,'Dragon of Nightmare - outside the home area: evade (every update in combat)'),
(5503498,14888,5503560,0,0,100,129,0,0,0,0,5503599,0,0,'Dragon of Nightmare - outside the home area: evade (every update in combat)'),
(5503499,14889,5503560,0,0,100,129,0,0,0,0,5503599,0,0,'Dragon of Nightmare - outside the home area: evade (every update in combat)'),
(5503500,14890,5503560,0,0,100,129,0,0,0,0,5503599,0,0,'Dragon of Nightmare - outside the home area: evade (every update in combat)');
