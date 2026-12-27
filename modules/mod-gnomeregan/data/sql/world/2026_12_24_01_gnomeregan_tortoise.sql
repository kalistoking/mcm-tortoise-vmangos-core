-- Gnomeregan as in Tortoise: the upstream rework's rows leave, Tortoise's rows come back from the mcm_dead_ tables,
-- and the values the rework changed in place are Tortoise's again. Only the Crowd Pummeler (6229, spell list 62290)
-- keeps the upstream behaviour. Needs mod-gnomeregan of the core. Idempotent; restart the world server after it.
-- The rows come from the mcm_dead_ tables of the converted world. A world without them (stock) keeps its own
-- Gnomeregan: nothing below runs there.

DROP PROCEDURE IF EXISTS `mcm_gnomeregan_tortoise`;
DELIMITER ??
CREATE PROCEDURE `mcm_gnomeregan_tortoise`()
BEGIN
IF EXISTS (SELECT 1 FROM information_schema.TABLES WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'mcm_dead_creature_ai_events') THEN

DELETE FROM `creature` WHERE `guid` IN (8102726, 8102727, 8102728, 8102729, 8102730, 8102731, 8102732, 8102733, 8102734, 8102735, 8102747, 8102748, 8102749, 8102750, 8102751);
DELETE FROM `creature_addon` WHERE `guid` IN (1246212, 1246213, 1246214, 1246215, 1246216, 1246217, 1246218);
DELETE FROM `creature_groups` WHERE `member_guid` IN (30118, 30129, 30130, 30164, 30167, 30168, 30169, 30170, 30176, 30177, 30178, 30181, 30182, 30183, 30184, 30185, 30188, 30189, 30190, 30191, 30195, 30196, 30197, 30198, 30200, 30201, 30202, 30203, 30204, 30209, 30210, 30211, 30212, 30224, 30243, 30248, 30251, 30253, 30256, 30257, 30268, 30274, 30275, 30281, 30282, 30283, 30284, 30289, 30290, 30291, 30292, 30294, 30298, 30299, 30300, 30301, 30303, 30307, 30309, 30311, 30326, 30332, 30333, 30348, 30349, 30354, 30355, 30356, 30357, 30361, 30362, 30363, 30364, 30374, 30375, 30376, 30377, 30379, 30380, 30381, 30382, 30393, 30399, 31981, 31982, 31983, 31987, 31990, 31991, 31992, 31993, 31995, 31996, 31998, 31999, 32000, 32103, 32104, 33390, 33395, 33397, 33398, 33399, 33400, 33404, 33405, 33422, 33426, 33427, 33428, 33429, 33432, 33434, 33435, 33436, 33437, 33439, 33440, 33441, 33442, 33454, 33456, 33471, 33472, 33473, 33474, 33478, 33480, 33482, 33483, 33484, 33485, 33488, 33490, 33494, 33495, 33497, 33500, 8102731, 8102732, 8102733, 8102734, 8102747, 8102748, 8102749, 8102750);
DELETE FROM `gameobject` WHERE `guid` IN (8100283, 8100284, 8100285);
DELETE FROM `creature_ai_events` WHERE `id` IN (620601, 620602, 620603, 620604, 620605, 620606, 620607, 620608, 620701, 620702, 621101, 621102, 621201, 621202, 621801, 622301, 622302, 622303, 622304, 622305, 622801, 622802, 623501, 632901, 632902, 639101, 639102, 639103, 639201, 639202, 639203, 639204, 639205, 640701, 640702, 760301, 760302, 760303, 780001, 780002, 780003, 780004, 784901, 784902, 784903, 784904, 784905, 791501, 799801, 799802, 799803, 803501, 803502, 803503, 803504, 803505, 803506, 803507, 803508);
DELETE FROM `creature_ai_scripts` WHERE `id` IN (620601, 620602, 620603, 620604, 620605, 620606, 620607, 620608, 620701, 620702, 621101, 621102, 621201, 621202, 621203, 621801, 622301, 622302, 622303, 622304, 622305, 622801, 622802, 623501, 632901, 632902, 639101, 639102, 639103, 639201, 639202, 639203, 639204, 639205, 640701, 640702, 760301, 760302, 760303, 780001, 780002, 780003, 780004, 784901, 784902, 784903, 784905, 791501, 799801, 799802, 799803, 803501, 803502, 803503, 803504, 803505, 803506, 803507);
DELETE FROM `creature_movement` WHERE `id` IN (30132, 30134, 30137, 30143, 30144, 30213, 30214, 30215, 30216, 30217, 30305, 30391, 590004, 8102727, 8102728, 8102729, 8102730, 8102735, 8102751);
DELETE FROM `creature_movement_scripts` WHERE `id` IN (799802, 799803, 799804, 799805, 799806, 799807, 799808, 799809, 799810);
DELETE FROM `creature_movement_special` WHERE `id` IN (799801);
DELETE FROM `creature_spells_scripts` WHERE `id` IN (11511);
DELETE FROM `gameobject_scripts` WHERE `id` IN (32384, 32385, 32386);
DELETE FROM `generic_scripts` WHERE `id` IN (621201, 780001, 785001, 785002, 785003, 785004, 791501, 799801, 799802, 799803, 799804, 799805, 799806, 799807);
DELETE FROM `gossip_scripts` WHERE `id` IN (799801);
DELETE FROM `gossip_menu` WHERE `entry` IN (1080);
DELETE FROM `quest_start_scripts` WHERE `id` IN (2904);
DELETE FROM `gossip_menu_option` WHERE `menu_id` = 1080 AND `id` = 0;
DELETE FROM `creature_spells` WHERE `entry` IN (62110, 62120, 62200, 62260, 62270, 62280, 62300, 62320, 62350, 63290, 63910, 77380, 78000, 78001, 90062070, 90062230, 90062340);
DELETE FROM `spell_script_target` WHERE `entry` = 10732 AND `targetEntry` = 6230;
DELETE FROM `spell_script_target` WHERE `entry` = 10732 AND `targetEntry` = 6232;
DELETE FROM `creature_ai_events` WHERE `id` IN (SELECT `id` FROM `mcm_dead_creature_ai_events` WHERE `mcm_rule` LIKE 'gnomeregan\_%' AND `creature_id` <> 6229);
INSERT IGNORE INTO `creature_ai_events` (`id`, `creature_id`, `condition_id`, `event_type`, `event_inverse_phase_mask`, `event_chance`, `event_flags`, `event_param1`, `event_param2`, `event_param3`, `event_param4`, `action1_script`, `action2_script`, `action3_script`, `comment`) SELECT `id`, `creature_id`, `condition_id`, `event_type`, `event_inverse_phase_mask`, `event_chance`, `event_flags`, `event_param1`, `event_param2`, `event_param3`, `event_param4`, `action1_script`, `action2_script`, `action3_script`, `comment` FROM `mcm_dead_creature_ai_events` WHERE `mcm_rule` LIKE 'gnomeregan\_%' AND `creature_id` <> 6229;
DELETE FROM `creature_ai_scripts` WHERE `id` IN (SELECT `id` FROM `mcm_dead_creature_ai_scripts` WHERE `mcm_rule` LIKE 'gnomeregan\_%' AND `id` NOT BETWEEN 622901 AND 622999);
INSERT IGNORE INTO `creature_ai_scripts` (`id`, `delay`, `priority`, `command`, `datalong`, `datalong2`, `datalong3`, `datalong4`, `target_param1`, `target_param2`, `target_type`, `data_flags`, `dataint`, `dataint2`, `dataint3`, `dataint4`, `x`, `y`, `z`, `o`, `condition_id`, `comments`) SELECT `id`, `delay`, `priority`, `command`, `datalong`, `datalong2`, `datalong3`, `datalong4`, `target_param1`, `target_param2`, `target_type`, `data_flags`, `dataint`, `dataint2`, `dataint3`, `dataint4`, `x`, `y`, `z`, `o`, `condition_id`, `comments` FROM `mcm_dead_creature_ai_scripts` WHERE `mcm_rule` LIKE 'gnomeregan\_%' AND `id` NOT BETWEEN 622901 AND 622999;
DELETE FROM `creature_movement` WHERE `id` IN (SELECT `id` FROM `mcm_dead_creature_movement` WHERE `mcm_rule` LIKE 'gnomeregan\_%');
INSERT IGNORE INTO `creature_movement` (`id`, `point`, `position_x`, `position_y`, `position_z`, `orientation`, `waittime`, `wander_distance`, `script_id`, `path_id`, `straight_path`) SELECT `id`, `point`, `position_x`, `position_y`, `position_z`, `orientation`, `waittime`, `wander_distance`, `script_id`, `path_id`, `straight_path` FROM `mcm_dead_creature_movement` WHERE `mcm_rule` LIKE 'gnomeregan\_%';
DELETE FROM `creature_spells` WHERE `entry` IN (SELECT `entry` FROM `mcm_dead_creature_spells` WHERE `mcm_rule` LIKE 'gnomeregan\_%' AND `entry` <> 62290);
INSERT IGNORE INTO `creature_spells` (`entry`, `name`, `spellId_1`, `probability_1`, `castTarget_1`, `targetParam1_1`, `targetParam2_1`, `castFlags_1`, `delayInitialMin_1`, `delayInitialMax_1`, `delayRepeatMin_1`, `delayRepeatMax_1`, `scriptId_1`, `spellId_2`, `probability_2`, `castTarget_2`, `targetParam1_2`, `targetParam2_2`, `castFlags_2`, `delayInitialMin_2`, `delayInitialMax_2`, `delayRepeatMin_2`, `delayRepeatMax_2`, `scriptId_2`, `spellId_3`, `probability_3`, `castTarget_3`, `targetParam1_3`, `targetParam2_3`, `castFlags_3`, `delayInitialMin_3`, `delayInitialMax_3`, `delayRepeatMin_3`, `delayRepeatMax_3`, `scriptId_3`, `spellId_4`, `probability_4`, `castTarget_4`, `targetParam1_4`, `targetParam2_4`, `castFlags_4`, `delayInitialMin_4`, `delayInitialMax_4`, `delayRepeatMin_4`, `delayRepeatMax_4`, `scriptId_4`, `spellId_5`, `probability_5`, `castTarget_5`, `targetParam1_5`, `targetParam2_5`, `castFlags_5`, `delayInitialMin_5`, `delayInitialMax_5`, `delayRepeatMin_5`, `delayRepeatMax_5`, `scriptId_5`, `spellId_6`, `probability_6`, `castTarget_6`, `targetParam1_6`, `targetParam2_6`, `castFlags_6`, `delayInitialMin_6`, `delayInitialMax_6`, `delayRepeatMin_6`, `delayRepeatMax_6`, `scriptId_6`, `spellId_7`, `probability_7`, `castTarget_7`, `targetParam1_7`, `targetParam2_7`, `castFlags_7`, `delayInitialMin_7`, `delayInitialMax_7`, `delayRepeatMin_7`, `delayRepeatMax_7`, `scriptId_7`, `spellId_8`, `probability_8`, `castTarget_8`, `targetParam1_8`, `targetParam2_8`, `castFlags_8`, `delayInitialMin_8`, `delayInitialMax_8`, `delayRepeatMin_8`, `delayRepeatMax_8`, `scriptId_8`) SELECT `entry`, `name`, `spellId_1`, `probability_1`, `castTarget_1`, `targetParam1_1`, `targetParam2_1`, `castFlags_1`, `delayInitialMin_1`, `delayInitialMax_1`, `delayRepeatMin_1`, `delayRepeatMax_1`, `scriptId_1`, `spellId_2`, `probability_2`, `castTarget_2`, `targetParam1_2`, `targetParam2_2`, `castFlags_2`, `delayInitialMin_2`, `delayInitialMax_2`, `delayRepeatMin_2`, `delayRepeatMax_2`, `scriptId_2`, `spellId_3`, `probability_3`, `castTarget_3`, `targetParam1_3`, `targetParam2_3`, `castFlags_3`, `delayInitialMin_3`, `delayInitialMax_3`, `delayRepeatMin_3`, `delayRepeatMax_3`, `scriptId_3`, `spellId_4`, `probability_4`, `castTarget_4`, `targetParam1_4`, `targetParam2_4`, `castFlags_4`, `delayInitialMin_4`, `delayInitialMax_4`, `delayRepeatMin_4`, `delayRepeatMax_4`, `scriptId_4`, `spellId_5`, `probability_5`, `castTarget_5`, `targetParam1_5`, `targetParam2_5`, `castFlags_5`, `delayInitialMin_5`, `delayInitialMax_5`, `delayRepeatMin_5`, `delayRepeatMax_5`, `scriptId_5`, `spellId_6`, `probability_6`, `castTarget_6`, `targetParam1_6`, `targetParam2_6`, `castFlags_6`, `delayInitialMin_6`, `delayInitialMax_6`, `delayRepeatMin_6`, `delayRepeatMax_6`, `scriptId_6`, `spellId_7`, `probability_7`, `castTarget_7`, `targetParam1_7`, `targetParam2_7`, `castFlags_7`, `delayInitialMin_7`, `delayInitialMax_7`, `delayRepeatMin_7`, `delayRepeatMax_7`, `scriptId_7`, `spellId_8`, `probability_8`, `castTarget_8`, `targetParam1_8`, `targetParam2_8`, `castFlags_8`, `delayInitialMin_8`, `delayInitialMax_8`, `delayRepeatMin_8`, `delayRepeatMax_8`, `scriptId_8` FROM `mcm_dead_creature_spells` WHERE `mcm_rule` LIKE 'gnomeregan\_%' AND `entry` <> 62290;
DELETE FROM `generic_scripts` WHERE `id` IN (SELECT `id` FROM `mcm_dead_generic_scripts` WHERE `mcm_rule` LIKE 'gnomeregan\_%');
INSERT IGNORE INTO `generic_scripts` (`id`, `delay`, `priority`, `command`, `datalong`, `datalong2`, `datalong3`, `datalong4`, `target_param1`, `target_param2`, `target_type`, `data_flags`, `dataint`, `dataint2`, `dataint3`, `dataint4`, `x`, `y`, `z`, `o`, `condition_id`, `comments`) SELECT `id`, `delay`, `priority`, `command`, `datalong`, `datalong2`, `datalong3`, `datalong4`, `target_param1`, `target_param2`, `target_type`, `data_flags`, `dataint`, `dataint2`, `dataint3`, `dataint4`, `x`, `y`, `z`, `o`, `condition_id`, `comments` FROM `mcm_dead_generic_scripts` WHERE `mcm_rule` LIKE 'gnomeregan\_%';
DELETE FROM `npc_gossip` WHERE `npc_guid` IN (SELECT `npc_guid` FROM `mcm_dead_npc_gossip` WHERE `mcm_rule` LIKE 'gnomeregan\_%');
INSERT IGNORE INTO `npc_gossip` (`npc_guid`, `textid`) SELECT `npc_guid`, `textid` FROM `mcm_dead_npc_gossip` WHERE `mcm_rule` LIKE 'gnomeregan\_%';
DELETE FROM `quest_start_scripts` WHERE `id` IN (SELECT `id` FROM `mcm_dead_quest_start_scripts` WHERE `mcm_rule` LIKE 'gnomeregan\_%');
INSERT IGNORE INTO `quest_start_scripts` (`id`, `delay`, `priority`, `command`, `datalong`, `datalong2`, `datalong3`, `datalong4`, `target_param1`, `target_param2`, `target_type`, `data_flags`, `dataint`, `dataint2`, `dataint3`, `dataint4`, `x`, `y`, `z`, `o`, `condition_id`, `comments`) SELECT `id`, `delay`, `priority`, `command`, `datalong`, `datalong2`, `datalong3`, `datalong4`, `target_param1`, `target_param2`, `target_type`, `data_flags`, `dataint`, `dataint2`, `dataint3`, `dataint4`, `x`, `y`, `z`, `o`, `condition_id`, `comments` FROM `mcm_dead_quest_start_scripts` WHERE `mcm_rule` LIKE 'gnomeregan\_%';
DELETE FROM `script_waypoint` WHERE `entry` IN (SELECT `entry` FROM `mcm_dead_script_waypoint` WHERE `mcm_rule` LIKE 'gnomeregan\_%');
INSERT IGNORE INTO `script_waypoint` (`entry`, `pointid`, `location_x`, `location_y`, `location_z`, `waittime`, `point_comment`) SELECT `entry`, `pointid`, `location_x`, `location_y`, `location_z`, `waittime`, `point_comment` FROM `mcm_dead_script_waypoint` WHERE `mcm_rule` LIKE 'gnomeregan\_%';
UPDATE `creature_template` SET `gossip_menu_id` = '799800' WHERE `entry` IN (7998);
UPDATE `creature_template` SET `ai_name` = 'EventAI' WHERE `entry` IN (6219, 6220, 6226, 6227, 6230, 6234);
UPDATE `creature_template` SET `script_name` = 'generic_spell_ai' WHERE `entry` IN (6233, 7361);
UPDATE `creature_template` SET `movement_type` = '2' WHERE `entry` IN (7361);
UPDATE `creature_template` SET `auras` = NULL WHERE `entry` IN (6219, 6220, 6329, 6392, 7266, 7915);
UPDATE `creature_template` SET `auras` = '8279' WHERE `entry` IN (7849);
UPDATE `creature_template` SET `spell_list_id` = '0' WHERE `entry` IN (6207, 6223, 6234, 7800);
UPDATE `creature` SET `id` = '6329' WHERE `guid` IN (30157, 30159, 30160, 30161, 30162, 30163, 30220, 30221, 30222, 30223, 30224, 30225, 30226, 30227, 30228, 30268, 30277, 30311, 30312, 30313, 30314, 30316, 30342, 30345, 30346, 30348, 30349, 30394, 30395, 30397, 30398, 30399, 31796, 31944, 31992, 31994, 31995, 31998, 31999, 33447, 33450, 33451, 33452, 33477, 33480);
UPDATE `creature` SET `id` = '6227' WHERE `guid` IN (30193, 30207, 30302, 30304, 30305, 30307, 30388, 30390);
UPDATE `creature` SET `id` = '6211' WHERE `guid` IN (30158, 30270, 30271, 30272, 30273, 30276, 30343, 30352, 31996, 32000, 33474, 33475, 33479);
UPDATE `creature` SET `id` = '6234' WHERE `guid` IN (30123, 30126, 30128, 30253, 30258, 30332, 30335, 30337, 30338, 31984, 31986, 31987, 31988, 33456, 33489, 33492);
UPDATE `creature` SET `id` = '6219' WHERE `guid` IN (30145, 30150, 30153, 30264, 30265);
UPDATE `creature` SET `id` = '6220' WHERE `guid` IN (30147, 30149, 30151, 30154, 30260, 30262);
UPDATE `creature` SET `id` = '6407' WHERE `guid` IN (30230, 30231, 30238);
UPDATE `creature` SET `id` = '6392' WHERE `guid` IN (30232, 30236);
UPDATE `creature` SET `id2` = '0' WHERE `guid` IN (30123, 30126, 30128, 30130, 30145, 30146, 30147, 30148, 30149, 30150, 30151, 30152, 30153, 30154, 30155, 30156, 30157, 30158, 30159, 30160, 30161, 30162, 30163, 30164, 30193, 30207, 30219, 30220, 30221, 30222, 30223, 30224, 30225, 30226, 30227, 30228, 30230, 30231, 30232, 30234, 30236, 30238, 30253, 30254, 30255, 30256, 30258, 30259, 30260, 30261, 30262, 30263, 30264, 30265, 30267, 30268, 30269, 30270, 30271, 30272, 30273, 30274, 30275, 30276, 30277, 30302, 30304, 30305, 30307, 30309, 30311, 30312, 30313, 30314, 30315, 30316, 30317, 30318, 30319, 30324, 30332, 30335, 30337, 30338, 30340, 30342, 30343, 30344, 30345, 30346, 30348, 30349, 30350, 30351, 30352, 30384, 30385, 30386, 30388, 30390, 30391, 30392, 30394, 30395, 30396, 30397, 30398, 30399, 30400, 31796, 31797, 31944, 31984, 31986, 31987, 31988, 31991, 31992, 31993, 31994, 31995, 31996, 31997, 31998, 31999, 32000, 33445, 33447, 33448, 33449, 33450, 33451, 33452, 33453, 33456, 33460, 33472, 33474, 33475, 33476, 33477, 33478, 33479, 33480, 33487, 33489, 33492, 33496);
UPDATE `creature` SET `id3` = '0' WHERE `guid` IN (30145, 30146, 30147, 30148, 30149, 30150, 30151, 30152, 30153, 30154, 30155, 30159, 30161, 30162, 30163, 30164, 30231, 30232, 30236, 30238, 30259, 30260, 30261, 30262, 30263, 30264, 30265, 30267, 30268, 30270, 30271, 30272, 30273, 30274, 30276, 30324, 30342, 30344, 30345, 30348, 30349, 30351, 30352, 31992, 31996, 31998, 31999, 33475, 33476, 33477, 33478, 33480);
UPDATE `creature` SET `position_x` = '-788.414' WHERE `guid` IN (30391);
UPDATE `creature` SET `position_x` = '-795.208' WHERE `guid` IN (30305);
UPDATE `creature` SET `position_x` = '-508.743' WHERE `guid` IN (30217);
UPDATE `creature` SET `position_x` = '-430.182' WHERE `guid` IN (30137);
UPDATE `creature` SET `position_x` = '-718.106' WHERE `guid` IN (30132, 590004);
UPDATE `creature` SET `position_y` = '420.179' WHERE `guid` IN (30391);
UPDATE `creature` SET `position_y` = '283.37' WHERE `guid` IN (30305);
UPDATE `creature` SET `position_y` = '36.3295' WHERE `guid` IN (30217);
UPDATE `creature` SET `position_y` = '42.5239' WHERE `guid` IN (30137);
UPDATE `creature` SET `position_y` = '565.242' WHERE `guid` IN (30132, 590004);
UPDATE `creature` SET `position_z` = '-272.578' WHERE `guid` IN (30391);
UPDATE `creature` SET `position_z` = '-156.485' WHERE `guid` IN (30217);
UPDATE `creature` SET `position_z` = '-208.719' WHERE `guid` IN (30137);
UPDATE `creature` SET `position_z` = '-289.116' WHERE `guid` IN (30132, 590004);
UPDATE `creature` SET `orientation` = '3.00892' WHERE `guid` IN (30391);
UPDATE `creature` SET `orientation` = '6.13951' WHERE `guid` IN (30305);
UPDATE `creature` SET `orientation` = '0.787366' WHERE `guid` IN (30217);
UPDATE `creature` SET `orientation` = '0.207327' WHERE `guid` IN (30137);
UPDATE `creature` SET `orientation` = '6.03311' WHERE `guid` IN (30132, 590004);
UPDATE `creature` SET `movement_type` = '1' WHERE `guid` IN (30131, 30336, 30339, 31981);
UPDATE `creature` SET `movement_type` = '0' WHERE `guid` IN (30133);
UPDATE `creature` SET `wander_distance` = '2' WHERE `guid` IN (30131, 30336, 30339, 31981);
UPDATE `creature` SET `wander_distance` = '0' WHERE `guid` IN (30133);
UPDATE `creature` SET `mana_percent` = '0' WHERE `guid` IN (30145, 30146, 30148, 30150, 30152, 30153, 30231, 30238, 30259, 30261, 30263, 30264, 30265, 30267, 30324);
UPDATE `creature_addon` SET `auras` = '10348' WHERE `guid` IN (30207, 30388);
UPDATE `creature_addon` SET `auras` = '13864' WHERE `guid` IN (30232, 30234, 30236, 30323);
UPDATE `broadcast_text` SET `emote_id1` = '0' WHERE `entry` IN (4134, 4206);
-- Of those, nothing starts these: Tortoise has no such rows.
DELETE FROM `generic_scripts` WHERE `id` IN (621201, 780001, 785001, 785004, 791501, 799801, 799802, 799803, 799804, 799805, 799806, 799807);

END IF;
END??
DELIMITER ;
CALL `mcm_gnomeregan_tortoise`();
DROP PROCEDURE `mcm_gnomeregan_tortoise`;
