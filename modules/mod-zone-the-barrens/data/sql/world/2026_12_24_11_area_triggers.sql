-- The trigger rows of the Affray, in both states: with the module's C++ the script only marks quest 1719 explored,
-- which neither the C++ nor the core does; without it the script also starts the event.
REPLACE INTO `areatrigger_generic_script` (`trigger_id`,`script_id`,`condition_id`,`flags`,`comment`) VALUES
(522,5500608,5500622,0,'The Barrens - the Affray, a living player with 1719 incomplete near Twiggy');
