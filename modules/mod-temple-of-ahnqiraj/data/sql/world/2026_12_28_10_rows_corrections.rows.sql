-- The C++ turns an eye tentacle to the player it casts at (SetFacingToObject, which sends the turn to the
-- client). Command 120 alone turns it on the server only; TURN_TO sends the turn.
DELETE FROM `generic_scripts` WHERE `id` IN (5317034,5317035);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5317034,0,0,15,26143,0,0,0,0,0,0,24,0,0,0,0,0,0,0,0,0,'Eye Tentacle - Mind Flay (26143) at the player picked'),
(5317034,0,1,35,0,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Eye Tentacle - it turns to the player (SetFacingToObject)'),
(5317034,0,2,120,0,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Eye Tentacle - it selects the player (SetTargetGuid)'),
(5317035,0,0,120,0,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Giant Eye Tentacle - it selects the player (SetTargetGuid)'),
(5317035,0,1,35,0,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Giant Eye Tentacle - it turns to the player (SetFacingToObject)'),
(5317035,0,2,15,26134,0,0,0,0,0,0,24,0,0,0,0,0,0,0,0,0,'Giant Eye Tentacle - the green beam (26134) at the player picked');
