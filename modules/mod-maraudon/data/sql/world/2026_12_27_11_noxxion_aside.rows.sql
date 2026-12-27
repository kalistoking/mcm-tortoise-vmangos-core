-- Noxxion's 15 s aside as the C++ plays it: it returns from its update while he is aside, so he picks no target, does not
-- evade, and his timers stand still. With the rows the friendly faction made his next target pick evade him: he healed
-- to full, his fight started again and the next five Spawn came 19 s after his return in place of 40 s.
-- The soft hold (8) keeps his victim, pauses his events (1), keeps his target (2) and skips the self-evade (4).
DELETE FROM `creature_ai_scripts` WHERE `id`=1328203 AND `delay`=0 AND `priority`=11;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1328203,0,11,106,1,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Noxxion - held while aside: his victim stays, no swing, no evade, his timers paused');
DELETE FROM `generic_scripts` WHERE `id`=1328203 AND `delay`=15 AND `priority`=4;
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1328203,15,4,106,0,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Noxxion - the hold ends');
