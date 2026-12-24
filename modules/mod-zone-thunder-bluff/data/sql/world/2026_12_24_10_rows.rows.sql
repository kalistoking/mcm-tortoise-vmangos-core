-- Rows of this module: what stands in for its C++ where the module's C++ switch is off (the installer applies
-- *.rows.sql only there). Idempotent.
DELETE FROM `creature_ai_scripts` WHERE `id`='305704';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('305704','0','0','15','22911','4','0','0','0','0','5','24','0','0','0','0','0','0','0','0','0','Cairne Bloodhoof - Charge 22911 at a random attacker but the top one, the step fails while none or no cast (thunder_bluff.cpp:99-101)'),
('305704','0','0','15','22911','4','0','0','0','0','5','24','0','0','0','0','0','0','0','0','0','Cairne Bloodhoof - Charge 22911 at a random attacker but the top one, the step fails while none or no cast (thunder_bluff.cpp:99-101)');
UPDATE `creature_template` SET `spell_list_id`='3057001' WHERE `entry`='3057' AND `patch`='0';
