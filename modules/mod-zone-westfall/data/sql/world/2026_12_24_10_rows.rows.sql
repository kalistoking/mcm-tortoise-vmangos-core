-- Rows of this module: what stands in for its C++ where the module's C++ switch is off (the installer applies
-- *.rows.sql only there). Idempotent.
DELETE FROM `creature_ai_scripts` WHERE `id`='5400031';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5400031','0','3','39','5400023','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','0','the 15 s wait of point 7, out of combat'),
('5400031','0','2','10','6180','30000','0','0','0','0','0','0','0','5400017','-1','4','-11430.353515625','1618.333984375','72.63200378417969','0','0','Daphne summons Defias Raider 3 at Spawn3, out of combat 30 s, no attack order (westfall.cpp:221)'),
('5400031','0','1','10','6180','30000','0','0','0','0','0','0','0','5400016','-1','4','-11422.998046875','1616.10595703125','74.15299987792969','0','0','Daphne summons Defias Raider 2 at Spawn2, out of combat 30 s, no attack order (westfall.cpp:221)'),
('5400031','0','0','10','6180','30000','0','0','0','0','0','0','0','5400015','-1','4','-11428.51953125','1612.7569580078125','72.24099731445312','0','0','Daphne summons Defias Raider 1 at Spawn1, out of combat 30 s, no attack order (westfall.cpp:221)');
DELETE FROM `creature_ai_scripts` WHERE `id`='5400032';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5400032','0','5','39','5400024','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','0','the 15 s wait of point 8, out of combat'),
('5400032','0','4','10','6180','30000','0','0','0','0','0','0','0','5400018','-1','4','-11423.306640625','1621.032958984375','74.2239990234375','0','0','Daphne summons Defias Raider 4 at Spawn4, out of combat 30 s, no attack order (westfall.cpp:235)'),
('5400032','0','3','10','6180','30000','0','0','0','0','0','0','0','5400017','-1','4','-11430.353515625','1618.333984375','72.63200378417969','0','0','Daphne summons Defias Raider 3 at Spawn3, out of combat 30 s, no attack order (westfall.cpp:235)'),
('5400032','0','2','10','6180','30000','0','0','0','0','0','0','0','5400016','-1','4','-11422.998046875','1616.10595703125','74.15299987792969','0','0','Daphne summons Defias Raider 2 at Spawn2, out of combat 30 s, no attack order (westfall.cpp:235)'),
('5400032','0','1','10','6180','30000','0','0','0','0','0','0','0','5400015','-1','4','-11428.51953125','1612.7569580078125','72.24099731445312','0','0','Daphne summons Defias Raider 1 at Spawn1, out of combat 30 s, no attack order (westfall.cpp:235)'),
('5400032','0','0','51','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','ranged sheath (westfall.cpp:152)');
DELETE FROM `creature_ai_scripts` WHERE `id`='5400033';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5400033','0','6','39','5400025','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','0','the 10 s wait of point 9, out of combat'),
('5400033','0','5','10','6180','30000','0','0','0','0','0','0','0','5400019','-1','4','-11427.140625','1623.219970703125','73.16799926757812','0','0','Daphne summons Defias Raider 5 at Spawn5, out of combat 30 s, no attack order (westfall.cpp:249)'),
('5400033','0','4','10','6180','30000','0','0','0','0','0','0','0','5400018','-1','4','-11423.306640625','1621.032958984375','74.2239990234375','0','0','Daphne summons Defias Raider 4 at Spawn4, out of combat 30 s, no attack order (westfall.cpp:249)'),
('5400033','0','3','10','6180','30000','0','0','0','0','0','0','0','5400017','-1','4','-11430.353515625','1618.333984375','72.63200378417969','0','0','Daphne summons Defias Raider 3 at Spawn3, out of combat 30 s, no attack order (westfall.cpp:249)'),
('5400033','0','2','10','6180','30000','0','0','0','0','0','0','0','5400016','-1','4','-11422.998046875','1616.10595703125','74.15299987792969','0','0','Daphne summons Defias Raider 2 at Spawn2, out of combat 30 s, no attack order (westfall.cpp:249)'),
('5400033','0','1','10','6180','30000','0','0','0','0','0','0','0','5400015','-1','4','-11428.51953125','1612.7569580078125','72.24099731445312','0','0','Daphne summons Defias Raider 1 at Spawn1, out of combat 30 s, no attack order (westfall.cpp:249)'),
('5400033','0','0','51','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','ranged sheath (westfall.cpp:160)');
DELETE FROM `generic_scripts` WHERE `id`='5400017';
REPLACE INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5400017','0','0','34','0','0','0','0','0','0','0','0','0','0','0','0','-11468.400390625','1535.0799560546875','50.400901794433594','0','0','home at the spot where Daphne stands when she sends a wave (westfall.cpp:264)'),
('5400017','0','1','3','0','0','0','2','0','0','0','0','2','0','0','0','-11454.533203125','1558.678955078125','52.49700164794922','0','0','walks to WP3a, point id 2 (westfall.cpp:223, :237, :251)');
DELETE FROM `generic_scripts` WHERE `id`='5400018';
REPLACE INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5400018','0','0','34','0','0','0','0','0','0','0','0','0','0','0','0','-11468.400390625','1535.0799560546875','50.400901794433594','0','0','home at the spot where Daphne stands when she sends a wave (westfall.cpp:264)'),
('5400018','0','1','3','0','0','0','2','0','0','0','0','3','0','0','0','-11449.48828125','1557.8170166015625','53.44300079345703','0','0','walks to WP4a, point id 3 (westfall.cpp:223, :237, :251)');
