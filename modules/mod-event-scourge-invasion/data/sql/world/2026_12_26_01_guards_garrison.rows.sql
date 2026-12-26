-- The city guard's yell and garrison of the C++: when an attacker (Flameshocker, Pallid Horror, Patchwork Terror)
-- enters combat with a city guard that is not of a garrison, the guard yells 1 time in 11 (one of its city's two
-- texts) and, half of the time, 0 to 3 guards of its city appear beside it and attack the attacker; they go 30 s
-- after they leave combat.
-- 5502739: a Stormwind guard. 5502740: an Undercity guard. 5502741: not of a garrison (no flag 0x40000000 in unit
-- field 46, which the client does not read; script 5502793 sets it on the garrison). 5502743: the enemy is a city
-- guard not of a garrison. 1 in 11 is 13 % of 70 %, the nearest a script's whole percents come.
DELETE FROM `conditions` WHERE `condition_entry` BETWEEN 5502737 AND 5502743;
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5502737,16,68,1423,1756,1976,0),
(5502738,16,6086,0,0,0,0),
(5502739,-2,5502737,5502738,0,0,0),
(5502740,16,5624,7980,0,0,0),
(5502741,31,46,1073741824,0,0,1),
(5502742,-2,5502739,5502740,0,0,0),
(5502743,-1,5502742,5502741,0,0,2);
DELETE FROM `creature_ai_events` WHERE `id` IN (5502771,5502772,5502773);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(5502771,16383,5502743,4,0,100,0,0,0,0,0,5502771,0,0,'Flameshocker - in combat with a city guard: the guard yells and calls its garrison'),
(5502772,16394,5502743,4,0,100,0,0,0,0,0,5502771,0,0,'Pallid Horror - in combat with a city guard: the guard yells and calls its garrison'),
(5502773,16382,5502743,4,0,100,0,0,0,0,0,5502771,0,0,'Patchwork Terror - in combat with a city guard: the guard yells and calls its garrison');
DELETE FROM `creature_ai_scripts` WHERE `id`=5502771;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5502771,0,0,39,5502787,0,0,0,0,0,0,1,13,0,0,0,0,0,0,0,0,'Scourge attacker - the city guard may yell'),
(5502771,0,1,39,5502789,0,0,0,0,0,0,1,50,0,0,0,0,0,0,0,0,'Scourge attacker - the city guard may call its garrison');
DELETE FROM `generic_scripts` WHERE `id` BETWEEN 5502787 AND 5502793;
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5502787,0,0,39,5502788,0,0,0,0,0,0,0,70,0,0,0,0,0,0,0,0,'City guard - yells'),
(5502788,0,0,0,1,0,0,0,0,0,0,0,12310,12367,0,0,0,0,0,0,5502739,'Stormwind guard - yell'),
(5502788,0,1,0,1,0,0,0,0,0,0,0,12334,12356,0,0,0,0,0,0,5502740,'Undercity guard - yell'),
(5502789,0,0,39,5502790,5502791,5502792,0,0,0,0,0,25,25,25,0,0,0,0,0,0,'City guard - a garrison of 1, 2, 3 or none'),
(5502790,0,0,10,68,30000,0,0,0,0,0,0,0,5502793,0,4,0,0,0,0,5502739,'Stormwind garrison - guard 1'),
(5502790,0,1,10,5624,30000,0,0,0,0,0,0,0,5502793,0,4,0,0,0,0,5502740,'Undercity garrison - guard 1'),
(5502791,0,0,10,68,30000,0,0,0,0,0,0,0,5502793,0,4,0,0,0,0,5502739,'Stormwind garrison - guard 1'),
(5502791,0,1,10,68,30000,0,0,0,0,0,0,0,5502793,0,4,0,0,0,2,5502739,'Stormwind garrison - guard 2'),
(5502791,0,2,10,5624,30000,0,0,0,0,0,0,0,5502793,0,4,0,0,0,0,5502740,'Undercity garrison - guard 1'),
(5502791,0,3,10,5624,30000,0,0,0,0,0,0,0,5502793,0,4,0,0,0,2,5502740,'Undercity garrison - guard 2'),
(5502792,0,0,10,68,30000,0,0,0,0,0,0,0,5502793,0,4,0,0,0,0,5502739,'Stormwind garrison - guard 1'),
(5502792,0,1,10,68,30000,0,0,0,0,0,0,0,5502793,0,4,0,0,0,2,5502739,'Stormwind garrison - guard 2'),
(5502792,0,2,10,68,30000,0,0,0,0,0,0,0,5502793,0,4,0,0,0,4,5502739,'Stormwind garrison - guard 3'),
(5502792,0,3,10,5624,30000,0,0,0,0,0,0,0,5502793,0,4,0,0,0,0,5502740,'Undercity garrison - guard 1'),
(5502792,0,4,10,5624,30000,0,0,0,0,0,0,0,5502793,0,4,0,0,0,2,5502740,'Undercity garrison - guard 2'),
(5502792,0,5,10,5624,30000,0,0,0,0,0,0,0,5502793,0,4,0,0,0,4,5502740,'Undercity garrison - guard 3'),
(5502793,0,0,4,46,1073741824,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Garrison guard - marked, it calls no garrison of its own');
