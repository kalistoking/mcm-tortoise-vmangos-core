-- What both the module's C++ and its rows read: Cairne Bloodhoof and Saern Priderunner need
-- the gossip flag (npc_flags 3) for their gossip scripts to open. Safe to run twice.
UPDATE `creature_template` SET `npc_flags` = 3 WHERE `entry` IN (3057, 8664) AND `npc_flags` = 2;
