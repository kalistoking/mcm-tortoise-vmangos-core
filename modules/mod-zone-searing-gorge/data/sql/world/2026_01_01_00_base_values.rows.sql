-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
UPDATE `creature_ai_events` SET `event_type`=0, `event_param1`=12000, `event_param2`=12000, `event_param3`=12000, `event_param4`=12000 WHERE `id`=840001;
UPDATE `creature_spells` SET `delayInitialMin_1`=8, `delayInitialMax_1`=8, `delayRepeatMin_1`=8, `delayRepeatMax_1`=8 WHERE `entry`=84000;
UPDATE `quest_template` SET `RequiredCondition`=5100002 WHERE `entry`=3566;
