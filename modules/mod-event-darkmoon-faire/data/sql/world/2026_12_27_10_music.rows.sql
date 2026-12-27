-- Darkmoon Faire music (gameobject 180335) as rows: the sound 8440, heard by distance, 1 s after the spawn and
-- then every 5 minutes while the faire is on (event 4 or 5, condition 946). Condition 230000 keeps the rows off
-- while the object's C++ script is loaded. Needs mod-tortoise-db-scripts (command 105).
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(230000,1062,0,0,0,0,1);

DELETE FROM `generic_scripts` WHERE `id` IN (5504400,5504401);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`condition_id`,`comments`) VALUES
(5504400,0,0,105,1000,5504401,230000,'Darkmoon Faire music: spawn, the first play in 1 s'),
(5504401,0,0,16,8440,2,946,'Darkmoon Faire music: play while the faire is on'),
(5504401,0,1,105,300000,5504401,0,'Darkmoon Faire music: again in 5 min');

DELETE FROM `gameobject_spawn_state` WHERE `guid` IN (21,28594);
INSERT INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
(21,0,0,-1,0,0,0,5504400,'Darkmoon Faire music'),
(28594,0,0,-1,0,0,0,5504400,'Darkmoon Faire music');
