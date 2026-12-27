-- Mist (quest 938) as a follower: the map event gives her the escort state without the pull (4 | 2), and an evade during the
-- follow brings her back to her player, not home.
UPDATE `quest_start_scripts` SET `datalong4`=6 WHERE `id`=938 AND `command`=61 AND `datalong`=3568020;
DELETE FROM `creature_ai_events` WHERE `id` IN (3568004);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(3568004,3568,3568032,7,0,100,1024,0,0,0,0,3568004,0,0,'Mist - an evade during the follow');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (3568004);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(3568004,0,0,20,15,0,0,0,3568020,0,23,16,0,0,0,0,2,0,0,1.5707963705062866,0,'Mist - back to her player (FollowerAI EnterEvadeMode)');
