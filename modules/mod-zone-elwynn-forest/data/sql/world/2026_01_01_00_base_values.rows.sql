-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
DELETE FROM `conditions` WHERE `condition_entry` IN (800301);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(800301,1,1243,0,0,0,1);
DELETE FROM `conditions` WHERE `condition_entry` IN (800301);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(800301,1,1243,0,0,0,1);
DELETE FROM `conditions` WHERE `condition_entry` IN (800301);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(800301,1,1243,0,0,0,1);
DELETE FROM `conditions` WHERE `condition_entry` IN (800301);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(800301,1,1243,0,0,0,1);
DELETE FROM `conditions` WHERE `condition_entry` IN (800301);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(800301,1,1243,0,0,0,1);
DELETE FROM `conditions` WHERE `condition_entry` IN (800301);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(800301,1,1243,0,0,0,1);
DELETE FROM `conditions` WHERE `condition_entry` IN (800301);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(800301,1,1243,0,0,0,1);
DELETE FROM `creature_ai_scripts` WHERE `id` IN (9026107);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(9026107,0,0,42,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Faulk - no melee again after a fight');
DELETE FROM `creature_ai_events` WHERE `id` IN (9026108);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(9026108,6172,0,30,0,100,0,0,0,0,0,9026107,0,0,'Henze Faulk - out of combat: no melee again');
