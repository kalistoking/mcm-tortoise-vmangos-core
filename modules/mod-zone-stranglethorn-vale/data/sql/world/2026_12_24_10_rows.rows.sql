-- Rows of this module: what stands in for its C++ where the module's C++ switch is off (the installer applies
-- *.rows.sql only there). Idempotent.
DELETE FROM `creature_ai_scripts` WHERE `id`='4900043';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('4900043','0','3','39','4900031','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','0','the yell at 20 s, the run on at 25 s (stranglethorn_vale.cpp:221-222)'),
('4900043','0','0','28','8','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','point 7: he kneels (stranglethorn_vale.cpp:212)'),
('4900043','0','2','10','15069','30000','0','0','0','0','0','0','0','0','-1','1','-11818.5498046875','1344.4000244140625','7.929999828338623','0','0','the Heart of Hakkar, 30 s or dead (stranglethorn_vale.cpp:219)'),
('4900043','0','1','0','0','0','0','0','0','0','0','0','10474','0','0','0','0','0','0','0','0','10474 (stranglethorn_vale.cpp:213)'),
('4900043','0','4','20','0','0','0','1','0','0','0','0','0','0','0','0','0','0','0','0','0','the wait without the path: a fight in it does not walk him on (stranglethorn_vale.cpp:217)');
DELETE FROM `generic_scripts` WHERE `id`='4900031';
REPLACE INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('4900031','25','2','39','4900032','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','4900017','the path on, once he is out of a fight (stranglethorn_vale.cpp:267)'),
('4900031','25','1','25','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','4900017','he runs (stranglethorn_vale.cpp:266)'),
('4900031','25','0','28','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','4900017','25 s on: he stands (stranglethorn_vale.cpp:265)'),
('4900031','20','0','114','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','4900017','20 s on: the player not found yet'),
('4900031','20','2','114','0','8183','0','0','4900022','0','23','16','0','0','0','0','0','0','0','0','4900017','the player found'),
('4900031','20','8','76','180391','5000','0','2','4900022','0','23','16','0','0','0','0','-14421.2001953125','475.5','11.539999961853027','0.00009999999747378752','4900017','spell emitter 5 of 5, used by the player (stranglethorn_vale.cpp:184-188, :245-249)'),
('4900031','20','7','76','180391','5000','0','2','4900022','0','23','16','0','0','0','0','-14335.849609375','513.9500122070312','8.859999656677246','0.00009999999747378752','4900017','spell emitter 4 of 5, used by the player (stranglethorn_vale.cpp:184-188, :245-249)'),
('4900031','20','6','76','180391','5000','0','2','4900022','0','23','16','0','0','0','0','-11881.5302734375','1250.4200439453125','6.71999979019165','0.00009999999747378752','4900017','spell emitter 3 of 5, used by the player (stranglethorn_vale.cpp:184-188, :245-249)'),
('4900031','20','5','76','180391','5000','0','2','4900022','0','23','16','0','0','0','0','-11771.919921875','1273.800048828125','3.9600000381469727','0.00009999999747378752','4900017','spell emitter 2 of 5, used by the player (stranglethorn_vale.cpp:184-188, :245-249)'),
('4900031','20','4','76','180391','5000','0','2','4900022','0','23','16','0','0','0','0','-11818.5498046875','1344.4000244140625','7.929999828338623','0.00009999999747378752','4900017','spell emitter 1 of 5, used by the player (stranglethorn_vale.cpp:184-188, :245-249)'),
('4900031','20','3','0','0','0','0','0','0','0','0','0','10537','0','0','0','0','0','0','0','4900018','no player: the yell with no target (stranglethorn_vale.cpp:258)'),
('4900031','20','1','0','0','0','0','0','4900022','0','23','16','10537','0','0','0','0','0','0','0','4900017','the zone yell to the player, with its shout (stranglethorn_vale.cpp:257-258)');
