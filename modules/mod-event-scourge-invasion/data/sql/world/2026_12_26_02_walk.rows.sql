-- The walk of the C++: a Flameshocker, Pallid Horror or Patchwork Terror with no fight runs, 5 s after its spawn and then
-- 2 to 15 s after each run, to a random point within 5 yd of a waypoint (20101) it has not been near, and that point is its
-- home. Every 2 s the waypoint within 10 yd is kept as visited (unit list 1); when none is left the list is emptied.
-- A horror's escort (object data 1) does not walk until its horror is dead, then 5 s later.
-- Target type 145: search radius 200, list 1, one of 50 yd is taken over a nearer one 2 times in 3, 300 yd at the most.
-- 5502744-5502746: it runs to no point and not home. 5502747: that, and it is no escort. 5502748: marked to be set free,
-- and its horror is alive.
DELETE FROM `conditions` WHERE `condition_entry` BETWEEN 5502744 AND 5502748;
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5502744,1109,9,1,0,0,2),
(5502745,1109,7,1,0,0,2),
(5502746,-1,5502744,5502745,0,0,0),
(5502747,-1,5502746,229561,0,0,0),
(5502748,-1,531083,116,0,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (5502774,5502775,5502776);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(5502774,16383,0,1,0,100,2176,5001,5001,0,0,5502774,0,0,'Flameshocker - 5 s after the spawn, then 2-15 s after each run, counted out of combat: the next waypoint'),
(5502775,16394,0,1,0,100,2176,5001,5001,0,0,5502774,0,0,'Pallid Horror - 5 s after the spawn, then 2-15 s after each run, counted out of combat: the next waypoint'),
(5502776,16382,0,1,0,100,2176,5001,5001,0,0,5502774,0,0,'Patchwork Terror - 5 s after the spawn, then 2-15 s after each run, counted out of combat: the next waypoint');
UPDATE `creature_ai_events` SET `action2_script`=5502775 WHERE `id`=5502753;
UPDATE `creature_ai_events` SET `action3_script`=5502776 WHERE `id`=5502759;
UPDATE `creature_ai_events` SET `action3_script`=5502777 WHERE `id`=5502764;
DELETE FROM `creature_ai_scripts` WHERE `id` BETWEEN 5502774 AND 5502777 OR (`id`=5502752 AND `priority`=6);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5502752,0,6,188,0,1,0,0,20101,10,10,16,0,0,0,0,0,0,0,0,0,'Scourge attacker - the waypoint within 10 yd is visited (none, no line)'),
(5502774,0,0,3,23,0,5,67,20101,1013335240,145,16,0,0,0,0,5,0,0,0,0,'Scourge attacker - runs to within 5 yd of a waypoint not visited, its new home (none, no line)'),
(5502774,0,1,188,2,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5502744,'Scourge attacker - no waypoint left to run to: the visited ones forgotten'),
(5502775,0,0,114,1,2,0,0,0,0,0,4,0,0,0,0,0,0,0,0,531082,'Flameshocker - an escort: marked to be set free'),
(5502775,0,1,114,1,1,0,0,0,0,132,16,0,0,0,0,0,0,0,0,5502748,'Flameshocker - its horror is alive: an escort still (none, no line)'),
(5502775,0,2,115,5502774,5001,0,0,0,0,0,0,0,0,0,0,0,0,0,0,531083,'Flameshocker - its horror is dead: it walks by itself in 5 s'),
(5502775,0,3,114,1,0,0,0,0,0,0,4,0,0,0,0,0,0,0,0,531083,'Flameshocker - no escort any more'),
(5502775,0,4,115,5502774,2001,0,15001,0,0,0,0,0,0,0,1,0,0,0,0,5502747,'Flameshocker - the run is over: the next in 2-15 s, unless it waits already'),
(5502776,0,0,115,5502775,2001,0,15001,0,0,0,0,0,0,0,1,0,0,0,0,5502746,'Pallid Horror - the run is over: the next in 2-15 s, unless it waits already'),
(5502777,0,0,115,5502776,2001,0,15001,0,0,0,0,0,0,0,1,0,0,0,0,5502746,'Patchwork Terror - the run is over: the next in 2-15 s, unless it waits already');
DELETE FROM `generic_scripts` WHERE `id`=5502782 AND `priority` IN (3,4);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5502782,0,3,114,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Scourge horror escort - an escort does not walk by itself'),
(5502782,0,4,115,5502774,0,0,0,0,0,0,0,0,0,3,0,0,0,0,0,0,'Scourge horror escort - the walk off');
