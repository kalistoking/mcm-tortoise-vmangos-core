-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
DELETE FROM `generic_scripts` WHERE `id` IN (1728001,1728002,1728003);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1728001,0,0,3,0,0,1,3,15891,0,11,18,1,0,0,0,0.4047999978065491,-943.989013671875,61.93840026855469,0,0,'Captured Farmer 15891 - walks to the keg, its contact point on his side (hillsbrad_foothills.cpp:81-99)'),
(1728001,0,1,3,0,0,1,3,15892,0,11,18,1,0,0,0,-0.7551000118255615,-942.875,61.93840026855469,0,0,'Captured Farmer 15892 - walks to the keg, its contact point on his side (hillsbrad_foothills.cpp:81-99)'),
(1728001,0,2,3,0,0,1,3,15893,0,11,18,1,0,0,0,0.08340000361204147,-941.6530151367188,61.93840026855469,0,0,'Captured Farmer 15893 - walks to the keg, its contact point on his side (hillsbrad_foothills.cpp:81-99)'),
(1728001,0,3,113,1728002,4501,4501,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Dusty Rug - the kneel 4.5 s on, a map timer in ms (hillsbrad_foothills.cpp:97)'),
(1728002,0,0,28,8,0,0,0,15891,0,11,18,0,0,0,0,0,0,0,0,0,'Captured Farmer 15891 - kneels at the keg (hillsbrad_foothills.cpp:100-105)'),
(1728002,0,1,113,1728003,2001,2001,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Dusty Rug - the smoke and the deaths 2 s on, a map timer in ms (hillsbrad_foothills.cpp:103)'),
(1728003,0,0,76,1730,120,0,0,0,0,0,0,0,0,0,0,0.4371170103549957,-942.7940063476562,62.93840026855469,6.28318977355957,0,'Dusty Rug - the Tainted Keg Smoke 1730 at the keg 1 yd up, 120 s (hillsbrad_foothills.cpp:107-112)'),
(1728003,0,1,28,0,0,0,0,15891,0,11,18,0,0,0,0,0,0,0,0,0,'Captured Farmer 15891 - stands (hillsbrad_foothills.cpp:113-114)'),
(1728003,0,2,48,100,1,0,0,15891,0,11,22,0,0,0,0,0,0,0,0,0,'Captured Farmer 15891 - dies by his own hand, all of his health (hillsbrad_foothills.cpp:115-122)'),
(1728003,0,3,48,100,1,0,0,15892,0,11,22,0,0,0,0,0,0,0,0,0,'Captured Farmer 15892 - dies by his own hand, all of his health (hillsbrad_foothills.cpp:115-122)'),
(1728003,0,4,48,100,1,0,0,15893,0,11,22,0,0,0,0,0,0,0,0,0,'Captured Farmer 15893 - dies by his own hand, all of his health (hillsbrad_foothills.cpp:115-122)');
DELETE FROM `quest_end_scripts` WHERE `id` IN (524,553);
INSERT INTO `quest_end_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(524,0,0,31,0,0,0,0,15891,0,11,16,0,0,0,0,0,0,0,0,121,'Dusty Rug - ends here while the farmer 15891 is dead (condition 121), the farmers of an earlier event wait for their respawn'),
(524,0,1,9,30031,120,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Dusty Rug - the Tainted Keg 30031 shown for 120 s (hillsbrad_foothills.cpp:145-149), already shown the step fails and ends the script'),
(524,0,2,113,1728001,2001,2001,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Dusty Rug - the walk 2 s on, a map timer in ms, the rug its own target (hillsbrad_foothills.cpp:144, :76)'),
(553,0,0,10,2433,0,1,200,0,0,0,0,4,0,-1,7,-741.9819946289062,-621.1859741210938,18.385299682617188,2.0504300594329834,0,'Helcular Grave - Helcular Remains 2433 rise, none while a living one stands within 200 yd (hillsbrad_foothills.cpp:41-52)');
UPDATE `quest_template` SET `CompleteScript`=524 WHERE `entry` IN (524) AND `CompleteScript`=0;
UPDATE `quest_template` SET `CompleteScript`=553 WHERE `entry` IN (553) AND `CompleteScript`=0;
DELETE FROM `generic_scripts` WHERE `id` IN (1728001,1728002,1728003);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1728001,0,0,3,0,0,1,3,15891,0,11,18,1,0,0,0,0.4047999978065491,-943.989013671875,61.93840026855469,0,0,'Captured Farmer 15891 - walks to the keg, its contact point on his side (hillsbrad_foothills.cpp:81-99)'),
(1728001,0,1,3,0,0,1,3,15892,0,11,18,1,0,0,0,-0.7551000118255615,-942.875,61.93840026855469,0,0,'Captured Farmer 15892 - walks to the keg, its contact point on his side (hillsbrad_foothills.cpp:81-99)'),
(1728001,0,2,3,0,0,1,3,15893,0,11,18,1,0,0,0,0.08340000361204147,-941.6530151367188,61.93840026855469,0,0,'Captured Farmer 15893 - walks to the keg, its contact point on his side (hillsbrad_foothills.cpp:81-99)'),
(1728001,0,3,113,1728002,4501,4501,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Dusty Rug - the kneel 4.5 s on, a map timer in ms (hillsbrad_foothills.cpp:97)'),
(1728002,0,0,28,8,0,0,0,15891,0,11,18,0,0,0,0,0,0,0,0,0,'Captured Farmer 15891 - kneels at the keg (hillsbrad_foothills.cpp:100-105)'),
(1728002,0,1,113,1728003,2001,2001,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Dusty Rug - the smoke and the deaths 2 s on, a map timer in ms (hillsbrad_foothills.cpp:103)'),
(1728003,0,0,76,1730,120,0,0,0,0,0,0,0,0,0,0,0.4371170103549957,-942.7940063476562,62.93840026855469,6.28318977355957,0,'Dusty Rug - the Tainted Keg Smoke 1730 at the keg 1 yd up, 120 s (hillsbrad_foothills.cpp:107-112)'),
(1728003,0,1,28,0,0,0,0,15891,0,11,18,0,0,0,0,0,0,0,0,0,'Captured Farmer 15891 - stands (hillsbrad_foothills.cpp:113-114)'),
(1728003,0,2,48,100,1,0,0,15891,0,11,22,0,0,0,0,0,0,0,0,0,'Captured Farmer 15891 - dies by his own hand, all of his health (hillsbrad_foothills.cpp:115-122)'),
(1728003,0,3,48,100,1,0,0,15892,0,11,22,0,0,0,0,0,0,0,0,0,'Captured Farmer 15892 - dies by his own hand, all of his health (hillsbrad_foothills.cpp:115-122)'),
(1728003,0,4,48,100,1,0,0,15893,0,11,22,0,0,0,0,0,0,0,0,0,'Captured Farmer 15893 - dies by his own hand, all of his health (hillsbrad_foothills.cpp:115-122)');
DELETE FROM `quest_end_scripts` WHERE `id` IN (524,553);
INSERT INTO `quest_end_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(524,0,0,31,0,0,0,0,15891,0,11,16,0,0,0,0,0,0,0,0,121,'Dusty Rug - ends here while the farmer 15891 is dead (condition 121), the farmers of an earlier event wait for their respawn'),
(524,0,1,9,30031,120,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Dusty Rug - the Tainted Keg 30031 shown for 120 s (hillsbrad_foothills.cpp:145-149), already shown the step fails and ends the script'),
(524,0,2,113,1728001,2001,2001,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Dusty Rug - the walk 2 s on, a map timer in ms, the rug its own target (hillsbrad_foothills.cpp:144, :76)'),
(553,0,0,10,2433,0,1,200,0,0,0,0,4,0,-1,7,-741.9819946289062,-621.1859741210938,18.385299682617188,2.0504300594329834,0,'Helcular Grave - Helcular Remains 2433 rise, none while a living one stands within 200 yd (hillsbrad_foothills.cpp:41-52)');
UPDATE `quest_template` SET `CompleteScript`=524 WHERE `entry` IN (524) AND `CompleteScript`=0;
UPDATE `quest_template` SET `CompleteScript`=553 WHERE `entry` IN (553) AND `CompleteScript`=0;
DELETE FROM `generic_scripts` WHERE `id` IN (1728001,1728002,1728003);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1728001,0,0,3,0,0,1,3,15891,0,11,18,1,0,0,0,0.4047999978065491,-943.989013671875,61.93840026855469,0,0,'Captured Farmer 15891 - walks to the keg, its contact point on his side (hillsbrad_foothills.cpp:81-99)'),
(1728001,0,1,3,0,0,1,3,15892,0,11,18,1,0,0,0,-0.7551000118255615,-942.875,61.93840026855469,0,0,'Captured Farmer 15892 - walks to the keg, its contact point on his side (hillsbrad_foothills.cpp:81-99)'),
(1728001,0,2,3,0,0,1,3,15893,0,11,18,1,0,0,0,0.08340000361204147,-941.6530151367188,61.93840026855469,0,0,'Captured Farmer 15893 - walks to the keg, its contact point on his side (hillsbrad_foothills.cpp:81-99)'),
(1728001,0,3,113,1728002,4501,4501,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Dusty Rug - the kneel 4.5 s on, a map timer in ms (hillsbrad_foothills.cpp:97)'),
(1728002,0,0,28,8,0,0,0,15891,0,11,18,0,0,0,0,0,0,0,0,0,'Captured Farmer 15891 - kneels at the keg (hillsbrad_foothills.cpp:100-105)'),
(1728002,0,1,113,1728003,2001,2001,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Dusty Rug - the smoke and the deaths 2 s on, a map timer in ms (hillsbrad_foothills.cpp:103)'),
(1728003,0,0,76,1730,120,0,0,0,0,0,0,0,0,0,0,0.4371170103549957,-942.7940063476562,62.93840026855469,6.28318977355957,0,'Dusty Rug - the Tainted Keg Smoke 1730 at the keg 1 yd up, 120 s (hillsbrad_foothills.cpp:107-112)'),
(1728003,0,1,28,0,0,0,0,15891,0,11,18,0,0,0,0,0,0,0,0,0,'Captured Farmer 15891 - stands (hillsbrad_foothills.cpp:113-114)'),
(1728003,0,2,48,100,1,0,0,15891,0,11,22,0,0,0,0,0,0,0,0,0,'Captured Farmer 15891 - dies by his own hand, all of his health (hillsbrad_foothills.cpp:115-122)'),
(1728003,0,3,48,100,1,0,0,15892,0,11,22,0,0,0,0,0,0,0,0,0,'Captured Farmer 15892 - dies by his own hand, all of his health (hillsbrad_foothills.cpp:115-122)'),
(1728003,0,4,48,100,1,0,0,15893,0,11,22,0,0,0,0,0,0,0,0,0,'Captured Farmer 15893 - dies by his own hand, all of his health (hillsbrad_foothills.cpp:115-122)');
DELETE FROM `quest_end_scripts` WHERE `id` IN (524,553);
INSERT INTO `quest_end_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(524,0,0,31,0,0,0,0,15891,0,11,16,0,0,0,0,0,0,0,0,121,'Dusty Rug - ends here while the farmer 15891 is dead (condition 121), the farmers of an earlier event wait for their respawn'),
(524,0,1,9,30031,120,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Dusty Rug - the Tainted Keg 30031 shown for 120 s (hillsbrad_foothills.cpp:145-149), already shown the step fails and ends the script'),
(524,0,2,113,1728001,2001,2001,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Dusty Rug - the walk 2 s on, a map timer in ms, the rug its own target (hillsbrad_foothills.cpp:144, :76)'),
(553,0,0,10,2433,0,1,200,0,0,0,0,4,0,-1,7,-741.9819946289062,-621.1859741210938,18.385299682617188,2.0504300594329834,0,'Helcular Grave - Helcular Remains 2433 rise, none while a living one stands within 200 yd (hillsbrad_foothills.cpp:41-52)');
UPDATE `quest_template` SET `CompleteScript`=524 WHERE `entry` IN (524) AND `CompleteScript`=0;
UPDATE `quest_template` SET `CompleteScript`=553 WHERE `entry` IN (553) AND `CompleteScript`=0;
DELETE FROM `generic_scripts` WHERE `id` IN (1728001,1728002,1728003);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1728001,0,0,3,0,0,1,3,15891,0,11,18,1,0,0,0,0.4047999978065491,-943.989013671875,61.93840026855469,0,0,'Captured Farmer 15891 - walks to the keg, its contact point on his side (hillsbrad_foothills.cpp:81-99)'),
(1728001,0,1,3,0,0,1,3,15892,0,11,18,1,0,0,0,-0.7551000118255615,-942.875,61.93840026855469,0,0,'Captured Farmer 15892 - walks to the keg, its contact point on his side (hillsbrad_foothills.cpp:81-99)'),
(1728001,0,2,3,0,0,1,3,15893,0,11,18,1,0,0,0,0.08340000361204147,-941.6530151367188,61.93840026855469,0,0,'Captured Farmer 15893 - walks to the keg, its contact point on his side (hillsbrad_foothills.cpp:81-99)'),
(1728001,0,3,113,1728002,4501,4501,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Dusty Rug - the kneel 4.5 s on, a map timer in ms (hillsbrad_foothills.cpp:97)'),
(1728002,0,0,28,8,0,0,0,15891,0,11,18,0,0,0,0,0,0,0,0,0,'Captured Farmer 15891 - kneels at the keg (hillsbrad_foothills.cpp:100-105)'),
(1728002,0,1,113,1728003,2001,2001,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Dusty Rug - the smoke and the deaths 2 s on, a map timer in ms (hillsbrad_foothills.cpp:103)'),
(1728003,0,0,76,1730,120,0,0,0,0,0,0,0,0,0,0,0.4371170103549957,-942.7940063476562,62.93840026855469,6.28318977355957,0,'Dusty Rug - the Tainted Keg Smoke 1730 at the keg 1 yd up, 120 s (hillsbrad_foothills.cpp:107-112)'),
(1728003,0,1,28,0,0,0,0,15891,0,11,18,0,0,0,0,0,0,0,0,0,'Captured Farmer 15891 - stands (hillsbrad_foothills.cpp:113-114)'),
(1728003,0,2,48,100,1,0,0,15891,0,11,22,0,0,0,0,0,0,0,0,0,'Captured Farmer 15891 - dies by his own hand, all of his health (hillsbrad_foothills.cpp:115-122)'),
(1728003,0,3,48,100,1,0,0,15892,0,11,22,0,0,0,0,0,0,0,0,0,'Captured Farmer 15892 - dies by his own hand, all of his health (hillsbrad_foothills.cpp:115-122)'),
(1728003,0,4,48,100,1,0,0,15893,0,11,22,0,0,0,0,0,0,0,0,0,'Captured Farmer 15893 - dies by his own hand, all of his health (hillsbrad_foothills.cpp:115-122)');
DELETE FROM `quest_end_scripts` WHERE `id` IN (524,553);
INSERT INTO `quest_end_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(524,0,0,31,0,0,0,0,15891,0,11,16,0,0,0,0,0,0,0,0,121,'Dusty Rug - ends here while the farmer 15891 is dead (condition 121), the farmers of an earlier event wait for their respawn'),
(524,0,1,9,30031,120,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Dusty Rug - the Tainted Keg 30031 shown for 120 s (hillsbrad_foothills.cpp:145-149), already shown the step fails and ends the script'),
(524,0,2,113,1728001,2001,2001,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Dusty Rug - the walk 2 s on, a map timer in ms, the rug its own target (hillsbrad_foothills.cpp:144, :76)'),
(553,0,0,10,2433,0,1,200,0,0,0,0,4,0,-1,7,-741.9819946289062,-621.1859741210938,18.385299682617188,2.0504300594329834,0,'Helcular Grave - Helcular Remains 2433 rise, none while a living one stands within 200 yd (hillsbrad_foothills.cpp:41-52)');
UPDATE `quest_template` SET `CompleteScript`=524 WHERE `entry` IN (524) AND `CompleteScript`=0;
UPDATE `quest_template` SET `CompleteScript`=553 WHERE `entry` IN (553) AND `CompleteScript`=0;
DELETE FROM `generic_scripts` WHERE `id` IN (1728001,1728002,1728003);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1728001,0,0,3,0,0,1,3,15891,0,11,18,1,0,0,0,0.4047999978065491,-943.989013671875,61.93840026855469,0,0,'Captured Farmer 15891 - walks to the keg, its contact point on his side (hillsbrad_foothills.cpp:81-99)'),
(1728001,0,1,3,0,0,1,3,15892,0,11,18,1,0,0,0,-0.7551000118255615,-942.875,61.93840026855469,0,0,'Captured Farmer 15892 - walks to the keg, its contact point on his side (hillsbrad_foothills.cpp:81-99)'),
(1728001,0,2,3,0,0,1,3,15893,0,11,18,1,0,0,0,0.08340000361204147,-941.6530151367188,61.93840026855469,0,0,'Captured Farmer 15893 - walks to the keg, its contact point on his side (hillsbrad_foothills.cpp:81-99)'),
(1728001,0,3,113,1728002,4501,4501,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Dusty Rug - the kneel 4.5 s on, a map timer in ms (hillsbrad_foothills.cpp:97)'),
(1728002,0,0,28,8,0,0,0,15891,0,11,18,0,0,0,0,0,0,0,0,0,'Captured Farmer 15891 - kneels at the keg (hillsbrad_foothills.cpp:100-105)'),
(1728002,0,1,113,1728003,2001,2001,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Dusty Rug - the smoke and the deaths 2 s on, a map timer in ms (hillsbrad_foothills.cpp:103)'),
(1728003,0,0,76,1730,120,0,0,0,0,0,0,0,0,0,0,0.4371170103549957,-942.7940063476562,62.93840026855469,6.28318977355957,0,'Dusty Rug - the Tainted Keg Smoke 1730 at the keg 1 yd up, 120 s (hillsbrad_foothills.cpp:107-112)'),
(1728003,0,1,28,0,0,0,0,15891,0,11,18,0,0,0,0,0,0,0,0,0,'Captured Farmer 15891 - stands (hillsbrad_foothills.cpp:113-114)'),
(1728003,0,2,48,100,1,0,0,15891,0,11,22,0,0,0,0,0,0,0,0,0,'Captured Farmer 15891 - dies by his own hand, all of his health (hillsbrad_foothills.cpp:115-122)'),
(1728003,0,3,48,100,1,0,0,15892,0,11,22,0,0,0,0,0,0,0,0,0,'Captured Farmer 15892 - dies by his own hand, all of his health (hillsbrad_foothills.cpp:115-122)'),
(1728003,0,4,48,100,1,0,0,15893,0,11,22,0,0,0,0,0,0,0,0,0,'Captured Farmer 15893 - dies by his own hand, all of his health (hillsbrad_foothills.cpp:115-122)');
DELETE FROM `quest_end_scripts` WHERE `id` IN (524,553);
INSERT INTO `quest_end_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(524,0,0,31,0,0,0,0,15891,0,11,16,0,0,0,0,0,0,0,0,121,'Dusty Rug - ends here while the farmer 15891 is dead (condition 121), the farmers of an earlier event wait for their respawn'),
(524,0,1,9,30031,120,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Dusty Rug - the Tainted Keg 30031 shown for 120 s (hillsbrad_foothills.cpp:145-149), already shown the step fails and ends the script'),
(524,0,2,113,1728001,2001,2001,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Dusty Rug - the walk 2 s on, a map timer in ms, the rug its own target (hillsbrad_foothills.cpp:144, :76)'),
(553,0,0,10,2433,0,1,200,0,0,0,0,4,0,-1,7,-741.9819946289062,-621.1859741210938,18.385299682617188,2.0504300594329834,0,'Helcular Grave - Helcular Remains 2433 rise, none while a living one stands within 200 yd (hillsbrad_foothills.cpp:41-52)');
UPDATE `quest_template` SET `CompleteScript`=524 WHERE `entry` IN (524) AND `CompleteScript`=0;
UPDATE `quest_template` SET `CompleteScript`=553 WHERE `entry` IN (553) AND `CompleteScript`=0;
DELETE FROM `generic_scripts` WHERE `id` IN (1728001,1728002,1728003);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1728001,0,0,3,0,0,1,3,15891,0,11,18,1,0,0,0,0.4047999978065491,-943.989013671875,61.93840026855469,0,0,'Captured Farmer 15891 - walks to the keg, its contact point on his side (hillsbrad_foothills.cpp:81-99)'),
(1728001,0,1,3,0,0,1,3,15892,0,11,18,1,0,0,0,-0.7551000118255615,-942.875,61.93840026855469,0,0,'Captured Farmer 15892 - walks to the keg, its contact point on his side (hillsbrad_foothills.cpp:81-99)'),
(1728001,0,2,3,0,0,1,3,15893,0,11,18,1,0,0,0,0.08340000361204147,-941.6530151367188,61.93840026855469,0,0,'Captured Farmer 15893 - walks to the keg, its contact point on his side (hillsbrad_foothills.cpp:81-99)'),
(1728001,0,3,113,1728002,4501,4501,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Dusty Rug - the kneel 4.5 s on, a map timer in ms (hillsbrad_foothills.cpp:97)'),
(1728002,0,0,28,8,0,0,0,15891,0,11,18,0,0,0,0,0,0,0,0,0,'Captured Farmer 15891 - kneels at the keg (hillsbrad_foothills.cpp:100-105)'),
(1728002,0,1,113,1728003,2001,2001,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Dusty Rug - the smoke and the deaths 2 s on, a map timer in ms (hillsbrad_foothills.cpp:103)'),
(1728003,0,0,76,1730,120,0,0,0,0,0,0,0,0,0,0,0.4371170103549957,-942.7940063476562,62.93840026855469,6.28318977355957,0,'Dusty Rug - the Tainted Keg Smoke 1730 at the keg 1 yd up, 120 s (hillsbrad_foothills.cpp:107-112)'),
(1728003,0,1,28,0,0,0,0,15891,0,11,18,0,0,0,0,0,0,0,0,0,'Captured Farmer 15891 - stands (hillsbrad_foothills.cpp:113-114)'),
(1728003,0,2,48,100,1,0,0,15891,0,11,22,0,0,0,0,0,0,0,0,0,'Captured Farmer 15891 - dies by his own hand, all of his health (hillsbrad_foothills.cpp:115-122)'),
(1728003,0,3,48,100,1,0,0,15892,0,11,22,0,0,0,0,0,0,0,0,0,'Captured Farmer 15892 - dies by his own hand, all of his health (hillsbrad_foothills.cpp:115-122)'),
(1728003,0,4,48,100,1,0,0,15893,0,11,22,0,0,0,0,0,0,0,0,0,'Captured Farmer 15893 - dies by his own hand, all of his health (hillsbrad_foothills.cpp:115-122)');
DELETE FROM `quest_end_scripts` WHERE `id` IN (524,553);
INSERT INTO `quest_end_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(524,0,0,31,0,0,0,0,15891,0,11,16,0,0,0,0,0,0,0,0,121,'Dusty Rug - ends here while the farmer 15891 is dead (condition 121), the farmers of an earlier event wait for their respawn'),
(524,0,1,9,30031,120,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Dusty Rug - the Tainted Keg 30031 shown for 120 s (hillsbrad_foothills.cpp:145-149), already shown the step fails and ends the script'),
(524,0,2,113,1728001,2001,2001,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Dusty Rug - the walk 2 s on, a map timer in ms, the rug its own target (hillsbrad_foothills.cpp:144, :76)'),
(553,0,0,10,2433,0,1,200,0,0,0,0,4,0,-1,7,-741.9819946289062,-621.1859741210938,18.385299682617188,2.0504300594329834,0,'Helcular Grave - Helcular Remains 2433 rise, none while a living one stands within 200 yd (hillsbrad_foothills.cpp:41-52)');
UPDATE `quest_template` SET `CompleteScript`=524 WHERE `entry` IN (524) AND `CompleteScript`=0;
UPDATE `quest_template` SET `CompleteScript`=553 WHERE `entry` IN (553) AND `CompleteScript`=0;
DELETE FROM `generic_scripts` WHERE `id` IN (1728001,1728002,1728003);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1728001,0,0,3,0,0,1,3,15891,0,11,18,1,0,0,0,0.4047999978065491,-943.989013671875,61.93840026855469,0,0,'Captured Farmer 15891 - walks to the keg, its contact point on his side (hillsbrad_foothills.cpp:81-99)'),
(1728001,0,1,3,0,0,1,3,15892,0,11,18,1,0,0,0,-0.7551000118255615,-942.875,61.93840026855469,0,0,'Captured Farmer 15892 - walks to the keg, its contact point on his side (hillsbrad_foothills.cpp:81-99)'),
(1728001,0,2,3,0,0,1,3,15893,0,11,18,1,0,0,0,0.08340000361204147,-941.6530151367188,61.93840026855469,0,0,'Captured Farmer 15893 - walks to the keg, its contact point on his side (hillsbrad_foothills.cpp:81-99)'),
(1728001,0,3,113,1728002,4501,4501,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Dusty Rug - the kneel 4.5 s on, a map timer in ms (hillsbrad_foothills.cpp:97)'),
(1728002,0,0,28,8,0,0,0,15891,0,11,18,0,0,0,0,0,0,0,0,0,'Captured Farmer 15891 - kneels at the keg (hillsbrad_foothills.cpp:100-105)'),
(1728002,0,1,113,1728003,2001,2001,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Dusty Rug - the smoke and the deaths 2 s on, a map timer in ms (hillsbrad_foothills.cpp:103)'),
(1728003,0,0,76,1730,120,0,0,0,0,0,0,0,0,0,0,0.4371170103549957,-942.7940063476562,62.93840026855469,6.28318977355957,0,'Dusty Rug - the Tainted Keg Smoke 1730 at the keg 1 yd up, 120 s (hillsbrad_foothills.cpp:107-112)'),
(1728003,0,1,28,0,0,0,0,15891,0,11,18,0,0,0,0,0,0,0,0,0,'Captured Farmer 15891 - stands (hillsbrad_foothills.cpp:113-114)'),
(1728003,0,2,48,100,1,0,0,15891,0,11,22,0,0,0,0,0,0,0,0,0,'Captured Farmer 15891 - dies by his own hand, all of his health (hillsbrad_foothills.cpp:115-122)'),
(1728003,0,3,48,100,1,0,0,15892,0,11,22,0,0,0,0,0,0,0,0,0,'Captured Farmer 15892 - dies by his own hand, all of his health (hillsbrad_foothills.cpp:115-122)'),
(1728003,0,4,48,100,1,0,0,15893,0,11,22,0,0,0,0,0,0,0,0,0,'Captured Farmer 15893 - dies by his own hand, all of his health (hillsbrad_foothills.cpp:115-122)');
DELETE FROM `quest_end_scripts` WHERE `id` IN (524,553);
INSERT INTO `quest_end_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(524,0,0,31,0,0,0,0,15891,0,11,16,0,0,0,0,0,0,0,0,121,'Dusty Rug - ends here while the farmer 15891 is dead (condition 121), the farmers of an earlier event wait for their respawn'),
(524,0,1,9,30031,120,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Dusty Rug - the Tainted Keg 30031 shown for 120 s (hillsbrad_foothills.cpp:145-149), already shown the step fails and ends the script'),
(524,0,2,113,1728001,2001,2001,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Dusty Rug - the walk 2 s on, a map timer in ms, the rug its own target (hillsbrad_foothills.cpp:144, :76)'),
(553,0,0,10,2433,0,1,200,0,0,0,0,4,0,-1,7,-741.9819946289062,-621.1859741210938,18.385299682617188,2.0504300594329834,0,'Helcular Grave - Helcular Remains 2433 rise, none while a living one stands within 200 yd (hillsbrad_foothills.cpp:41-52)');
UPDATE `quest_template` SET `CompleteScript`=524 WHERE `entry` IN (524) AND `CompleteScript`=0;
UPDATE `quest_template` SET `CompleteScript`=553 WHERE `entry` IN (553) AND `CompleteScript`=0;
