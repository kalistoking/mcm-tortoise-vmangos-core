-- Script bindings of this module that every installation needs.
UPDATE `creature_template` SET `script_name` = 'npc_sv_herald' WHERE `script_name` = '' AND `entry` IN (13760, 13761);
UPDATE `creature_template` SET `script_name` = 'npc_sv_human_leader' WHERE `script_name` = '' AND `entry` IN (93000);
UPDATE `creature_template` SET `script_name` = 'npc_sv_orc_leader' WHERE `script_name` = '' AND `entry` IN (93005);
UPDATE `creature_template` SET `script_name` = 'npc_sv_trash_mobs' WHERE `script_name` = '' AND `entry` IN (93001, 93002, 93003, 93004, 93006, 93007, 93008, 93009);
