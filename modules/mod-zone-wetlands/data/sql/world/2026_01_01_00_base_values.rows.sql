-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
UPDATE `creature_spells` SET `delayInitialMin_1`=1, `delayInitialMax_1`=3, `delayRepeatMax_1`=15 WHERE `entry`=49620;
