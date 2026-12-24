-- Rows of this module: what stands in for its C++ where the module's C++ switch is off (the installer applies
-- *.rows.sql only there). Idempotent.
DELETE FROM `creature_ai_scripts` WHERE `id`='5503520';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5503520','0','0','10','15261','60000','0','0','0','0','0','0','327808','0','-1','1','0','0','0','0','0','Dragon of Nightmare - Lethon: a Spirit Shade at the player Draw Spirit hit, his facing, hidden, 60 s or dead');
