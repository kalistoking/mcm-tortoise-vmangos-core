-- The script names of the faire music object and the Steam Tonk creatures, put back after a run with the C++ off.
UPDATE `gameobject_template` SET `script_name` = 'go_darkmoon_faire_music' WHERE `script_name` = '' AND `entry` = 180335;
UPDATE `creature_template` SET `script_name` = 'npc_steam_tonk' WHERE `script_name` = '' AND `entry` = 15328;
UPDATE `creature_template` SET `script_name` = 'npc_tonk_mine' WHERE `script_name` = '' AND `entry` = 15368;
UPDATE `creature_template` SET `script_name` = 'npc_tonk_mortar' WHERE `script_name` = '' AND `entry` = 16121;
