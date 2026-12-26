-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
DELETE FROM `creature_ai_scripts` WHERE `id`=9026012;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(9026012,0,0,15,23279,16386,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Solenor - Crippling Clip on himself'),
(9026012,0,1,0,0,0,0,0,0,0,0,0,9785,0,0,0,0,0,0,0,0,'Solenor - immobilized');
UPDATE `creature_template` SET `faction`=91 WHERE `entry`=14435;
UPDATE `tw_x_creature_template` SET `regeneration`=1 WHERE `entry`=14862;
UPDATE `creature_template` SET `npc_flags`=3 WHERE `entry`=15440;
UPDATE `creature_template` SET `gossip_menu_id`=5501471, `flags_extra`=1073741824 WHERE `entry`=15443;
UPDATE `gossip_menu_option` SET `action_script_id`=5501516 WHERE `menu_id`=6540 AND `id`=0;
UPDATE `gossip_menu_option` SET `action_script_id`=5501519 WHERE `menu_id`=6540 AND `id`=1;
UPDATE `gossip_menu_option` SET `action_script_id`=5501522 WHERE `menu_id`=6540 AND `id`=2;
UPDATE `gossip_menu_option` SET `action_script_id`=5501525 WHERE `menu_id`=6540 AND `id`=3;
UPDATE `gossip_menu_option` SET `action_script_id`=5501528 WHERE `menu_id`=6540 AND `id`=4;
UPDATE `gossip_menu_option` SET `action_script_id`=5501548 WHERE `menu_id`=6543 AND `id`=0;
UPDATE `gossip_menu_option` SET `action_script_id`=5501551 WHERE `menu_id`=6543 AND `id`=1;
UPDATE `gossip_menu_option` SET `action_script_id`=5501554 WHERE `menu_id`=6543 AND `id`=2;
UPDATE `gossip_menu_option` SET `action_script_id`=5501557 WHERE `menu_id`=6543 AND `id`=3;
UPDATE `gossip_menu_option` SET `action_script_id`=5501560 WHERE `menu_id`=6543 AND `id`=4;
UPDATE `gossip_menu_option` SET `action_script_id`=5501533 WHERE `menu_id`=6542 AND `id`=0;
UPDATE `gossip_menu_option` SET `action_script_id`=5501536 WHERE `menu_id`=6542 AND `id`=1;
UPDATE `gossip_menu_option` SET `action_script_id`=5501539 WHERE `menu_id`=6542 AND `id`=2;
UPDATE `gossip_menu_option` SET `action_script_id`=5501542 WHERE `menu_id`=6542 AND `id`=3;
UPDATE `gossip_menu_option` SET `action_script_id`=5501545 WHERE `menu_id`=6542 AND `id`=4;
DELETE FROM `gossip_scripts` WHERE `id`=654305;
DELETE FROM `gossip_scripts` WHERE `id`=654304;
DELETE FROM `gossip_scripts` WHERE `id`=654303;
DELETE FROM `gossip_scripts` WHERE `id`=654302;
DELETE FROM `gossip_scripts` WHERE `id`=654301;
DELETE FROM `gossip_scripts` WHERE `id`=654005;
DELETE FROM `gossip_scripts` WHERE `id`=654004;
DELETE FROM `gossip_scripts` WHERE `id`=654003;
DELETE FROM `gossip_scripts` WHERE `id`=654002;
DELETE FROM `gossip_scripts` WHERE `id`=654001;
DELETE FROM `gossip_scripts` WHERE `id`=654201;
DELETE FROM `gossip_scripts` WHERE `id`=654202;
DELETE FROM `gossip_scripts` WHERE `id`=654203;
DELETE FROM `gossip_scripts` WHERE `id`=654204;
DELETE FROM `gossip_scripts` WHERE `id`=654205;
UPDATE `script_texts` SET `type`=3 WHERE `entry`=-1000009;
