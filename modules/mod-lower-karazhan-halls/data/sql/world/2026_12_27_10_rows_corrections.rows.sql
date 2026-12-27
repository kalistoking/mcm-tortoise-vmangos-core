-- Moroes' second gossip text ("It seems all preparations are in order") belongs to the same condition as his challenge
-- option: Araxxna, Blackwald, Howlfang and Grizikil are dead (boss_moroes.cpp, OnGossipHello). The rows gave both texts
-- no condition, and of two such texts the core takes the later one, so he said it to every new arrival. Safe to run twice.
UPDATE `gossip_menu` SET `condition_id` = 532004 WHERE `entry` = 6122500 AND `text_id` = 61226;
