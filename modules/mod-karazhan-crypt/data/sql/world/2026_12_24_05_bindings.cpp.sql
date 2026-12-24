-- Script names of this module's C++ AI: applied only where that C++ is on.
UPDATE `creature_template` SET `script_name` = 'skeletal_remains' WHERE `script_name` = '' AND `entry` IN (91924);
UPDATE `creature_template` SET `script_name` = 'tomb_bat' WHERE `script_name` = '' AND `entry` IN (91921);
UPDATE `creature_template` SET `script_name` = 'trigger_summon_alarus' WHERE `script_name` = '' AND `entry` IN (91931);
UPDATE `gameobject_template` SET `script_name` = 'karazhan_crypt_gate' WHERE `script_name` = '' AND `entry` IN (177203);
UPDATE `gameobject_template` SET `script_name` = 'necrotic_rune' WHERE `script_name` = '' AND `entry` IN (177302, 177305, 177306, 177307, 177308, 177309);
UPDATE `gameobject_template` SET `script_name` = 'skeletal_remains_trigger' WHERE `script_name` = '' AND `entry` IN (177310);
UPDATE `gameobject_template` SET `script_name` = 'tomb_bat_event_trigger' WHERE `script_name` = '' AND `entry` IN (177300);
UPDATE `map_template` SET `script_name` = 'instance_karazhan_crypt' WHERE `script_name` = '' AND `entry` IN (800);
