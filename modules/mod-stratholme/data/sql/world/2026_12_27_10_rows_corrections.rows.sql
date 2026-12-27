-- Cannon Master Willey (10997) pulled from 8-27 yd: the aggro rule 1099742 holds him where he stands, and now also puts him in
-- phase 1 (at range), as m_bInMelee = false does in boss_cannon_master_willey.cpp. Rule 1099741 (chases) is masked in phase 0:
-- without this step a player who came under 8 yd, went past 27 yd or left his sight before the first 500 ms check was not
-- chased until he stood at 8-27 yd in sight again. Safe to run twice.
DELETE FROM `creature_ai_scripts` WHERE `id`=1099742 AND `delay`=0 AND `priority`=1 AND `command`=44;
INSERT INTO `creature_ai_scripts` (`id`, `delay`, `priority`, `command`, `datalong`, `datalong2`, `datalong3`, `datalong4`, `target_param1`, `target_param2`, `target_type`, `data_flags`, `dataint`, `dataint2`, `dataint3`, `dataint4`, `x`, `y`, `z`, `o`, `condition_id`, `comments`) VALUES
(1099742, 0, 1, 44, 1, 0, 0, 0, 0, 0, 0, 4, 0, 0, 0, 0, 0, 0, 0, 0, 0, 'Cannon Master Willey - at range (phase 1)');
