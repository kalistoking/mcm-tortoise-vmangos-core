-- The area triggers that do by rows what the module's C++ does. The core runs a trigger's rows before its C++
-- script, so they are only there with the C++ off.
REPLACE INTO `areatrigger_generic_script` (`trigger_id`,`script_id`,`condition_id`,`flags`,`comment`) VALUES
(1667,5500910,5500901,3,'Dustwallow Marsh - Sentry Point, a living player not a GM with 1265 incomplete');
-- The conditions only these rows use.
REPLACE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5500901,9,1265,1,0,0,0),
(5500910,1080,5500909,50,2,1,0),
(5500911,-3,5500910,0,0,0,0);
-- The scripts those rows call, and the scripts those start.
DELETE FROM `generic_scripts` WHERE `id` IN (5500910,5500911,5500912,5500913,5500915);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5500910,0,0,7,1265,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Archmage Tervosh - 1265 complete for the player (dustwallow_marsh.cpp:234)'),
(5500910,0,1,68,5500915,2,4967,50,0,0,0,0,5500912,0,0,0,0,0,0,0,0,'Archmage Tervosh - one waiting at the point waits 60 s again (dustwallow_marsh.cpp:270)'),
(5500910,0,2,32,5500908,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Archmage Tervosh - one at the point still in the event: no other (dustwallow_marsh.cpp:247)'),
(5500910,0,3,10,4967,0,0,0,0,0,0,0,2,5500911,-1,8,-3476.860107421875,-4106.740234375,17.107200622558594,5.420159816741943,5500911,'Archmage Tervosh - none there: summoned at the point, active (dustwallow_marsh.cpp:250)'),
(5500910,0,4,10,4967,0,0,0,0,0,0,0,2,5500912,-1,8,-3476.860107421875,-4106.740234375,17.107200622558594,5.420159816741943,5500910,'Archmage Tervosh - one teleporting back: a new one, invisible first (dustwallow_marsh.cpp:275)'),
(5500911,0,0,4,46,640,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Archmage Tervosh - not attackable, immune to npcs (dustwallow_marsh.cpp:259)'),
(5500911,0,1,114,0,550911,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Archmage Tervosh - in the event (dustwallow_marsh.cpp:263)'),
(5500911,1001,2,15,7141,0,0,0,0,0,0,516,0,0,0,0,0,0,0,0,0,'Archmage Tervosh - the arrival visual (dustwallow_marsh.cpp:124)'),
(5500911,3002,3,68,5500913,2,5085,10,0,0,0,516,1100,0,0,0,0,0,0,0,0,'Archmage Tervosh - the guards within 10 yd, alive and out of a fight, salute him (dustwallow_marsh.cpp:140, 145)'),
(5500911,3002,4,114,0,550912,0,0,0,0,0,512,0,0,0,0,0,0,0,0,0,'Archmage Tervosh - waits (dustwallow_marsh.cpp:154)'),
(5500911,3002,5,115,5500910,60000,0,0,0,0,0,512,0,0,0,0,0,0,0,0,0,'Archmage Tervosh - for 60 s (dustwallow_marsh.cpp:51)'),
(5500912,0,0,4,46,640,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Archmage Tervosh - not attackable, immune to npcs (dustwallow_marsh.cpp:259)'),
(5500912,0,1,103,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Archmage Tervosh - invisible (dustwallow_marsh.cpp:284)'),
(5500912,0,2,114,0,550913,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Archmage Tervosh - in the event, before his arrival (dustwallow_marsh.cpp:290)'),
(5500912,3001,3,103,1,0,0,0,0,0,0,512,0,0,0,0,0,0,0,0,0,'Archmage Tervosh - visible after 3 s (dustwallow_marsh.cpp:289, 110)'),
(5500912,4002,4,15,7141,0,0,0,0,0,0,516,0,0,0,0,0,0,0,0,0,'Archmage Tervosh - the arrival visual (dustwallow_marsh.cpp:124)'),
(5500912,6003,5,68,5500913,2,5085,10,0,0,0,516,1100,0,0,0,0,0,0,0,0,'Archmage Tervosh - the guards within 10 yd, alive and out of a fight, salute him (dustwallow_marsh.cpp:140, 145)'),
(5500912,6003,6,114,0,550912,0,0,0,0,0,512,0,0,0,0,0,0,0,0,0,'Archmage Tervosh - waits (dustwallow_marsh.cpp:154)'),
(5500912,6003,7,115,5500910,60000,0,0,0,0,0,512,0,0,0,0,0,0,0,0,0,'Archmage Tervosh - for 60 s (dustwallow_marsh.cpp:51)'),
(5500913,0,0,35,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Theramore Guard - stops and faces Tervosh (dustwallow_marsh.cpp:140, 141)'),
(5500913,0,1,1,66,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Theramore Guard - salutes (dustwallow_marsh.cpp:150)'),
(5500915,0,0,115,5500910,60000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Archmage Tervosh - a new player: 60 s again (dustwallow_marsh.cpp:87)');
