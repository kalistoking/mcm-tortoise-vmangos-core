-- Rows of this module: what stands in for its C++ where the module's C++ switch is off (the installer applies
-- *.rows.sql only there). Idempotent.
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('26188','0','3704','-1','0','0','1','0','Door Lever: not there once Rhahk\'Zor is dead (slot 2 = 3)');
