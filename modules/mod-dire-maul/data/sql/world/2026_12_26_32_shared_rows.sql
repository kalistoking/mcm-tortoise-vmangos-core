-- What both the module's C++ and its rows read: Knot Thimblejack is a quest giver without the gossip flag
-- (npc_flags 2, Tortoise's value). His script sends its gossip page to a quest giver hello; the rows get the
-- same page through extra flag 0x40000000 (gossip page without the gossip flag) and options of the quest giver
-- flag. Safe to run twice.
UPDATE `creature_template` SET `npc_flags` = 2, `flags_extra` = `flags_extra` | 1073741824 WHERE `entry` = 14338;
UPDATE `gossip_menu_option` SET `npc_option_npcflag` = 2 WHERE `menu_id` = 1433800 AND `npc_option_npcflag` = 1;
