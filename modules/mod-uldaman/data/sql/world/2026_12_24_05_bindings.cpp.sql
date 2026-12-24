-- Script names of this module's C++ AI: applied only where that C++ is on.
UPDATE `creature_template` SET `script_name` = 'npc_lore_keeper_of_norgannon' WHERE `script_name` = '' AND `entry` IN (7172);
UPDATE `scripted_event_id` SET `script_name` = 'event_awaken_archaedas' WHERE `script_name` = '' AND `id` IN (2268);
UPDATE `scripted_event_id` SET `script_name` = 'event_awaken_stone_keeper' WHERE `script_name` = '' AND `id` IN (2228);
