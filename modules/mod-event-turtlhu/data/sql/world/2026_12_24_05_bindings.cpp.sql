-- Script names of this module's C++ AI: applied only where that C++ is on.
UPDATE `creature_template` SET `script_name` = 'boss_concavius' WHERE `script_name` = '' AND `entry` IN (92213);
UPDATE `creature_template` SET `script_name` = 'concavius_summoner' WHERE `script_name` = '' AND `entry` IN (92210, 92211, 92212);
