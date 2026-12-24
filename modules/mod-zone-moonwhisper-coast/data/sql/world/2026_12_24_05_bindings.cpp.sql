-- Script names of this module's C++ AI: applied only where that C++ is on.
UPDATE `creature_template` SET `script_name` = 'npc_elder_starstrider' WHERE `script_name` = '' AND `entry` IN (63083);
UPDATE `areatrigger_template` SET `script_name` = 'at_moonwhisper_missing_caravans' WHERE `script_name` = '' AND `id` IN (5660, 5661);
