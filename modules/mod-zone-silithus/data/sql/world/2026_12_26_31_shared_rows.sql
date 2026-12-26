-- What both the module's C++ and its rows read: Prince Thunderaan is hostile (faction 91, Tortoise's value).
-- Neither his script nor Demitrian's summon sets a faction, so with 35 he stands friendly and cannot be
-- fought. Safe to run twice.
UPDATE `creature_template` SET `faction` = 91 WHERE `entry` = 14435 AND `faction` = 35;
