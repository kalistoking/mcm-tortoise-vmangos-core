-- The Naxxramas event's necropolis as rows: the relay and the proxy (npc_necropolis_relay / _proxy), and the long
-- sight range the relay and the shard give themselves in C++. Needs mod-tortoise-db-scripts.
UPDATE `creature_template` SET `ai_name` = 'EventAI' WHERE `ai_name` = '' AND `entry` IN (16386,16398);
-- CREATURE_FLAG_EXTRA_INFINITE_AOI
UPDATE `creature_template` SET `flags_extra` = `flags_extra` | 512 WHERE `entry` IN (16136,16172,16386);
UPDATE `gameobject_template` SET `script_name` = 'go_necropolis' WHERE `script_name` = '' AND `entry` IN (181215,181223,181373,181374);

-- 229532 is the same row in every module that uses it; unique_conditions allows its content once.
DELETE FROM `conditions` WHERE `condition_entry`=5507001;
REPLACE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(229532,1071,0,1,1,0,0),
(5507002,1071,0,0,2,0,0);

DELETE FROM `creature_ai_events` WHERE `id` IN (1638601,1638602,1638603,1638604,1639801);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(1638601,16386,0,11,0,100,0,0,0,0,0,1638601,0,0,'Necropolis Relay: at its creation: casts 28395'),
(1638602,16386,0,7,0,100,1,0,0,0,0,1638601,0,0,'Necropolis Relay: on evade: casts 28395'),
(1638603,16386,0,17,0,100,1,16136,0,0,0,1638603,0,0,'Necropolis Relay: counts its shards'),
(1638604,16386,0,8,0,100,1,28351,-1,0,0,1638604,0,0,'Necropolis Relay: a shard reports its death'),
(1639801,16398,0,8,0,100,1,28373,-1,1000,1000,1639801,0,0,'Necropolis Proxy: passes 28373 on (the timer keeps its own cast out)');

DELETE FROM `creature_ai_scripts` WHERE `id` IN (1638601,1638603,1638604,1639801);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1638601,0,0,15,28395,2,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Relay: Communication, Naxxramas'),
(1638603,0,0,114,0,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Relay: one more shard'),
(1638604,0,0,89,0,0,0,0,181223,30,13,18,0,0,0,0,0,0,0,0,0,'Necropolis: animation for the dead shard'),
(1638604,0,1,114,0,-1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Relay: one shard less'),
(1638604,0,2,89,0,0,0,0,181223,30,13,18,0,0,0,0,0,0,0,0,229532,'Necropolis: animation, shards remain'),
(1638604,0,3,89,0,1,0,0,181223,30,13,18,0,0,0,0,0,0,0,0,5507002,'Necropolis: despawn animation, the last shard'),
(1638604,0,4,39,5507001,0,0,0,0,0,0,4,100,0,0,0,0,0,0,0,5507002,'Relay: gone in 20 s'),
(1639801,0,0,15,28373,0,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Proxy: casts 28373');

DELETE FROM `generic_scripts` WHERE `id` = 5507001;
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5507001,20,0,41,0,0,0,0,181223,30,13,18,0,0,0,0,0,0,0,0,0,'Necropolis: deleted'),
(5507001,20,1,41,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Relay: deleted');
