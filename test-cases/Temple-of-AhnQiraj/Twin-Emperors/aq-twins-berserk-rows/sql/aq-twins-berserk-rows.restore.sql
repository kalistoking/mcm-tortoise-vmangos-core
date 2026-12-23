-- RESTORE: the final values of the rows scaled by aq-twins-berserk-rows.sql, then `reload creature_ai_events` on the world (console).
UPDATE `creature_ai_events` SET `event_param1` = 3600000, `event_param2` = 3600000, `event_param3` = 300000, `event_param4` = 300000 WHERE `id` = 1527541 AND `creature_id` = 15275;
UPDATE `creature_ai_events` SET `event_param1` = 3600000, `event_param2` = 3600000, `event_param3` = 300000, `event_param4` = 300000 WHERE `id` = 1527641 AND `creature_id` = 15276;
DELETE FROM `lab_overlay` WHERE `name` = 'aq-twins-berserk-rows';
