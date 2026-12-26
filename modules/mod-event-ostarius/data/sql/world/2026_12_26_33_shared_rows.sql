-- What both the module's C++ and its rows read: the Uldum Pedestal carries flag 4, interact condition
-- (Tortoise's value). A player can click it only while it has a quest to give him or one of his to take back,
-- so Summon Stone Watcher is out of reach without such a quest. Safe to run twice.
UPDATE `gameobject_template` SET `flags` = 4 WHERE `entry` = 142343 AND `flags` = 0;
