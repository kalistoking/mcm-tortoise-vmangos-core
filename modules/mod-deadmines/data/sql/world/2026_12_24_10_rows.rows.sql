-- Rows of this module: what stands in for its C++ where the module's C++ switch is off (the installer applies
-- *.rows.sql only there). Idempotent.
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('99064601','990646','0','4','0','100','0','0','0','0','0','16777201','0','0','Mr. Smite (D6 rows) - Yell on Aggro');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('99064602','990646','0','2','14','100','4','65','33','0','0','16777202','0','0','Mr. Smite (D6 rows) - Stomp, Say and go for the axes at 66% HP');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('99064603','990646','0','2','10','100','4','32','0','0','0','16777203','0','0','Mr. Smite (D6 rows) - Stomp, Say and go for the hammer at 33% HP');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('99064604','990646','0','0','11','100','1','1500','4000','1500','4000','16777204','0','0','Mr. Smite (D6 rows) - Thrash with the axes');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('99064605','990646','0','0','7','100','1','9000','9000','11000','11000','16777205','0','0','Mr. Smite (D6 rows) - Smite Slam with the hammer');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('99064606','990646','0','7','0','100','0','0','0','0','0','16777206','0','0','Mr. Smite (D6 rows) - Evade: his sword back, phase 0');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('99064607','990646','0','11','0','100','1','0','0','0','0','16777206','0','0','Mr. Smite (D6 rows) - Spawned: his sword back, phase 0');
DELETE FROM `creature_ai_scripts` WHERE `id`='16777201';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('16777201','0','0','0','0','0','0','0','0','0','0','0','1149','0','0','0','0','0','0','0','0','Mr. Smite (D6 rows) - Say');
DELETE FROM `creature_ai_scripts` WHERE `id`='16777202';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('16777202','0','0','15','6432','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Mr. Smite (D6 rows) - Cast Smite Stomp'),
('16777202','0','1','0','0','0','0','0','0','0','0','0','1344','0','0','0','0','0','0','0','0','Mr. Smite (D6 rows) - Say'),
('16777202','0','2','14','6433','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Mr. Smite (D6 rows) - Remove Nimble Reflexes'),
('16777202','0','3','44','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Mr. Smite (D6 rows) - Phase 1: changing weapons'),
('16777202','0','4','39','16777201','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','0','Mr. Smite (D6 rows) - Start the weapon change');
DELETE FROM `creature_ai_scripts` WHERE `id`='16777203';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('16777203','0','0','15','6432','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Mr. Smite (D6 rows) - Cast Smite Stomp'),
('16777203','0','1','0','0','0','0','0','0','0','0','0','1345','0','0','0','0','0','0','0','0','Mr. Smite (D6 rows) - Say'),
('16777203','0','2','14','6433','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Mr. Smite (D6 rows) - Remove Nimble Reflexes'),
('16777203','0','3','44','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Mr. Smite (D6 rows) - Phase 1: changing weapons'),
('16777203','0','4','39','16777202','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','0','Mr. Smite (D6 rows) - Start the weapon change');
DELETE FROM `creature_ai_scripts` WHERE `id`='16777204';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('16777204','0','0','15','3391','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','Mr. Smite (D6 rows) - Cast Thrash');
DELETE FROM `creature_ai_scripts` WHERE `id`='16777205';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('16777205','0','0','15','6435','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','Mr. Smite (D6 rows) - Cast Smite Slam');
DELETE FROM `creature_ai_scripts` WHERE `id`='16777206';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('16777206','0','0','19','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Mr. Smite (D6 rows) - His own equipment again'),
('16777206','0','1','44','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Mr. Smite (D6 rows) - Phase 0'),
('16777206','0','2','28','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Mr. Smite (D6 rows) - Stand'),
('16777206','0','3','42','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Mr. Smite (D6 rows) - Melee on'),
('16777206','0','4','43','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Mr. Smite (D6 rows) - Combat movement on');
REPLACE INTO `creature_template` (`entry`,`patch`,`name`,`subname`,`level_min`,`level_max`,`faction`,`npc_flags`,`gossip_menu_id`,`display_id1`,`display_id2`,`display_id3`,`display_id4`,`display_scale1`,`display_scale2`,`display_scale3`,`display_scale4`,`display_probability1`,`display_probability2`,`display_probability3`,`display_probability4`,`display_total_probability`,`mount_display_id`,`speed_walk`,`speed_run`,`detection_range`,`call_for_help_range`,`leash_range`,`type`,`pet_family`,`rank`,`unit_class`,`xp_multiplier`,`health_multiplier`,`mana_multiplier`,`armor_multiplier`,`damage_multiplier`,`damage_variance`,`damage_school`,`base_attack_time`,`ranged_attack_time`,`holy_res`,`fire_res`,`nature_res`,`frost_res`,`shadow_res`,`arcane_res`,`trainer_type`,`trainer_spell`,`trainer_class`,`trainer_race`,`loot_id`,`pickpocket_loot_id`,`skinning_loot_id`,`gold_min`,`gold_max`,`spell_list_id`,`pet_spell_list_id`,`spawn_spell_id`,`totem_spell_id`,`auras`,`ai_name`,`movement_type`,`inhabit_type`,`civilian`,`racial_leader`,`equipment_id`,`trainer_id`,`vendor_id`,`mechanic_immune_mask`,`school_immune_mask`,`immunity_flags`,`static_flags1`,`static_flags2`,`flags_extra`,`script_name`,`unit_flags_residual`) VALUES
('990646','0','Mr. Smite (D6 rows)','The Ship\'s First Mate','20','20','17','0','0','2026','0','0','0','1.6200000047683716','0','0','0','1','0','0','0','1','0','1','1.1428600549697876','20','5','0','7','0','1','1','1','11.152892112731934','1','1.0364964008331299','3.870349168777466','0.12745113670825958','0','2000','2000','0','0','0','0','0','0','0','0','0','0','646','646','0','201','267','0','0','0','0','6433','EventAI','1','3','0','0','646','0','0','608908883','0','0','268435456','0','0','','0');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('26188','0','3704','-1','0','0','1','0','Door Lever: not there once Rhahk\'Zor is dead (slot 2 = 3)');
