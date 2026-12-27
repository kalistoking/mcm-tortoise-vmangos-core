-- Neto the Time Weaver: the rows form speaks through gossip menu 65130; the template has to point at it.
UPDATE `creature_template` SET `gossip_menu_id` = 65130 WHERE `entry` = 65130 AND `gossip_menu_id` = 0;
