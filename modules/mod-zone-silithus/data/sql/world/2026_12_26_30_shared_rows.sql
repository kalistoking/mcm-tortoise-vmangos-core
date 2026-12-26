-- What both the module's C++ and its rows read: Captain Blackanvil needs
-- the gossip flag (npc_flags 3) for the gossip script to open. Safe to run twice.
UPDATE `creature_template` SET `npc_flags` = 3 WHERE `entry` IN (15440) AND `npc_flags` = 2;
