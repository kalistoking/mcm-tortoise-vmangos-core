-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
DELETE FROM `creature_ai_events` WHERE `id`=64601;
UPDATE `creature_ai_events` SET `condition_id`=10036023, `event_inverse_phase_mask`=14, `event_chance`=100, `event_flags`=141, `event_param1`=100, `event_param2`=100, `event_param3`=100, `event_param4`=100, `action1_script`=3600101, `comment`='Mr. Smite - Stomp below 66 % (33 % or more): melee off, say, hold, to the chest for the axes' WHERE `id`=64602;
UPDATE `creature_ai_events` SET `condition_id`=10036024, `event_inverse_phase_mask`=10, `event_chance`=100, `event_flags`=141, `event_param1`=100, `event_param2`=100, `event_param3`=100, `event_param4`=100, `action1_script`=3600102, `comment`='Mr. Smite - Stomp below 33 %: melee off, say, hold, to the chest for the hammer' WHERE `id`=64603;
UPDATE `creature_ai_events` SET `event_inverse_phase_mask`=11, `event_chance`=100, `event_flags`=137, `event_param1`=4000, `event_param2`=4000, `event_param3`=1500, `event_param4`=4000, `action1_script`=3600103, `comment`='Mr. Smite - Thrash: 4 s into phase 2, then 1.5-4 s after each cast that lands' WHERE `id`=64604;
UPDATE `creature_ai_events` SET `event_type`=0, `event_inverse_phase_mask`=7, `event_flags`=137, `event_param1`=9000, `event_param2`=9000, `event_param3`=11000, `event_param4`=11000, `action1_script`=3600104, `comment`='Mr. Smite - Smite Slam: 9 s into phase 3, then 11 s after each cast that lands' WHERE `id`=64605;
UPDATE `creature_ai_events` SET `event_type`=7, `event_param1`=0, `action1_script`=3600105, `comment`='Mr. Smite - Evade: his sword back, phase 0 (Reset)' WHERE `id`=64606;
UPDATE `gameobject_template` SET `data2`=3600101 WHERE `entry`=16398;
DELETE FROM `broadcast_text` WHERE `entry` IN (3600101,3600102);
INSERT INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
(3600101,'You there, check out that noise!','You there, check out that noise!',6,5775,7,0,0,0,0,0,0),
(3600102,'We\'re under attack! A vast, ye swabs! Repel the invaders!','We\'re under attack! A vast, ye swabs! Repel the invaders!',6,5777,7,0,0,0,0,0,0);
DELETE FROM `conditions` WHERE `condition_entry` IN (10036007,10036008,10036009,10036010,10036011,10036012,10036014,10036015,10036016,10036018,10036019,10036021,10036022,10036023,10036024,10036025,3600104);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(10036007,50,30534,3600101,0,0,1),
(10036008,-1,43001,10036007,0,0,0),
(10036009,9,7938,2,0,0,0),
(10036010,8,7938,0,0,0,0),
(10036011,-2,10036009,10036010,0,0,0),
(10036012,-1,43001,10036011,0,0,0),
(10036014,1041,32,2,0,0,0),
(10036015,1041,33,1,0,0,0),
(10036016,1021,144111,150,0,0,1),
(10036018,1038,9,2,0,0,0),
(10036019,-1,533931,10036018,0,0,0),
(10036021,1041,65,2,0,0,2),
(10036022,1041,33,1,0,0,2),
(10036023,-1,10036021,10036022,0,0,0),
(10036024,1041,32,2,0,0,2),
(10036025,1041,66,1,0,0,2),
(3600104,34,3,0,0,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (176302,63403,63404,64301,64402,64607,64608,64609,64610,64611,64612);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(176302,1763,0,6,0,100,0,0,0,0,0,176302,0,0,'Heavy Door (..6646) -- Gilnid: open on the death (OnCreatureDeath)'),
(63403,634,409407,29,0,100,1,9,100,0,0,3600109,0,0,'Defias Overseer - the gunpowder one down the ramp: on to the powder'),
(63404,634,409407,29,0,100,1,9,101,0,0,3600110,0,0,'Defias Overseer - the gunpowder one at the powder: stays there'),
(64301,643,0,6,0,100,0,0,0,0,0,64301,0,0,'Heavy Door (..6649) -- Sneed: open on the death (OnCreatureDeath)'),
(64402,644,0,6,0,100,0,0,0,0,0,64402,0,0,'Factory Door -- Rhahk\'Zor: open on the death (OnCreatureDeath)'),
(64607,646,0,11,0,100,1,0,0,0,0,3600105,0,0,'Mr. Smite - Spawned: his sword back, phase 0 (Reset)'),
(64608,646,0,29,13,100,1,9,0,0,0,3600106,0,0,'Mr. Smite - At the chest: unarmed, kneel, 3 s'),
(64609,646,10036025,0,14,100,129,100,100,100,100,3600107,0,0,'Mr. Smite - Phase 0, 66 % or more: out of melee reach within twice the reach, a step toward the victim'),
(64610,646,0,29,2,100,1,9,1,0,0,3600108,0,0,'Mr. Smite - At that point: chase the victim again'),
(64611,646,10036022,0,11,100,129,100,100,100,100,3600107,0,0,'Mr. Smite - Phase 2, 33 % or more: out of melee reach within twice the reach, a step toward the victim'),
(64612,646,0,0,7,100,129,100,100,100,100,3600107,0,0,'Mr. Smite - Phase 3: out of melee reach within twice the reach, a step toward the victim');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (176302,3600101,3600102,3600103,3600104,3600105,3600106,3600107,3600108,3600109,3600110,64301,64402);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(176302,0,0,11,26182,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Heavy Door (..6646) -- Gilnid: open on the death'),
(3600101,0,0,42,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mr. Smite - no swing while Stomp is due (the C++ returns before DoMeleeAttackIfReady)'),
(3600101,0,1,15,6432,0,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Mr. Smite - Smite Stomp; the rest only once it lands (below 66 %)'),
(3600101,0,2,0,0,0,0,0,0,0,0,0,1344,0,0,0,0,0,0,0,0,'Mr. Smite - Say 1344'),
(3600101,0,3,14,6433,0,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Mr. Smite - Nimble Reflexes off'),
(3600101,0,4,44,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mr. Smite - phase 1: changing weapons'),
(3600101,0,5,114,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mr. Smite - data 0 = 1: changing weapons'),
(3600101,0,6,106,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mr. Smite - stop: no victim, no swing, no move'),
(3600101,0,7,113,3600105,2500,2500,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Mr. Smite - to the chest in 2.5 s'),
(3600102,0,0,42,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mr. Smite - no swing while Stomp is due (the C++ returns before DoMeleeAttackIfReady)'),
(3600102,0,1,15,6432,0,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Mr. Smite - Smite Stomp; the rest only once it lands (below 33 %)'),
(3600102,0,2,0,0,0,0,0,0,0,0,0,1345,0,0,0,0,0,0,0,0,'Mr. Smite - Say 1345'),
(3600102,0,3,14,6433,0,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Mr. Smite - Nimble Reflexes off'),
(3600102,0,4,44,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mr. Smite - phase 1: changing weapons'),
(3600102,0,5,114,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mr. Smite - data 0 = 1: changing weapons'),
(3600102,0,6,106,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mr. Smite - stop: no victim, no swing, no move'),
(3600102,0,7,113,3600105,2500,2500,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Mr. Smite - to the chest in 2.5 s'),
(3600103,0,0,15,3391,0,0,0,0,0,1,8,0,0,0,0,0,0,0,0,0,'Mr. Smite - Thrash'),
(3600104,0,0,15,6435,0,0,0,0,0,1,8,0,0,0,0,0,0,0,0,0,'Mr. Smite - Smite Slam'),
(3600105,0,0,19,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mr. Smite - his own equipment again'),
(3600105,0,1,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mr. Smite - phase 0'),
(3600105,0,2,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mr. Smite - data 0 = 0: not changing'),
(3600105,0,3,42,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mr. Smite - melee on'),
(3600106,0,0,19,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mr. Smite - unarmed (LoadEquipment(0))'),
(3600106,0,1,51,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mr. Smite - sheath: unarmed'),
(3600106,0,2,28,8,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mr. Smite - kneel'),
(3600106,0,3,113,3600106,3000,3000,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Mr. Smite - the weapons in 3 s'),
(3600107,0,0,3,2,0,0,2,0,0,1,16,1,0,0,0,3.009999990463257,0,0,-1,10036019,'Mr. Smite - a point on the line to the victim, on his side, re-aimed every 100 ms (point 1)'),
(3600108,0,0,20,6,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mr. Smite - chase the victim'),
(3600109,0,0,3,0,0,1,2,0,0,0,0,101,0,0,0,-115.263671875,-617.3961181640625,13.579386711120605,6.182346820831299,0,'Defias Overseer (gunpowder) - to the powder (point 101)'),
(3600110,0,0,34,0,0,0,0,0,0,0,0,0,0,0,0,-115.263671875,-617.3961181640625,13.579386711120605,6.182346820831299,0,'Defias Overseer (gunpowder) - stays there'),
(64301,0,0,11,26185,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Heavy Door (..6649) -- Sneed: open on the death'),
(64402,0,0,11,30533,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Factory Door -- Rhahk\'Zor: open on the death');
DELETE FROM `event_scripts` WHERE `id` IN (3600101);
INSERT INTO `event_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(3600101,0,0,32,429055,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Deadmines cannon - the C++ instance script runs it: nothing here'),
(3600101,0,1,32,8504,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Deadmines cannon - once an instance (slot 10)'),
(3600101,0,2,37,10,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Deadmines cannon - slot 10 = 1: fired'),
(3600101,0,3,80,2,0,0,0,30534,0,14,2,0,0,0,0,0,0,0,0,3600102,'Deadmines cannon - the Iron Clad Door blown open, if closed'),
(3600101,3,0,0,6,0,0,0,646,400,10,18,3600101,0,0,0,0,0,0,0,0,'Deadmines cannon - Mr. Smite: You there, check out that noise!'),
(3600101,18,0,0,6,0,0,0,646,400,10,18,3600102,0,0,0,0,0,0,0,0,'Deadmines cannon - Mr. Smite: We\'re under attack! ...');
DELETE FROM `gameobject_spawn_state` WHERE (`guid`=18927 AND `ord`=0) OR (`guid`=26182 AND `ord`=0) OR (`guid`=26185 AND `ord`=0) OR (`guid`=30533 AND `ord`=0);
INSERT INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
(18927,0,43001,-1,0,0,1,0,'Darkmoon chest: not there until a player with 7938 complete enters'),
(26182,0,0,-1,16,0,0,0,'Heavy Door (..6646) -- Gilnid: not usable by hand (OnObjectCreate)'),
(26185,0,0,-1,16,0,0,0,'Heavy Door (..6649) -- Sneed: not usable by hand (OnObjectCreate)'),
(30533,0,0,-1,16,0,0,0,'Factory Door -- Rhahk\'Zor: not usable by hand (OnObjectCreate)');
DELETE FROM `gameobject_use_generic_script` WHERE (`entry`=101833 AND `script_id`=3600103) OR (`entry`=17155 AND `script_id`=3600102);
INSERT INTO `gameobject_use_generic_script` (`entry`,`script_id`,`condition_id`,`flags`,`comment`) VALUES
(101833,3600103,10036008,2,'Iron Clad Door lever: nothing while the door is not closed (GOHello)'),
(17155,3600102,43001,2,'Defias Gunpowder: the use is the rows\' (GOHello returns true)');
DELETE FROM `generic_scripts` WHERE `id` IN (16777201,16777202,3600101,3600102,3600103,3600104,3600105,3600106,3600107);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(16777201,0,0,42,0,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Mr. Smite - Melee off'),
(16777201,0,1,43,0,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Mr. Smite - Combat movement off'),
(16777201,2,0,32,999,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Mr. Smite - Out of combat: the rest goes'),
(16777201,2,1,3,2,3000,1,2,144111,150,13,16,0,0,0,0,2,0,0,-1,0,'Mr. Smite - Walk to the chest'),
(16777201,5,0,32,999,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Mr. Smite - Out of combat: the rest goes'),
(16777201,5,1,19,0,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Mr. Smite - Unarmed'),
(16777201,5,2,51,0,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Mr. Smite - Sheath: unarmed'),
(16777201,5,3,28,8,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Mr. Smite - Kneel'),
(16777201,8,0,32,999,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Mr. Smite - Out of combat: the rest goes'),
(16777201,8,1,19,0,0,0,0,0,0,0,16,2183,2183,0,0,0,0,0,0,0,'Mr. Smite - Armed'),
(16777201,8,2,28,0,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Mr. Smite - Stand'),
(16777201,9,0,32,999,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Mr. Smite - Out of combat: the rest goes'),
(16777201,9,1,51,1,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Mr. Smite - Sheath: melee'),
(16777201,9,2,42,1,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Mr. Smite - Melee on'),
(16777201,9,3,43,1,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Mr. Smite - Combat movement on'),
(16777201,9,4,44,2,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Mr. Smite - Phase 2'),
(16777202,0,0,42,0,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Mr. Smite - Melee off'),
(16777202,0,1,43,0,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Mr. Smite - Combat movement off'),
(16777202,2,0,32,999,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Mr. Smite - Out of combat: the rest goes'),
(16777202,2,1,3,2,3000,1,2,144111,150,13,16,0,0,0,0,2,0,0,-1,0,'Mr. Smite - Walk to the chest'),
(16777202,5,0,32,999,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Mr. Smite - Out of combat: the rest goes'),
(16777202,5,1,19,0,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Mr. Smite - Unarmed'),
(16777202,5,2,51,0,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Mr. Smite - Sheath: unarmed'),
(16777202,5,3,28,8,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Mr. Smite - Kneel'),
(16777202,8,0,32,999,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Mr. Smite - Out of combat: the rest goes'),
(16777202,8,1,19,0,0,0,0,0,0,0,16,10756,0,0,0,0,0,0,0,0,'Mr. Smite - Armed'),
(16777202,8,2,28,0,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Mr. Smite - Stand'),
(16777202,8,3,15,6436,0,0,0,0,0,0,20,0,0,0,0,0,0,0,0,0,'Mr. Smite - Cast Smite Hammer'),
(16777202,9,0,32,999,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Mr. Smite - Out of combat: the rest goes'),
(16777202,9,1,51,1,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Mr. Smite - Sheath: melee'),
(16777202,9,2,42,1,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Mr. Smite - Melee on'),
(16777202,9,3,43,1,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Mr. Smite - Combat movement on'),
(16777202,9,4,44,3,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Mr. Smite - Phase 3'),
(3600101,0,0,114,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Defias Overseer (gunpowder) - data 0 = 1: the gunpowder\'s'),
(3600101,0,1,3,0,0,1,2,0,0,0,0,100,0,0,0,-128.92599487304688,-616.4949951171875,13.532299995422363,6.269619941711426,0,'Defias Overseer (gunpowder) - down the ramp (point 100)'),
(3600102,0,0,32,229213,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Defias Gunpowder - once an instance (slot 11)'),
(3600102,0,1,37,11,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Defias Gunpowder - slot 11 = 1: used'),
(3600102,0,2,10,634,310000,0,0,0,0,0,0,0,3600101,-1,4,-131.29100036621094,-591.2429809570312,18.077199935913086,4.792190074920654,0,'Defias Gunpowder - summon the Defias Overseer'),
(3600103,0,0,32,43001,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Iron Clad Door lever - the door is not closed: nothing moves'),
(3600104,0,0,82,18927,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Darkmoon chest - there once a player with 7938 complete enters'),
(3600105,0,0,32,999,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mr. Smite - out of combat: the rest goes'),
(3600105,0,1,32,533219,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mr. Smite - not changing weapons (reset since): the rest goes'),
(3600105,0,2,35,0,0,0,0,144111,150,13,16,0,0,0,0,0,0,0,0,0,'Mr. Smite - turn to the chest (:163); cosmetic, a no-op while he still moves (Unit.cpp:3202-3206)'),
(3600105,0,3,3,2,0,1,2,144111,150,13,16,0,0,0,0,1.6699999570846558,0,0,-1,0,'Mr. Smite - to the chest\'s contact point (point 0)'),
(3600105,0,4,113,3600106,0,0,0,0,0,0,4,0,0,0,0,0,0,0,0,10036016,'Mr. Smite - no chest within 150 yd: the weapons at once'),
(3600106,0,0,32,999,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mr. Smite - out of combat: the rest goes'),
(3600106,0,1,32,533219,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mr. Smite - not changing weapons (reset since): the rest goes'),
(3600106,0,2,28,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mr. Smite - stand (before the cast)'),
(3600106,0,3,19,0,0,0,0,0,0,0,0,10756,0,0,0,0,0,0,0,10036014,'Mr. Smite - below 33 %: the hammer'),
(3600106,0,4,15,6436,0,0,0,0,0,0,4,0,0,0,0,0,0,0,0,10036014,'Mr. Smite - below 33 %: Smite Hammer'),
(3600106,0,5,19,0,0,0,0,0,0,0,0,2183,2183,0,0,0,0,0,0,10036015,'Mr. Smite - 33 % or more: the two axes'),
(3600106,0,6,113,3600107,1000,1000,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Mr. Smite - back to the fight in 1 s'),
(3600107,0,0,32,999,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mr. Smite - out of combat: the rest goes'),
(3600107,0,1,32,533219,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mr. Smite - not changing weapons (reset since): the rest goes'),
(3600107,0,2,51,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mr. Smite - sheath: melee'),
(3600107,0,3,44,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,10036014,'Mr. Smite - phase 3'),
(3600107,0,4,44,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,10036015,'Mr. Smite - phase 2'),
(3600107,0,5,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mr. Smite - data 0 = 0: done changing'),
(3600107,0,6,42,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mr. Smite - melee on'),
(3600107,0,7,106,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mr. Smite - release: the top of the threat list is attacked, an empty list evades');
DELETE FROM `instance_data_slot` WHERE (`map`=36 AND `slot`=10) OR (`map`=36 AND `slot`=11) OR (`map`=36 AND `slot`=2) OR (`map`=36 AND `slot`=3);
INSERT INTO `instance_data_slot` (`map`,`slot`,`flags`,`name`) VALUES
(36,10,4,'cannon fired (TYPE_DEFIAS_ENDDOOR IN_PROGRESS)'),
(36,11,4,'gunpowder used (GUN_POWDER_EVENT)'),
(36,2,0,'Rhahk\'Zor (3 done)'),
(36,3,0,'entrance Fortitude given');
DELETE FROM `map_player_script` WHERE (`map_id`=36 AND `event`=0 AND `script_id`=3600104);
INSERT INTO `map_player_script` (`map_id`,`event`,`script_id`,`condition_id`,`flags`,`interval`,`comment`) VALUES
(36,0,3600104,10036012,0,0,'Darkmoon chest: a player with 7938 complete enters (OnPlayerEnter)');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(533931,1075,1,0,0,0,1);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (643,646) AND `ai_name`='';
