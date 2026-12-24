-- Rows of this module: what stands in for its C++ where the module's C++ switch is off (the installer applies
-- *.rows.sql only there). Idempotent.
UPDATE `creature_spells` SET `scriptId_3`='2091502' WHERE `entry`='72710';
UPDATE `creature_spells` SET `scriptId_2`='2091502' WHERE `entry`='77950';
DELETE FROM `creature_spells_scripts` WHERE `id`='2091502';
REPLACE INTO `creature_spells_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('2091502','0','0','39','2091510','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','43001','Ward of Zum\'rah cast - the visit over the wards, once the totem stands (module off) (trt B249)');
UPDATE `gossip_menu` SET `script_id`='2091501' WHERE `entry`='1053' AND `text_id`='1653';
REPLACE INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
('1053','0','0','GOSSIP_OPTION_QUESTGIVER','0','2','2','0','0','0','0','0',NULL,'0','429055');
DELETE FROM `gossip_scripts` WHERE `id`='2091501';
REPLACE INTO `gossip_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('2091501','0','0','7','2936','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','209081','Tablet of Theka - The Spider God explored for the player alone (no distance check: with one the command fails the quest out of range) (trt B249)');
