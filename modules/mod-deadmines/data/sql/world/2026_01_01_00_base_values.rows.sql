-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
DELETE FROM `creature_ai_events` WHERE `id`=64601;
UPDATE `creature_ai_events` SET `condition_id`=10036023, `event_inverse_phase_mask`=14, `event_chance`=100, `event_flags`=141, `event_param1`=100, `event_param2`=100, `event_param3`=100, `event_param4`=100, `action1_script`=3600101, `comment`='Mr. Smite - Stomp below 66 % (33 % or more): melee off, say, hold, to the chest for the axes' WHERE `id`=64602;
UPDATE `creature_ai_events` SET `condition_id`=10036024, `event_inverse_phase_mask`=10, `event_chance`=100, `event_flags`=141, `event_param1`=100, `event_param2`=100, `event_param3`=100, `event_param4`=100, `action1_script`=3600102, `comment`='Mr. Smite - Stomp below 33 %: melee off, say, hold, to the chest for the hammer' WHERE `id`=64603;
UPDATE `creature_ai_events` SET `event_inverse_phase_mask`=11, `event_chance`=100, `event_flags`=137, `event_param1`=4000, `event_param2`=4000, `event_param3`=1500, `event_param4`=4000, `action1_script`=3600103, `comment`='Mr. Smite - Thrash: 4 s into phase 2, then 1.5-4 s after each cast that lands' WHERE `id`=64604;
UPDATE `creature_ai_events` SET `event_type`=0, `event_inverse_phase_mask`=7, `event_flags`=137, `event_param1`=9000, `event_param2`=9000, `event_param3`=11000, `event_param4`=11000, `action1_script`=3600104, `comment`='Mr. Smite - Smite Slam: 9 s into phase 3, then 11 s after each cast that lands' WHERE `id`=64605;
UPDATE `creature_ai_events` SET `event_type`=7, `event_param1`=0, `action1_script`=3600105, `comment`='Mr. Smite - Evade: his sword back, phase 0 (Reset)' WHERE `id`=64606;
UPDATE `gameobject_template` SET `data2`=3600101 WHERE `entry`=16398;
