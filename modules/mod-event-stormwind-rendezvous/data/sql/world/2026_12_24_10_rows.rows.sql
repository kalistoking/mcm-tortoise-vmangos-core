-- Rows of this module: what stands in for its C++ where the module's C++ switch is off (the installer applies
-- *.rows.sql only there). Idempotent.
DELETE FROM `quest_start_scripts` WHERE `id`='5503003';
REPLACE INTO `quest_start_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5503003','0','1','32','5500201','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Windsor masquerade - stop where the module answers'),
('5503003','0','2','107','0','0','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Windsor masquerade - remember the player who took the quest'),
('5503003','0','3','4','147','2','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Windsor masquerade - quest giver flag off'),
('5503003','0','4','114','3','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Windsor masquerade - the escort runs'),
('5503003','0','5','62','5503001','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Windsor masquerade - no escort left from before'),
('5503003','1','6','61','5503001','5400','0','0','0','0','0','512','0','0','0','0','0','0','0','0','0','Windsor masquerade - the escort, its target the player, 1.5 h at most'),
('5503003','1','7','31','0','0','0','0','0','0','0','512','5503007','0','0','0','0','0','0','0','0','Windsor masquerade - cancel the desp 5 script for the 20 min one'),
('5503003','1','8','39','5503008','0','0','0','0','0','0','512','100','0','0','0','0','0','0','0','0','Windsor masquerade - start the 20 min despawn'),
('5503003','1','9','39','5503011','0','0','0','0','0','0','512','100','0','0','0','0','0','0','0','0','Windsor masquerade - start the gate scene');
DELETE FROM `quest_start_scripts` WHERE `id` = 5503003
  AND NOT EXISTS (SELECT 1 FROM `quest_template` WHERE `StartScript` = 5503003);
