-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
DELETE FROM `conditions` WHERE `condition_entry` IN (10459301,10459302,10459303,10459304,10459305);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(10459301,9,1819,1,0,0,0),
(10459302,1021,176594,30,0,0,0),
(10459303,1021,104593,30,0,0,0),
(10459304,-1,230121,10459301,10459302,0,0),
(10459305,-1,230121,10459301,10459303,0,0);
DELETE FROM `gameobject_use_generic_script` WHERE (`entry`=104593 AND `script_id`=10459301) OR (`entry`=176594 AND `script_id`=10459302);
INSERT INTO `gameobject_use_generic_script` (`entry`,`script_id`,`condition_id`,`flags`,`comment`) VALUES
(104593,10459301,10459304,2,'Mausoleum Trigger: on quest 1819 with the door near, the trigger goes active and the door loses its interact condition, the use ends there'),
(176594,10459302,10459305,2,'Mausoleum door: on quest 1819 with the trigger near, the trigger is reset and Ulag comes if none lives, the door still opens');
DELETE FROM `generic_scripts` WHERE `id` IN (10459301,10459302);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(10459301,0,0,80,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mausoleum Trigger - goes active'),
(10459301,0,1,4,9,4,2,0,176594,30,13,258,0,0,0,0,0,0,0,0,0,'Mausoleum Trigger - the door near the user loses its interact condition'),
(10459302,0,0,80,1,0,0,0,104593,30,13,256,0,0,0,0,0,0,0,0,0,'Mausoleum door - the trigger near the user is ready again'),
(10459302,0,1,10,6390,300000,1,100,0,0,0,1,4,0,-1,1,2390.260009765625,336.4700012207031,40.0099983215332,2.259999990463257,0,'Mausoleum door - Ulag the Cleaver comes unless one lives within 100 yd of the user'),
(10459302,0,2,11,0,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mausoleum door - opens after Ulag is summoned');
DELETE FROM `conditions` WHERE `condition_entry` IN (10459301,10459302,10459303,10459304,10459305);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(10459301,9,1819,1,0,0,0),
(10459302,1021,176594,30,0,0,0),
(10459303,1021,104593,30,0,0,0),
(10459304,-1,230121,10459301,10459302,0,0),
(10459305,-1,230121,10459301,10459303,0,0);
DELETE FROM `gameobject_use_generic_script` WHERE (`entry`=104593 AND `script_id`=10459301) OR (`entry`=176594 AND `script_id`=10459302);
INSERT INTO `gameobject_use_generic_script` (`entry`,`script_id`,`condition_id`,`flags`,`comment`) VALUES
(104593,10459301,10459304,2,'Mausoleum Trigger: on quest 1819 with the door near, the trigger goes active and the door loses its interact condition, the use ends there'),
(176594,10459302,10459305,2,'Mausoleum door: on quest 1819 with the trigger near, the trigger is reset and Ulag comes if none lives, the door still opens');
DELETE FROM `generic_scripts` WHERE `id` IN (10459301,10459302);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(10459301,0,0,80,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mausoleum Trigger - goes active'),
(10459301,0,1,4,9,4,2,0,176594,30,13,258,0,0,0,0,0,0,0,0,0,'Mausoleum Trigger - the door near the user loses its interact condition'),
(10459302,0,0,80,1,0,0,0,104593,30,13,256,0,0,0,0,0,0,0,0,0,'Mausoleum door - the trigger near the user is ready again'),
(10459302,0,1,10,6390,300000,1,100,0,0,0,1,4,0,-1,1,2390.260009765625,336.4700012207031,40.0099983215332,2.259999990463257,0,'Mausoleum door - Ulag the Cleaver comes unless one lives within 100 yd of the user'),
(10459302,0,2,11,0,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mausoleum door - opens after Ulag is summoned');
DELETE FROM `conditions` WHERE `condition_entry` IN (10459301,10459302,10459303,10459304,10459305);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(10459301,9,1819,1,0,0,0),
(10459302,1021,176594,30,0,0,0),
(10459303,1021,104593,30,0,0,0),
(10459304,-1,230121,10459301,10459302,0,0),
(10459305,-1,230121,10459301,10459303,0,0);
DELETE FROM `gameobject_use_generic_script` WHERE (`entry`=104593 AND `script_id`=10459301) OR (`entry`=176594 AND `script_id`=10459302);
INSERT INTO `gameobject_use_generic_script` (`entry`,`script_id`,`condition_id`,`flags`,`comment`) VALUES
(104593,10459301,10459304,2,'Mausoleum Trigger: on quest 1819 with the door near, the trigger goes active and the door loses its interact condition, the use ends there'),
(176594,10459302,10459305,2,'Mausoleum door: on quest 1819 with the trigger near, the trigger is reset and Ulag comes if none lives, the door still opens');
DELETE FROM `generic_scripts` WHERE `id` IN (10459301,10459302);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(10459301,0,0,80,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mausoleum Trigger - goes active'),
(10459301,0,1,4,9,4,2,0,176594,30,13,258,0,0,0,0,0,0,0,0,0,'Mausoleum Trigger - the door near the user loses its interact condition'),
(10459302,0,0,80,1,0,0,0,104593,30,13,256,0,0,0,0,0,0,0,0,0,'Mausoleum door - the trigger near the user is ready again'),
(10459302,0,1,10,6390,300000,1,100,0,0,0,1,4,0,-1,1,2390.260009765625,336.4700012207031,40.0099983215332,2.259999990463257,0,'Mausoleum door - Ulag the Cleaver comes unless one lives within 100 yd of the user'),
(10459302,0,2,11,0,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mausoleum door - opens after Ulag is summoned');
DELETE FROM `conditions` WHERE `condition_entry` IN (10459301,10459302,10459303,10459304,10459305);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(10459301,9,1819,1,0,0,0),
(10459302,1021,176594,30,0,0,0),
(10459303,1021,104593,30,0,0,0),
(10459304,-1,230121,10459301,10459302,0,0),
(10459305,-1,230121,10459301,10459303,0,0);
DELETE FROM `gameobject_use_generic_script` WHERE (`entry`=104593 AND `script_id`=10459301) OR (`entry`=176594 AND `script_id`=10459302);
INSERT INTO `gameobject_use_generic_script` (`entry`,`script_id`,`condition_id`,`flags`,`comment`) VALUES
(104593,10459301,10459304,2,'Mausoleum Trigger: on quest 1819 with the door near, the trigger goes active and the door loses its interact condition, the use ends there'),
(176594,10459302,10459305,2,'Mausoleum door: on quest 1819 with the trigger near, the trigger is reset and Ulag comes if none lives, the door still opens');
DELETE FROM `generic_scripts` WHERE `id` IN (10459301,10459302);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(10459301,0,0,80,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mausoleum Trigger - goes active'),
(10459301,0,1,4,9,4,2,0,176594,30,13,258,0,0,0,0,0,0,0,0,0,'Mausoleum Trigger - the door near the user loses its interact condition'),
(10459302,0,0,80,1,0,0,0,104593,30,13,256,0,0,0,0,0,0,0,0,0,'Mausoleum door - the trigger near the user is ready again'),
(10459302,0,1,10,6390,300000,1,100,0,0,0,1,4,0,-1,1,2390.260009765625,336.4700012207031,40.0099983215332,2.259999990463257,0,'Mausoleum door - Ulag the Cleaver comes unless one lives within 100 yd of the user'),
(10459302,0,2,11,0,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mausoleum door - opens after Ulag is summoned');
DELETE FROM `conditions` WHERE `condition_entry` IN (10459301,10459302,10459303,10459304,10459305);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(10459301,9,1819,1,0,0,0),
(10459302,1021,176594,30,0,0,0),
(10459303,1021,104593,30,0,0,0),
(10459304,-1,230121,10459301,10459302,0,0),
(10459305,-1,230121,10459301,10459303,0,0);
DELETE FROM `gameobject_use_generic_script` WHERE (`entry`=104593 AND `script_id`=10459301) OR (`entry`=176594 AND `script_id`=10459302);
INSERT INTO `gameobject_use_generic_script` (`entry`,`script_id`,`condition_id`,`flags`,`comment`) VALUES
(104593,10459301,10459304,2,'Mausoleum Trigger: on quest 1819 with the door near, the trigger goes active and the door loses its interact condition, the use ends there'),
(176594,10459302,10459305,2,'Mausoleum door: on quest 1819 with the trigger near, the trigger is reset and Ulag comes if none lives, the door still opens');
DELETE FROM `generic_scripts` WHERE `id` IN (10459301,10459302);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(10459301,0,0,80,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mausoleum Trigger - goes active'),
(10459301,0,1,4,9,4,2,0,176594,30,13,258,0,0,0,0,0,0,0,0,0,'Mausoleum Trigger - the door near the user loses its interact condition'),
(10459302,0,0,80,1,0,0,0,104593,30,13,256,0,0,0,0,0,0,0,0,0,'Mausoleum door - the trigger near the user is ready again'),
(10459302,0,1,10,6390,300000,1,100,0,0,0,1,4,0,-1,1,2390.260009765625,336.4700012207031,40.0099983215332,2.259999990463257,0,'Mausoleum door - Ulag the Cleaver comes unless one lives within 100 yd of the user'),
(10459302,0,2,11,0,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mausoleum door - opens after Ulag is summoned');
DELETE FROM `conditions` WHERE `condition_entry` IN (10459301,10459302,10459303,10459304,10459305);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(10459301,9,1819,1,0,0,0),
(10459302,1021,176594,30,0,0,0),
(10459303,1021,104593,30,0,0,0),
(10459304,-1,230121,10459301,10459302,0,0),
(10459305,-1,230121,10459301,10459303,0,0);
DELETE FROM `gameobject_use_generic_script` WHERE (`entry`=104593 AND `script_id`=10459301) OR (`entry`=176594 AND `script_id`=10459302);
INSERT INTO `gameobject_use_generic_script` (`entry`,`script_id`,`condition_id`,`flags`,`comment`) VALUES
(104593,10459301,10459304,2,'Mausoleum Trigger: on quest 1819 with the door near, the trigger goes active and the door loses its interact condition, the use ends there'),
(176594,10459302,10459305,2,'Mausoleum door: on quest 1819 with the trigger near, the trigger is reset and Ulag comes if none lives, the door still opens');
DELETE FROM `generic_scripts` WHERE `id` IN (10459301,10459302);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(10459301,0,0,80,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mausoleum Trigger - goes active'),
(10459301,0,1,4,9,4,2,0,176594,30,13,258,0,0,0,0,0,0,0,0,0,'Mausoleum Trigger - the door near the user loses its interact condition'),
(10459302,0,0,80,1,0,0,0,104593,30,13,256,0,0,0,0,0,0,0,0,0,'Mausoleum door - the trigger near the user is ready again'),
(10459302,0,1,10,6390,300000,1,100,0,0,0,1,4,0,-1,1,2390.260009765625,336.4700012207031,40.0099983215332,2.259999990463257,0,'Mausoleum door - Ulag the Cleaver comes unless one lives within 100 yd of the user'),
(10459302,0,2,11,0,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mausoleum door - opens after Ulag is summoned');
DELETE FROM `conditions` WHERE `condition_entry` IN (10459301,10459302,10459303,10459304,10459305);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(10459301,9,1819,1,0,0,0),
(10459302,1021,176594,30,0,0,0),
(10459303,1021,104593,30,0,0,0),
(10459304,-1,230121,10459301,10459302,0,0),
(10459305,-1,230121,10459301,10459303,0,0);
DELETE FROM `gameobject_use_generic_script` WHERE (`entry`=104593 AND `script_id`=10459301) OR (`entry`=176594 AND `script_id`=10459302);
INSERT INTO `gameobject_use_generic_script` (`entry`,`script_id`,`condition_id`,`flags`,`comment`) VALUES
(104593,10459301,10459304,2,'Mausoleum Trigger: on quest 1819 with the door near, the trigger goes active and the door loses its interact condition, the use ends there'),
(176594,10459302,10459305,2,'Mausoleum door: on quest 1819 with the trigger near, the trigger is reset and Ulag comes if none lives, the door still opens');
DELETE FROM `generic_scripts` WHERE `id` IN (10459301,10459302);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(10459301,0,0,80,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mausoleum Trigger - goes active'),
(10459301,0,1,4,9,4,2,0,176594,30,13,258,0,0,0,0,0,0,0,0,0,'Mausoleum Trigger - the door near the user loses its interact condition'),
(10459302,0,0,80,1,0,0,0,104593,30,13,256,0,0,0,0,0,0,0,0,0,'Mausoleum door - the trigger near the user is ready again'),
(10459302,0,1,10,6390,300000,1,100,0,0,0,1,4,0,-1,1,2390.260009765625,336.4700012207031,40.0099983215332,2.259999990463257,0,'Mausoleum door - Ulag the Cleaver comes unless one lives within 100 yd of the user'),
(10459302,0,2,11,0,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mausoleum door - opens after Ulag is summoned');
