-- Script names of this module's C++ AI: applied only where that C++ is on.
UPDATE `creature_template` SET `script_name` = 'boss_pyroguard_emberseer' WHERE `script_name` = '' AND `entry` IN (9816);
UPDATE `creature_template` SET `script_name` = 'npc_geolier_main_noire' WHERE `script_name` = '' AND `entry` IN (10316);
UPDATE `creature_template` SET `script_name` = 'quartermaster_zigris' WHERE `script_name` = '' AND `entry` IN (9736);
UPDATE `scripted_event_id` SET `script_name` = 'event_free_pyroguard_emberseer' WHERE `script_name` = '' AND `id` IN (4884);
