-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
UPDATE `creature_ai_events` SET `event_type`=0, `event_flags`=141, `event_param1`=6600, `event_param2`=6600, `event_param3`=8100, `event_param4`=8100 WHERE `id`=444202;
DELETE FROM `creature_ai_scripts` WHERE `id`=444202;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(444202,0,0,15,11972,4,0,0,0,0,1,8,0,0,0,0,0,0,0,0,0,'Razorfen Defender - Cast Spell Shield Bash');
DELETE FROM `creature_ai_scripts` WHERE `id`=462501;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(462501,0,0,37,1,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Death s Head Ward Keeper - Set Instance Data'),
(462501,0,1,37,4,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,10047139,'Death\'s Head Ward Keeper - a death with no keeper counted: the C++ count wraps, slot 4 = 1 (rfk-rows D5)'),
(462501,0,2,37,2,1,2,0,0,0,0,0,0,0,0,0,0,0,0,0,43001,'Death\'s Head Ward Keeper - one keeper fewer, slot 2 (rfk-rows D5)'),
(462501,0,3,87,0,0,0,0,35698,0,14,0,0,0,0,0,0,0,0,0,10047140,'Agathelos\'s ward - the last keeper: an activated ward reset (DoUseDoorOrButton; rfk-rows D5)'),
(462501,0,4,11,35698,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,10047140,'Agathelos\'s ward - the last keeper: a ready shut ward opened (DoUseDoorOrButton; rfk-rows D5)'),
(462501,0,5,12,35698,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,10047140,'Agathelos\'s ward - the last keeper: a ready open ward shut (DoUseDoorOrButton; rfk-rows D5)'),
(462501,0,6,37,3,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,10047140,'Agathelos\'s ward - the last keeper: slot 3 = 3, saved (m_auiEncounter[0]; rfk-rows D5, D6)'),
(462501,0,7,25,1,0,0,0,87486,0,11,2,0,0,0,0,0,0,0,0,10047140,'Agathelos the Raging - the last keeper: runs (SetWalk(false); rfk-rows D5, D7)'),
(462501,0,8,20,2,1,0,0,87486,0,11,2,0,0,0,0,0,0,0,0,10047140,'Agathelos the Raging - the last keeper: his path, repeated (MoveWaypoint(); rfk-rows D5, D7)');
UPDATE `creature_template` SET `spell_list_id`=0 WHERE `entry`=4442;
