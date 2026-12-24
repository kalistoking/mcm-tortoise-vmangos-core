-- The Crowd Pummeler (6229) as in Tortoise: EventAI casts Crowd Pummel in melee range and his spell list holds
-- Trample and Arcing Smash only. Idempotent; restart the world server after it.

REPLACE INTO `creature_ai_events` (`id`, `creature_id`, `condition_id`, `event_type`, `event_inverse_phase_mask`, `event_chance`, `event_flags`, `event_param1`, `event_param2`, `event_param3`, `event_param4`, `action1_script`, `action2_script`, `action3_script`, `comment`) VALUES (622901, 6229, 0, 9, 0, 100, 13, 0, 5, 17200, 33400, 622901, 0, 0, 'Crowd Pummeler 9-60 - Cast Crowd Pummel');
DELETE FROM `creature_ai_scripts` WHERE `id` = 622901;
INSERT IGNORE INTO `creature_ai_scripts` (`id`, `delay`, `priority`, `command`, `datalong`, `datalong2`, `datalong3`, `datalong4`, `target_param1`, `target_param2`, `target_type`, `data_flags`, `dataint`, `dataint2`, `dataint3`, `dataint4`, `x`, `y`, `z`, `o`, `condition_id`, `comments`) VALUES (622901, 0, 0, 15, 10887, 1, 0, 0, 0, 0, 4, 8, 0, 0, 0, 0, 0, 0, 0, 0, 0, 'Crowd Pummeler 9-60 - Cast Spell Crowd Pummel');
UPDATE `creature_spells` SET
  `castTarget_1` = 0,
  `spellId_3` = 0, `probability_3` = 0, `castTarget_3` = 0, `delayInitialMin_3` = 0, `delayInitialMax_3` = 0, `delayRepeatMin_3` = 0, `delayRepeatMax_3` = 0,
  `spellId_4` = 0, `probability_4` = 0, `castTarget_4` = 0,
  `spellId_5` = 0, `probability_5` = 0, `castTarget_5` = 0,
  `spellId_6` = 0, `probability_6` = 0, `castTarget_6` = 0,
  `spellId_7` = 0, `probability_7` = 0, `castTarget_7` = 0,
  `spellId_8` = 0, `probability_8` = 0, `castTarget_8` = 0,
  `castTarget_2` = 1
  WHERE `entry` = 62290;
UPDATE `creature_template` SET `ai_name` = 'EventAI' WHERE `entry` = 6229;
