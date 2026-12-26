-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
UPDATE `game_event` SET `hardcoded`=0 WHERE `entry`=4;
UPDATE `game_event` SET `hardcoded`=0 WHERE `entry`=5;
UPDATE `game_event` SET `hardcoded`=0 WHERE `entry`=23;
UPDATE `game_event` SET `hardcoded`=0 WHERE `entry`=24;
