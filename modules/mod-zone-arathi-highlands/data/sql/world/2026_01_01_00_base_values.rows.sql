-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
UPDATE `creature_ai_events` SET `event_type`=2, `event_flags`=13, `event_param1`=79, `event_param2`=0, `event_param3`=15000, `event_param4`=25000 WHERE `id`=271302;
DELETE FROM `creature_ai_scripts` WHERE `id`=271302;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(271302,0,0,15,3627,1,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Kinelory - Cast Spell Rejuvenation');
UPDATE `creature_spells` SET `delayInitialMin_1`=5, `delayInitialMax_1`=7, `delayRepeatMin_1`=25, `delayRepeatMax_1`=30 WHERE `entry`=27130;
