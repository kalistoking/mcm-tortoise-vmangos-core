-- Rows of this module: what stands in for its C++ where the module's C++ switch is off (the installer applies
-- *.rows.sql only there). Idempotent.
REPLACE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(16000004,-1,229561,229561,0,0,0),
(16000011,-1,16000004,229604,0,0,0);
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1022001','10220','0','0','0','100','1','8000','8000','14000','14000','1022001','0','0','Halycon - Crowd Pummel');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1022002','10220','0','0','0','100','1','14000','14000','10000','10000','1022002','0','0','Halycon - Mighty Blow');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1022011','10220','0','6','0','100','0','0','0','0','0','1022011','0','0','Halycon - dead: her growl, Gizrul the Slavener');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1031601','10316','0','11','0','100','1','0','0','0','0','1031601','0','0','Blackhand Incarcerator - spawned: not to be attacked');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1031602','10316','0','7','0','100','0','0','0','0','0','1031602','0','0','Blackhand Incarcerator - evading: not to be attacked');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1031603','10316','229100','1','0','100','5','1000','1000','1000','1000','1031603','0','0','Blackhand Incarcerator - Encage Emberseer, while the altar has not freed him');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1031604','10316','209032','21','0','100','0','0','0','0','0','1031604','0','0','Blackhand Incarcerator - home while the altar fight runs: it failed');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1031611','10316','0','0','0','100','9','5000','40000','20000','40000','1031611','0','0','Blackhand Incarcerator - Encage at a random attacker without it');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1031612','10316','0','0','0','100','9','2000','12100','7900','14000','1031612','0','0','Blackhand Incarcerator - Strike');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1031613','10316','0','2','0','100','0','14','0','0','0','1031613','0','0','Blackhand Incarcerator - under 15 %: flees');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1031614','10316','229101','6','0','100','0','0','0','0','0','1031614','0','0','Blackhand Incarcerator - the last dead: Emberseer free');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1033911','10339','229421','6','0','100','0','0','0','0','0','1033911','0','0','Gyth - Gyth and Rend dead: the stadium done');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1033912','10339','10229417','7','0','100','0','0','0','0','0','1033912','0','0','Gyth - evading in the stadium: it fails');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1042911','10429','229421','6','0','100','0','0','0','0','0','1042911','0','0','Warchief Rend Blackhand - Gyth and Rend dead: the stadium done');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1042912','10429','10229422','7','0','100','0','0','0','0','0','1042912','0','0','Warchief Rend Blackhand - Gyth\'s, evading in the stadium: it fails');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1043001','10430','0','0','0','100','9','8000','12000','14000','20000','1043001','0','0','The Beast - Flamebreak');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1043002','10430','0','0','0','100','9','13000','13000','16000','18000','1043002','0','0','The Beast - Terrifying Roar');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1043003','10430','0','0','0','100','9','15000','20000','15000','20000','1043003','0','0','The Beast - Berserker Charge at an attacker but the first');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1043004','10430','0','0','0','100','9','10000','10000','10000','12000','1043004','0','0','The Beast - Fireball at an attacker but the first');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1043005','10430','0','0','0','100','9','8000','11000','14000','20000','1043005','0','0','The Beast - Fire Blast');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1043011','10430','0','27','0','100','1','15506','1','1000','1000','1043011','0','0','The Beast - his aura (15506) kept up');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1043012','10430','0','0','0','100','8','0','0','0','0','1043012','0','0','The Beast - his first Berserker Charge at his victim, retried until it casts (bst:121-127, timer 0)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1043013','10430','0','1','0','100','1','1000','1000','1000','1000','1043013','0','0','The Beast - his aura (15506) kept up out of combat too (bst:77-78 casts it before the victim check)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1043021','10430','0','8','0','100','1','8613','-1','0','0','1043021','0','0','The Beast - skinned (8613): "Finkle is Einhorn" on the skinner');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1043022','10430','0','8','0','100','1','8617','-1','0','0','1043022','0','0','The Beast - skinned (8617): "Finkle is Einhorn" on the skinner');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1043023','10430','0','8','0','100','1','8618','-1','0','0','1043023','0','0','The Beast - skinned (8618): "Finkle is Einhorn" on the skinner');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1043024','10430','0','8','0','100','1','10768','-1','0','0','1043024','0','0','The Beast - skinned (10768): "Finkle is Einhorn" on the skinner');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1044211','10442','10229419','6','0','100','0','0','0','0','0','1044211','0','0','Chromatic Whelp - the last of the last wave dead: Gyth\'s intro');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1044212','10442','10229417','6','0','5','0','0','0','0','0','1044212','0','0','Chromatic Whelp - dead in the stadium, one time in twenty: Nefarius taunts');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1044213','10442','10229417','6','0','5','0','0','0','0','0','1044213','0','0','Chromatic Whelp - dead in the stadium, one time in twenty: Rend taunts');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1044214','10442','10229417','7','0','100','0','0','0','0','0','1044214','0','0','Chromatic Whelp - evading in the stadium: it fails');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1044711','10447','10229419','6','0','100','0','0','0','0','0','1044711','0','0','Chromatic Dragonspawn - the last of the last wave dead: Gyth\'s intro');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1044712','10447','10229417','6','0','5','0','0','0','0','0','1044712','0','0','Chromatic Dragonspawn - dead in the stadium, one time in twenty: Nefarius taunts');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1044713','10447','10229417','6','0','5','0','0','0','0','0','1044713','0','0','Chromatic Dragonspawn - dead in the stadium, one time in twenty: Rend taunts');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1044714','10447','10229417','7','0','100','0','0','0','0','0','1044714','0','0','Chromatic Dragonspawn - evading in the stadium: it fails');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1060111','10601','0','6','0','100','0','0','0','0','0','1060111','0','0','Urok Enforcer - dead in Urok\'s challenge: the next ogre, the eighth Urok');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1060112','10601','0','1','0','100','1','0','0','10000','10000','1060112','0','0','Urok Enforcer - out of a fight: at the banner, or Destroy Spear at it');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1060114','10601','229534','29','0','100','1','9','2','0','0','1060114','0','0','Urok Enforcer - at the banner (point 2): Destroy Spear');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1060211','10602','0','6','0','100','0','0','0','0','0','1060211','0','0','Urok Ogre Magus - dead in Urok\'s challenge: the next ogre, the eighth Urok');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1060212','10602','0','1','0','100','1','0','0','10000','10000','1060212','0','0','Urok Ogre Magus - out of a fight: at the banner, or Destroy Spear at it');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1060214','10602','229534','29','0','100','1','9','2','0','0','1060214','0','0','Urok Ogre Magus - at the banner (point 2): Destroy Spear');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1060215','10602','0','1','0','100','0','600000','600000','0','0','1060211','1060215','0','Urok Ogre Magus - ten minutes out of a fight: counted as dead, then gone');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1074211','10742','10229419','6','0','100','0','0','0','0','0','1074211','0','0','Blackhand Dragon Handler - the last of the last wave dead: Gyth\'s intro');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1074212','10742','10229417','6','0','5','0','0','0','0','0','1074212','0','0','Blackhand Dragon Handler - dead in the stadium, one time in twenty: Nefarius taunts');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1074213','10742','10229417','6','0','5','0','0','0','0','0','1074213','0','0','Blackhand Dragon Handler - dead in the stadium, one time in twenty: Rend taunts');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1074214','10742','10229417','7','0','100','0','0','0','0','0','1074214','0','0','Blackhand Dragon Handler - evading in the stadium: it fails');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('919601','9196','0','0','0','100','1','15000','15000','14000','14000','919601','0','0','Highlord Omokk - War Stomp');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('919602','9196','0','0','0','100','1','10000','10000','10000','10000','919602','0','0','Highlord Omokk - Strike');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('919603','9196','0','0','0','100','1','14000','14000','18000','18000','919603','0','0','Highlord Omokk - Rend');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('919604','9196','0','0','0','100','1','2000','2000','25000','25000','919604','0','0','Highlord Omokk - Sunder Armor');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('919605','9196','0','0','0','100','1','18000','18000','12000','12000','919605','0','0','Highlord Omokk - Knock Away');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('919606','9196','0','0','0','100','1','24000','24000','18000','18000','919606','0','0','Highlord Omokk - Slow');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('923601','9236','0','0','0','100','1','2000','2000','45000','45000','923601','0','0','Shadow Hunter Vosh\'gajin - Curse of Blood');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('923602','9236','0','0','0','100','1','8000','8000','15000','15000','923602','0','0','Shadow Hunter Vosh\'gajin - Hex');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('923603','9236','0','0','0','100','1','14000','14000','7000','7000','923603','0','0','Shadow Hunter Vosh\'gajin - Cleave');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('923701','9237','0','0','0','100','137','8000','8000','6000','6000','923701','0','0','Warmaster Voone - Snap Kick (a failed cast is tried again on the next update, as the C++ re-arms on CAST_OK only)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('923702','9237','0','0','0','100','137','14000','14000','12000','12000','923702','0','0','Warmaster Voone - Cleave (a failed cast is tried again on the next update, as the C++ re-arms on CAST_OK only)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('923703','9237','0','0','0','100','137','20000','20000','14000','14000','923703','0','0','Warmaster Voone - Uppercut (a failed cast is tried again on the next update, as the C++ re-arms on CAST_OK only)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('923704','9237','0','0','0','100','137','12000','12000','10000','10000','923704','0','0','Warmaster Voone - Mortal Strike (a failed cast is tried again on the next update, as the C++ re-arms on CAST_OK only)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('923705','9237','0','0','0','100','137','32000','32000','16000','16000','923705','0','0','Warmaster Voone - Pummel (a failed cast is tried again on the next update, as the C++ re-arms on CAST_OK only)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('923711','9237','229000','0','0','100','9','10000','30000','5000','15000','923711','0','0','Warmaster Voone - Throw Axe while he holds an axe');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('923712','9237','0','36','6','100','1','16075','0','0','0','923712','0','0','Warmaster Voone - the first axe thrown: one hand empty');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('923713','9237','0','36','5','100','1','16075','0','0','0','923713','0','0','Warmaster Voone - the second axe thrown: unarmed');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('923714','9237','0','7','0','100','0','0','0','0','0','923714','0','0','Warmaster Voone - evading: his axes back');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('925911','9259','229406','11','0','5','1','1','0','0','0','925911','0','0','Firebrand Grunt - one of three, one time in twenty: Bannok Grimaxe, once an instance');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('956801','9568','0','0','0','100','1','20000','20000','20000','20000','956801','0','0','Overlord Wyrmthalak - Blast Wave');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('956802','9568','0','0','0','100','1','2000','2000','10000','10000','956802','0','0','Overlord Wyrmthalak - Shout');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('956803','9568','0','0','0','100','1','6000','6000','7000','7000','956803','0','0','Overlord Wyrmthalak - Cleave');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('956804','9568','0','0','0','100','1','12000','12000','14000','14000','956804','0','0','Overlord Wyrmthalak - Knock Away');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('956811','9568','0','2','0','100','0','50','0','0','0','956811','0','0','Overlord Wyrmthalak - under half health: a warlord and a berserker');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('973601','9736','0','0','0','100','129','1000','1000','1750','1750','973601','0','0','Quartermaster Zigris - Shoot at 1 s, then every 1.75 s, counted on every update (PRECISE), as the C++ timer');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('973602','9736','0','0','0','100','129','16000','16000','14000','14000','973602','0','0','Quartermaster Zigris - Stun Bomb at 16 s, then every 14 s, counted on every update (PRECISE), as the C++ timer');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('981601','9816','0','11','0','100','1','0','0','0','0','981601','0','0','Pyroguard Emberseer - spawned: caged');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('981602','9816','0','7','0','100','0','0','0','0','0','981602','0','0','Pyroguard Emberseer - evading: caged');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('981603','9816','0','4','0','100','0','0','0','0','0','981603','0','0','Pyroguard Emberseer - aggro: his encounter in progress');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('981604','9816','0','6','0','100','0','0','0','0','0','981604','0','0','Pyroguard Emberseer - dead: his encounter done, the way on open, his runes out');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('981605','9816','0','21','0','100','0','0','0','0','0','981605','0','0','Pyroguard Emberseer - home: caged, the encounter failed, the incarcerators back');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('981611','9816','0','0','0','100','137','6000','6000','6000','6000','981611','0','0','Pyroguard Emberseer - Fire Nova (a failed cast is tried again on the next update, as the C++ re-arms on CAST_OK only)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('981612','9816','0','0','0','100','137','3000','3000','14000','14000','981612','0','0','Pyroguard Emberseer - Flame Buffet (a failed cast is tried again on the next update, as the C++ re-arms on CAST_OK only)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('981613','9816','0','0','0','100','137','14000','14000','15000','15000','981613','0','0','Pyroguard Emberseer - Pyroblast at a random attacker (a failed cast is tried again on the next update, as the C++ re-arms on CAST_OK only)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('981801','9818','0','0','2','100','15','0','0','15000','15000','981801','981805','0','Blackhand Summoner - a Dreadweaver or a Veteran');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('981802','9818','0','0','2','100','13','7000','7000','6000','6000','981802','0','0','Blackhand Summoner - Fireball');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('981803','9818','229010','0','2','100','13','10000','10000','6000','6000','981803','0','0','Blackhand Summoner - Frost Nova with his victim within 10 yd');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('981804','9818','0','0','1','100','133','0','0','100','100','981804','0','0','Blackhand Summoner - a cast over: phase 0, his timers run again (tra UpdateAI returns while he casts)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('981811','9818','0','6','0','100','0','0','0','0','0','981811','0','0','Blackhand Summoner - dead: his room counts it, the rooms checked');
DELETE FROM `creature_ai_events` WHERE `id`='981901';
DELETE FROM `creature_ai_events` WHERE `id`='981902';
DELETE FROM `creature_ai_events` WHERE `id`='981903';
DELETE FROM `creature_ai_events` WHERE `id`='981904';
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('981911','9819','0','6','0','100','0','0','0','0','0','981911','0','0','Blackhand Veteran - dead: his room counts it, the rooms checked');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('981921','9819','0','4','0','100','0','0','0','0','0','981921','0','0','Blackhand Veteran - aggro: Shield Charge at his victim');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('981922','9819','0','0','0','100','9','8000','14000','8000','14000','981922','0','0','Blackhand Veteran - Shield Charge at a random attacker');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('981923','9819','0','13','0','25','9','10000','10000','0','0','981923','0','0','Blackhand Veteran - Shield Bash his casting victim, one time in four');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('981924','9819','0','0','0','100','9','5000','5000','6000','6000','981924','0','0','Blackhand Veteran - Strike at a random attacker');
DELETE FROM `creature_ai_scripts` WHERE `id`='1022001';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1022001','0','0','15','10887','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','Halycon - Crowd Pummel');
DELETE FROM `creature_ai_scripts` WHERE `id`='1022002';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1022002','0','0','15','14099','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','Halycon - Mighty Blow');
DELETE FROM `creature_ai_scripts` WHERE `id`='1022011';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1022011','0','0','0','2','0','0','0','0','0','0','0','5548','0','0','0','0','0','0','0','0','Halycon - "%s lets loose a guttural growl..."'),
('1022011','0','1','10','10268','0','0','0','0','0','0','0','0','2290001','-1','7','-167.5800018310547','-382.4100036621094','64.4010009765625','1.562999963760376','0','Halycon - Gizrul the Slavener');
DELETE FROM `creature_ai_scripts` WHERE `id`='1031601';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1031601','0','0','4','46','768','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Blackhand Incarcerator - not to be attacked');
DELETE FROM `creature_ai_scripts` WHERE `id`='1031602';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1031602','0','0','4','46','768','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Blackhand Incarcerator - not to be attacked');
DELETE FROM `creature_ai_scripts` WHERE `id`='1031603';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1031603','0','0','15','15281','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Blackhand Incarcerator - Encage Emberseer');
DELETE FROM `creature_ai_scripts` WHERE `id`='1031604';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1031604','0','2','68','2290007','2','10316','60','0','0','0','0','0','0','0','0','0','0','0','0','0','Blackhand Incarcerator - the dead incarcerators back'),
('1031604','0','1','68','2290079','2','9816','60','0','0','0','0','0','0','0','0','0','0','0','0','0','Blackhand Incarcerator - Emberseer caged again'),
('1031604','0','0','37','1','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Pyroguard Emberseer - his encounter 2'),
('1031604','0','3','68','2290096','2','10316','60','0','0','0','0','119','0','0','0','0','0','0','0','0','Blackhand Incarcerator - the ones still fighting home too');
DELETE FROM `creature_ai_scripts` WHERE `id`='1031611';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1031611','0','0','15','16045','32','0','0','0','0','4','24','0','0','0','0','0','0','0','0','0','Blackhand Incarcerator - Encage at a random attacker without it');
DELETE FROM `creature_ai_scripts` WHERE `id`='1031612';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1031612','0','0','15','15580','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Blackhand Incarcerator - Strike');
DELETE FROM `creature_ai_scripts` WHERE `id`='1031613';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1031613','0','0','47','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Blackhand Incarcerator - flees');
DELETE FROM `creature_ai_scripts` WHERE `id`='1031614';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1031614','0','0','68','2290006','2','9816','60','0','0','0','0','0','0','0','0','0','0','0','0','0','Blackhand Incarcerator - Emberseer liberated');
DELETE FROM `creature_ai_scripts` WHERE `id`='1033901';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1033901','0','0','15','16337','2','0','0','41877','0','11','2','0','0','0','0','0','0','0','0','0','Lord Victor Nefarius - Chromatic Chaos on Gyth'),
('1033901','0','1','0','0','0','0','0','41877','0','11','2','5726','0','0','0','0','0','0','0','0','Lord Victor Nefarius - says 5726');
DELETE FROM `creature_ai_scripts` WHERE `id`='1033911';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1033911','0','0','39','2290046','0','0','0','41877','0','11','2','100','0','0','0','0','0','0','0','0','The stadium - done');
DELETE FROM `creature_ai_scripts` WHERE `id`='1033912';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1033912','0','0','39','2290047','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','0','The stadium - failed');
DELETE FROM `creature_ai_scripts` WHERE `id`='1042911';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1042911','0','0','39','2290046','0','0','0','41877','0','11','2','100','0','0','0','0','0','0','0','0','The stadium - done');
DELETE FROM `creature_ai_scripts` WHERE `id`='1042912';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1042912','0','0','39','2290047','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','0','The stadium - failed'),
('1042912','0','1','18','2000','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Warchief Rend Blackhand - Gyth\'s, gone in 2 s: 2290047\'s delay-1 steps still find him as their source (the C++ FAIL takes Nefarius, Rend and Gyth)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1043001';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1043001','0','0','15','16785','0','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','The Beast - Flamebreak');
DELETE FROM `creature_ai_scripts` WHERE `id`='1043002';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1043002','0','0','15','14100','0','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','The Beast - Terrifying Roar');
DELETE FROM `creature_ai_scripts` WHERE `id`='1043003';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1043003','0','0','15','16636','0','0','0','0','0','5','24','0','0','0','0','0','0','0','0','0','The Beast - Berserker Charge at an attacker but the first');
DELETE FROM `creature_ai_scripts` WHERE `id`='1043004';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1043004','0','0','15','16788','0','0','0','0','0','5','24','0','0','0','0','0','0','0','0','0','The Beast - Fireball at an attacker but the first');
DELETE FROM `creature_ai_scripts` WHERE `id`='1043005';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1043005','0','0','15','14144','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','The Beast - Fire Blast');
DELETE FROM `creature_ai_scripts` WHERE `id`='1043011';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1043011','0','0','15','15506','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','The Beast - his aura');
DELETE FROM `creature_ai_scripts` WHERE `id`='1043012';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1043012','0','0','15','16636','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','The Beast - Berserker Charge at his victim');
DELETE FROM `creature_ai_scripts` WHERE `id`='1043013';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1043013','0','0','15','15506','34','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','The Beast - his aura, if missing (TRIGGERED | AURA_NOT_PRESENT)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1043021';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1043021','0','0','15','16710','2','0','0','0','0','0','6','0','0','0','0','0','0','0','0','0','The Beast - the skinner casts Finkle is Einhorn on himself');
DELETE FROM `creature_ai_scripts` WHERE `id`='1043022';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1043022','0','0','15','16710','2','0','0','0','0','0','6','0','0','0','0','0','0','0','0','0','The Beast - the skinner casts Finkle is Einhorn on himself');
DELETE FROM `creature_ai_scripts` WHERE `id`='1043023';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1043023','0','0','15','16710','2','0','0','0','0','0','6','0','0','0','0','0','0','0','0','0','The Beast - the skinner casts Finkle is Einhorn on himself');
DELETE FROM `creature_ai_scripts` WHERE `id`='1043024';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1043024','0','0','15','16710','2','0','0','0','0','0','6','0','0','0','0','0','0','0','0','0','The Beast - the skinner casts Finkle is Einhorn on himself');
DELETE FROM `creature_ai_scripts` WHERE `id`='1044211';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1044211','0','0','39','2290045','0','0','0','41877','0','11','2','100','0','0','0','0','0','0','0','0','The stadium - Gyth\'s intro');
DELETE FROM `creature_ai_scripts` WHERE `id`='1044212';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1044212','0','0','39','2290062','2290063','0','0','0','0','0','0','50','50','0','0','0','0','0','0','0','Lord Victor Nefarius - one of eight taunts');
DELETE FROM `creature_ai_scripts` WHERE `id`='1044213';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1044213','0','0','0','1','0','0','0','41809','0','11','2','5672','5678','5673','5674','0','0','0','0','0','Warchief Rend Blackhand - a taunt');
DELETE FROM `creature_ai_scripts` WHERE `id`='1044214';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1044214','0','0','39','2290047','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','0','The stadium - failed');
DELETE FROM `creature_ai_scripts` WHERE `id`='1044711';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1044711','0','0','39','2290045','0','0','0','41877','0','11','2','100','0','0','0','0','0','0','0','0','The stadium - Gyth\'s intro');
DELETE FROM `creature_ai_scripts` WHERE `id`='1044712';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1044712','0','0','39','2290062','2290063','0','0','0','0','0','0','50','50','0','0','0','0','0','0','0','Lord Victor Nefarius - one of eight taunts');
DELETE FROM `creature_ai_scripts` WHERE `id`='1044713';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1044713','0','0','0','1','0','0','0','41809','0','11','2','5672','5678','5673','5674','0','0','0','0','0','Warchief Rend Blackhand - a taunt');
DELETE FROM `creature_ai_scripts` WHERE `id`='1044714';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1044714','0','0','39','2290047','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','0','The stadium - failed');
DELETE FROM `creature_ai_scripts` WHERE `id`='1060111';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1060111','0','0','114','0','1','1','0','0','0','132','22','0','0','0','0','0','0','0','0','229601','Urok\'s challenge - one more dead (banner data 0 + 1)'),
('1060111','0','1','39','2290067','2290068','0','0','0','0','132','22','50','50','0','0','0','0','0','0','229537','Urok\'s challenge - 1 dead: an ogre at circle 1'),
('1060111','0','2','39','2290073','2290074','0','0','0','0','132','22','50','50','0','0','0','0','0','0','229538','Urok\'s challenge - 2 dead: an ogre at circle 4'),
('1060111','0','3','39','2290075','2290076','0','0','0','0','132','22','50','50','0','0','0','0','0','0','229539','Urok\'s challenge - 3 dead: an ogre at circle 5'),
('1060111','0','4','39','2290067','2290068','0','0','0','0','132','22','50','50','0','0','0','0','0','0','229540','Urok\'s challenge - 4 dead: an ogre at circle 1'),
('1060111','0','5','39','2290069','2290070','0','0','0','0','132','22','50','50','0','0','0','0','0','0','229541','Urok\'s challenge - 5 dead: an ogre at circle 2'),
('1060111','0','6','39','2290071','2290072','0','0','0','0','132','22','50','50','0','0','0','0','0','0','229542','Urok\'s challenge - 6 dead: an ogre at circle 3'),
('1060111','0','7','39','2290075','2290076','0','0','0','0','132','22','50','50','0','0','0','0','0','0','229543','Urok\'s challenge - 7 dead: an ogre at circle 5'),
('1060111','0','8','39','2290078','0','0','0','0','0','132','22','100','0','0','0','0','0','0','0','229544','Urok\'s challenge - 8 dead: Urok Doomhowl');
DELETE FROM `creature_ai_scripts` WHERE `id`='1060112';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1060112','0','0','39','2290089','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','229534','Urok Enforcer - a banner within 1.5 yd: Destroy Spear'),
('1060112','0','1','39','2290090','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','229602','Urok Enforcer - a banner within 50 yd: at it');
DELETE FROM `creature_ai_scripts` WHERE `id`='1060114';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1060114','0','0','15','16557','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Urok Enforcer - Destroy Spear'),
('1060114','0','1','115','1060112','11000','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Urok Enforcer - the next try in 11 s');
DELETE FROM `creature_ai_scripts` WHERE `id`='1060211';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1060211','0','0','114','0','1','1','0','0','0','132','22','0','0','0','0','0','0','0','0','229601','Urok\'s challenge - one more dead (banner data 0 + 1)'),
('1060211','0','1','39','2290067','2290068','0','0','0','0','132','22','50','50','0','0','0','0','0','0','229537','Urok\'s challenge - 1 dead: an ogre at circle 1'),
('1060211','0','2','39','2290073','2290074','0','0','0','0','132','22','50','50','0','0','0','0','0','0','229538','Urok\'s challenge - 2 dead: an ogre at circle 4'),
('1060211','0','3','39','2290075','2290076','0','0','0','0','132','22','50','50','0','0','0','0','0','0','229539','Urok\'s challenge - 3 dead: an ogre at circle 5'),
('1060211','0','4','39','2290067','2290068','0','0','0','0','132','22','50','50','0','0','0','0','0','0','229540','Urok\'s challenge - 4 dead: an ogre at circle 1'),
('1060211','0','5','39','2290069','2290070','0','0','0','0','132','22','50','50','0','0','0','0','0','0','229541','Urok\'s challenge - 5 dead: an ogre at circle 2'),
('1060211','0','6','39','2290071','2290072','0','0','0','0','132','22','50','50','0','0','0','0','0','0','229542','Urok\'s challenge - 6 dead: an ogre at circle 3'),
('1060211','0','7','39','2290075','2290076','0','0','0','0','132','22','50','50','0','0','0','0','0','0','229543','Urok\'s challenge - 7 dead: an ogre at circle 5'),
('1060211','0','8','39','2290078','0','0','0','0','0','132','22','100','0','0','0','0','0','0','0','229544','Urok\'s challenge - 8 dead: Urok Doomhowl');
DELETE FROM `creature_ai_scripts` WHERE `id`='1060212';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1060212','0','0','39','2290091','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','229534','Urok Ogre Magus - a banner within 1.5 yd: Destroy Spear'),
('1060212','0','1','39','2290092','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','229602','Urok Ogre Magus - a banner within 50 yd: at it');
DELETE FROM `creature_ai_scripts` WHERE `id`='1060214';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1060214','0','0','15','16557','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Urok Ogre Magus - Destroy Spear'),
('1060214','0','1','115','1060212','11000','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Urok Ogre Magus - the next try in 11 s');
DELETE FROM `creature_ai_scripts` WHERE `id`='1060215';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1060215','0','0','18','1000','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Urok Ogre Magus - gone in 1 s');
DELETE FROM `creature_ai_scripts` WHERE `id`='1074211';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1074211','0','0','39','2290045','0','0','0','41877','0','11','2','100','0','0','0','0','0','0','0','0','The stadium - Gyth\'s intro');
DELETE FROM `creature_ai_scripts` WHERE `id`='1074212';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1074212','0','0','39','2290062','2290063','0','0','0','0','0','0','50','50','0','0','0','0','0','0','0','Lord Victor Nefarius - one of eight taunts');
DELETE FROM `creature_ai_scripts` WHERE `id`='1074213';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1074213','0','0','0','1','0','0','0','41809','0','11','2','5672','5678','5673','5674','0','0','0','0','0','Warchief Rend Blackhand - a taunt');
DELETE FROM `creature_ai_scripts` WHERE `id`='1074214';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1074214','0','0','39','2290047','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','0','The stadium - failed');
DELETE FROM `creature_ai_scripts` WHERE `id`='919601';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('919601','0','0','15','24375','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Highlord Omokk - War Stomp');
DELETE FROM `creature_ai_scripts` WHERE `id`='919602';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('919602','0','0','15','18368','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','Highlord Omokk - Strike');
DELETE FROM `creature_ai_scripts` WHERE `id`='919603';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('919603','0','0','15','18106','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','Highlord Omokk - Rend');
DELETE FROM `creature_ai_scripts` WHERE `id`='919604';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('919604','0','0','15','24317','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','Highlord Omokk - Sunder Armor');
DELETE FROM `creature_ai_scripts` WHERE `id`='919605';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('919605','0','0','15','20686','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Highlord Omokk - Knock Away');
DELETE FROM `creature_ai_scripts` WHERE `id`='919606';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('919606','0','0','15','22356','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Highlord Omokk - Slow');
DELETE FROM `creature_ai_scripts` WHERE `id`='923601';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('923601','0','0','15','24673','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Shadow Hunter Vosh\'gajin - Curse of Blood');
DELETE FROM `creature_ai_scripts` WHERE `id`='923602';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('923602','0','0','15','16708','0','0','0','0','0','4','16','0','0','0','0','0','0','0','0','0','Shadow Hunter Vosh\'gajin - Hex');
DELETE FROM `creature_ai_scripts` WHERE `id`='923603';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('923603','0','0','15','20691','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','Shadow Hunter Vosh\'gajin - Cleave');
DELETE FROM `creature_ai_scripts` WHERE `id`='923701';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('923701','0','0','15','15618','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Warmaster Voone - Snap Kick (a failed cast aborts: the event is tried again)');
DELETE FROM `creature_ai_scripts` WHERE `id`='923702';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('923702','0','0','15','15284','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Warmaster Voone - Cleave (a failed cast aborts: the event is tried again)');
DELETE FROM `creature_ai_scripts` WHERE `id`='923703';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('923703','0','0','15','10966','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Warmaster Voone - Uppercut (a failed cast aborts: the event is tried again)');
DELETE FROM `creature_ai_scripts` WHERE `id`='923704';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('923704','0','0','15','15708','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Warmaster Voone - Mortal Strike (a failed cast aborts: the event is tried again)');
DELETE FROM `creature_ai_scripts` WHERE `id`='923705';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('923705','0','0','15','15615','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Warmaster Voone - Pummel (a failed cast aborts: the event is tried again)');
DELETE FROM `creature_ai_scripts` WHERE `id`='923711';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('923711','0','0','15','16075','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Warmaster Voone - Throw Axe while he holds an axe');
DELETE FROM `creature_ai_scripts` WHERE `id`='923712';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('923712','0','0','19','0','0','0','0','0','0','0','0','12348','0','-1','0','0','0','0','0','0','Warmaster Voone - the main hand axe, the off hand empty'),
('923712','0','1','39','2290097','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','0','Warmaster Voone - phase 1 after this hit pass (a direct SET_PHASE let 923713 fire on the same throw)');
DELETE FROM `creature_ai_scripts` WHERE `id`='923713';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('923713','0','0','19','0','0','0','0','0','0','0','0','0','0','-1','0','0','0','0','0','0','Warmaster Voone - both hands empty'),
('923713','0','1','15','16076','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Warmaster Voone - Unarmed'),
('923713','0','2','44','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Warmaster Voone - phase 2');
DELETE FROM `creature_ai_scripts` WHERE `id`='923714';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('923714','0','0','19','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Warmaster Voone - his own equipment'),
('923714','0','1','44','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Warmaster Voone - phase 0 again, no axe thrown');
DELETE FROM `creature_ai_scripts` WHERE `id`='925911';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('925911','0','0','37','7','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Firebrand Grunt - the rows drive the instance? (7 = 1)'),
('925911','0','1','32','818013','0','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Firebrand Grunt - the C++ instance answers: nothing'),
('925911','0','2','37','8','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Firebrand Grunt - Bannok rolled (8 = 1)'),
('925911','0','3','27','9596','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Firebrand Grunt - Bannok Grimaxe');
DELETE FROM `creature_ai_scripts` WHERE `id`='956801';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('956801','0','0','15','11130','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Overlord Wyrmthalak - Blast Wave');
DELETE FROM `creature_ai_scripts` WHERE `id`='956802';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('956802','0','0','15','23511','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Overlord Wyrmthalak - Shout');
DELETE FROM `creature_ai_scripts` WHERE `id`='956803';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('956803','0','0','15','20691','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','Overlord Wyrmthalak - Cleave');
DELETE FROM `creature_ai_scripts` WHERE `id`='956804';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('956804','0','0','15','20686','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Overlord Wyrmthalak - Knock Away');
DELETE FROM `creature_ai_scripts` WHERE `id`='956811';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('956811','0','0','10','9216','10000','0','0','0','0','0','0','0','0','4','4','-39.35538101196289','-513.4564819335938','88.4720458984375','4.679872035980225','0','Overlord Wyrmthalak - a Spirestone Warlord'),
('956811','0','1','10','9268','10000','0','0','0','0','0','0','0','0','4','4','-49.87588119506836','-511.8969421386719','88.19515991210938','4.613113880157471','0','Overlord Wyrmthalak - a Smolderthorn Berserker');
DELETE FROM `creature_ai_scripts` WHERE `id`='973601';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('973601','0','0','15','16496','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','Quartermaster Zigris - Shoot');
DELETE FROM `creature_ai_scripts` WHERE `id`='973602';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('973602','0','0','15','16497','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Quartermaster Zigris - Stun Bomb');
DELETE FROM `creature_ai_scripts` WHERE `id`='981601';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('981601','0','0','4','46','33555200','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Pyroguard Emberseer - not to be attacked'),
('981601','0','1','15','15282','32','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Pyroguard Emberseer - his cage');
DELETE FROM `creature_ai_scripts` WHERE `id`='981602';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('981602','0','0','4','46','33555200','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Pyroguard Emberseer - not to be attacked');
DELETE FROM `creature_ai_scripts` WHERE `id`='981603';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('981603','0','0','37','1','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Pyroguard Emberseer - his encounter 1');
DELETE FROM `creature_ai_scripts` WHERE `id`='981604';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('981604','0','0','37','1','3','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Pyroguard Emberseer - his encounter 3'),
('981604','0','1','80','0','0','0','0','261637','0','14','0','0','0','0','0','0','0','0','0','0','Emberseer Out - open'),
('981604','0','2','68','2290008','0','175187','100','0','0','0','0','0','0','0','0','0','0','0','0','0','Pyroguard Emberseer - rune 175187 out'),
('981604','0','3','68','2290008','0','175267','100','0','0','0','0','0','0','0','0','0','0','0','0','0','Pyroguard Emberseer - rune 175267 out'),
('981604','0','4','68','2290008','0','175268','100','0','0','0','0','0','0','0','0','0','0','0','0','0','Pyroguard Emberseer - rune 175268 out'),
('981604','0','5','68','2290008','0','175269','100','0','0','0','0','0','0','0','0','0','0','0','0','0','Pyroguard Emberseer - rune 175269 out'),
('981604','0','6','68','2290008','0','175270','100','0','0','0','0','0','0','0','0','0','0','0','0','0','Pyroguard Emberseer - rune 175270 out'),
('981604','0','7','68','2290008','0','175271','100','0','0','0','0','0','0','0','0','0','0','0','0','0','Pyroguard Emberseer - rune 175271 out'),
('981604','0','8','68','2290008','0','175272','100','0','0','0','0','0','0','0','0','0','0','0','0','0','Pyroguard Emberseer - rune 175272 out');
DELETE FROM `creature_ai_scripts` WHERE `id`='981605';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('981605','0','0','15','15282','32','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Pyroguard Emberseer - his cage'),
('981605','0','1','37','1','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Pyroguard Emberseer - his encounter 2'),
('981605','0','2','68','2290007','2','10316','60','0','0','0','0','0','0','0','0','0','0','0','0','0','Pyroguard Emberseer - the dead incarcerators back');
DELETE FROM `creature_ai_scripts` WHERE `id`='981611';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('981611','0','0','15','23462','0','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','Pyroguard Emberseer - Fire Nova (a failed cast aborts: the event is tried again)');
DELETE FROM `creature_ai_scripts` WHERE `id`='981612';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('981612','0','0','15','23341','0','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','Pyroguard Emberseer - Flame Buffet (a failed cast aborts: the event is tried again)');
DELETE FROM `creature_ai_scripts` WHERE `id`='981613';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('981613','0','0','15','20228','0','0','0','0','0','4','24','0','0','0','0','0','0','0','0','0','Pyroguard Emberseer - Pyroblast at a random attacker (a failed cast aborts: the event is tried again)');
DELETE FROM `creature_ai_scripts` WHERE `id`='981801';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('981801','0','2','44','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Blackhand Summoner - phase 1: his timers stop while he casts'),
('981801','0','1','0','2','0','0','0','0','0','0','0','229101','0','0','0','0','0','0','0','0','Blackhand Summoner - "%s begins to summon in a Blackhand Dreadweaver!"'),
('981801','0','0','15','15794','0','0','0','0','0','4','24','0','0','0','0','0','0','0','0','0','Blackhand Summoner - Summon Blackhand Dreadweaver');
DELETE FROM `creature_ai_scripts` WHERE `id`='981802';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('981802','0','1','44','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Blackhand Summoner - phase 1: his timers stop while he casts'),
('981802','0','0','15','12466','0','0','0','0','0','4','24','0','0','0','0','0','0','0','0','0','Blackhand Summoner - Fireball');
DELETE FROM `creature_ai_scripts` WHERE `id`='981803';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('981803','0','0','15','15532','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Blackhand Summoner - Frost Nova with his victim within 10 yd');
DELETE FROM `creature_ai_scripts` WHERE `id`='981804';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('981804','0','0','44','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Blackhand Summoner - phase 0');
DELETE FROM `creature_ai_scripts` WHERE `id`='981805';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('981805','0','2','44','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Blackhand Summoner - phase 1: his timers stop while he casts'),
('981805','0','1','0','2','0','0','0','0','0','0','0','229102','0','0','0','0','0','0','0','0','Blackhand Summoner - "%s begins to summon in a Blackhand Veteran!"'),
('981805','0','0','15','15792','0','0','0','0','0','4','24','0','0','0','0','0','0','0','0','0','Blackhand Summoner - Summon Blackhand Veteran');
DELETE FROM `creature_ai_scripts` WHERE `id`='981811';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('981811','0','0','37','21','1','1','0','0','0','0','0','0','0','0','0','0','0','0','0','229510','Blackhand Summoner - one of Room 7 dead (21 + 1)'),
('981811','0','1','37','22','1','1','0','0','0','0','0','0','0','0','0','0','0','0','0','229511','Blackhand Summoner - one of Room 3 dead (22 + 1)'),
('981811','0','2','37','23','1','1','0','0','0','0','0','0','0','0','0','0','0','0','0','229512','Blackhand Summoner - one of Room 6 dead (23 + 1)'),
('981811','0','3','37','24','1','1','0','0','0','0','0','0','0','0','0','0','0','0','0','229513','Blackhand Summoner - one of Room 1 dead (24 + 1)'),
('981811','0','4','37','25','1','1','0','0','0','0','0','0','0','0','0','0','0','0','0','229514','Blackhand Summoner - one of Room 5 dead (25 + 1)'),
('981811','0','5','37','26','1','1','0','0','0','0','0','0','0','0','0','0','0','0','0','229515','Blackhand Summoner - one of Room 2 dead (26 + 1)'),
('981811','0','6','37','27','1','1','0','0','0','0','0','0','0','0','0','0','0','0','0','229516','Blackhand Summoner - one of Room 4 dead (27 + 1)'),
('981811','0','7','39','2290080','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','822002','Blackhand Summoner - the event started: the rooms');
DELETE FROM `creature_ai_scripts` WHERE `id`='981901';
DELETE FROM `creature_ai_scripts` WHERE `id`='981902';
DELETE FROM `creature_ai_scripts` WHERE `id`='981903';
DELETE FROM `creature_ai_scripts` WHERE `id`='981904';
DELETE FROM `creature_ai_scripts` WHERE `id`='981911';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('981911','0','0','37','21','1','1','0','0','0','0','0','0','0','0','0','0','0','0','0','229510','Blackhand Veteran - one of Room 7 dead (21 + 1)'),
('981911','0','1','37','22','1','1','0','0','0','0','0','0','0','0','0','0','0','0','0','229511','Blackhand Veteran - one of Room 3 dead (22 + 1)'),
('981911','0','2','37','23','1','1','0','0','0','0','0','0','0','0','0','0','0','0','0','229512','Blackhand Veteran - one of Room 6 dead (23 + 1)'),
('981911','0','3','37','24','1','1','0','0','0','0','0','0','0','0','0','0','0','0','0','229513','Blackhand Veteran - one of Room 1 dead (24 + 1)'),
('981911','0','4','37','25','1','1','0','0','0','0','0','0','0','0','0','0','0','0','0','229514','Blackhand Veteran - one of Room 5 dead (25 + 1)'),
('981911','0','5','37','26','1','1','0','0','0','0','0','0','0','0','0','0','0','0','0','229515','Blackhand Veteran - one of Room 2 dead (26 + 1)'),
('981911','0','6','37','27','1','1','0','0','0','0','0','0','0','0','0','0','0','0','0','229516','Blackhand Veteran - one of Room 4 dead (27 + 1)'),
('981911','0','7','39','2290080','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','822002','Blackhand Veteran - the event started: the rooms');
DELETE FROM `creature_ai_scripts` WHERE `id`='981921';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('981921','0','0','15','15749','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Blackhand Veteran - Shield Charge at his victim');
DELETE FROM `creature_ai_scripts` WHERE `id`='981922';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('981922','0','0','15','15749','0','0','0','0','0','4','24','0','0','0','0','0','0','0','0','0','Blackhand Veteran - Shield Charge at a random attacker');
DELETE FROM `creature_ai_scripts` WHERE `id`='981923';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('981923','0','0','15','11972','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Blackhand Veteran - Shield Bash');
DELETE FROM `creature_ai_scripts` WHERE `id`='981924';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('981924','0','0','15','14516','0','0','0','0','0','4','24','0','0','0','0','0','0','0','0','0','Blackhand Veteran - Strike at a random attacker');
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='10220' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='10316' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='10430' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='10442' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='10447' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='10602' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='9196' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='9236' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='9237' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='9568' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='9736' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='9816' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='9818' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='9819' AND `patch`='0';
DELETE FROM `event_scripts` WHERE `id`='4777';
REPLACE INTO `event_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('4777','0','0','37','7','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Challenge to Urok destroyed - the rows drive the instance? (7 = 1)'),
('4777','0','1','32','818013','0','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Challenge to Urok destroyed - the C++ instance answers: nothing'),
('4777','0','2','39','2290093','0','0','0','175584','40','13','22','100','0','0','0','0','0','0','0','0','Urok\'s challenge - the banner destroyed: its challenge over');
DELETE FROM `event_scripts` WHERE `id`='4845';
REPLACE INTO `event_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('4845','0','0','76','175584','0','0','0','0','0','0','0','0','0','0','0','-13.811300277709961','-396.2019958496094','48.5359992980957','3.0208001136779785','0','Challenge to Urok - Summon GameObject Challenge to Urok'),
('4845','0','1','39','2290077','0','0','0','175584','60','128','16','100','0','0','0','0','0','0','0','229525','Challenge to Urok - the challenge (trt A18)');
DELETE FROM `event_scripts` WHERE `id`='4884';
REPLACE INTO `event_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('4884','0','0','37','1','4','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Blackrock Altar - Emberseer\'s guards freed (1 = SPECIAL)'),
('4884','0','1','68','2290004','2','10316','80','0','0','0','0','0','0','0','0','0','0','0','0','0','Blackrock Altar - the incarcerators into the fight');
DELETE FROM `gameobject_scripts` WHERE `id`='399066';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399066','0','0','39','2290023','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','10229407','Father Flame - used: the rookery');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('258805','0','532003','0','0','0','0','0','the stadium\'s exit: open once the stadium is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('260283','0','532000','0','0','0','0','0','Emberseer In: open once every room is cleared');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('261637','0','532001','0','0','0','0','0','Emberseer Out: open once Pyroguard Emberseer is dead');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('397168','0','33004','0','0','0','0','0','the UBRS door (brazier 1): open once opened');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('397169','0','33004','0','0','0','0','0','the UBRS door (brazier 2): open once opened');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('397170','0','33004','0','0','0','0','0','the UBRS door (brazier 4): open once opened');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('397171','0','33004','0','0','0','0','0','the UBRS door (brazier 3): open once opened');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('397172','0','33004','0','0','0','0','0','the UBRS door (brazier 5): open once opened');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('397174','0','33004','0','0','0','0','0','the UBRS door (brazier 6): open once opened');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('82597','0','33004','0','0','0','0','0','the UBRS door (the door): open once opened');
REPLACE INTO `gameobject_use_generic_script` (`entry`,`script_id`,`condition_id`,`flags`,`comment`) VALUES
('175584','2290095','16000011','1','Challenge to Urok: not locked and an Urok ogre within 20 yd: the player casts Kill Urok Minion at it');
DELETE FROM `generic_scripts` WHERE `id`='2290020';
REPLACE INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('2290020','0','1','10','10258','3600000','0','0','40153','0','11','18','0','0','-1','7','60.01133346557617','-263.9147033691406','94.02200317382812','5','818012','The rookery - a Rookery Guardian'),
('2290020','0','0','10','10258','3600000','0','0','40153','0','11','18','0','0','-1','7','55.23234176635742','-265.75128173828125','93.88300323486328','5','818012','The rookery - a Rookery Guardian');
DELETE FROM `generic_scripts` WHERE `id`='2290021';
REPLACE INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('2290021','0','1','10','10683','3600000','0','0','40153','0','11','18','0','0','-1','7','60.01133346557617','-263.9147033691406','94.02200317382812','5','818012','The rookery - a Rookery Hatcher'),
('2290021','0','0','10','10683','3600000','0','0','40153','0','11','18','0','0','-1','7','55.23234176635742','-265.75128173828125','93.88300323486328','5','818012','The rookery - a Rookery Hatcher');
DELETE FROM `generic_scripts` WHERE `id`='2290022';
REPLACE INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('2290022','0','1','10','10683','3600000','0','0','40153','0','11','18','0','0','-1','7','60.01133346557617','-263.9147033691406','94.02200317382812','5','818012','The rookery - a Rookery Hatcher'),
('2290022','0','0','10','10258','3600000','0','0','40153','0','11','18','0','0','-1','7','55.23234176635742','-265.75128173828125','93.88300323486328','5','818012','The rookery - a Rookery Guardian');
DELETE FROM `generic_scripts` WHERE `id`='2290048';
REPLACE INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('2290048','13','17','39','2290043','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','0','The stadium - wave 1'),
('2290048','12','3','35','1','0','0','0','41809','0','11','18','0','0','0','0','0','0','0','1.6100000143051147','0','Warchief Rend Blackhand - faces the arena'),
('2290048','12','2','32','4623','0','1','0','0','0','0','16','0','0','0','0','0','0','0','0','0','The stadium - still on, or nothing'),
('2290048','12','16','10','9819','3600000','0','0','0','0','0','16','1','2290060','-1','7','111.99710083007812','-363.09478759765625','116.92900085449219','0','0','Lord Victor Nefarius - spectator 12'),
('2290048','12','15','10','9819','3600000','0','0','0','0','0','16','1','2290059','-1','7','110.13310241699219','-363.9823913574219','116.92720031738281','0','0','Lord Victor Nefarius - spectator 11'),
('2290048','12','14','10','10317','3600000','0','0','0','0','0','16','1','2290058','-1','7','109.33429718017578','-366.4784851074219','116.92610168457031','0','0','Lord Victor Nefarius - spectator 10'),
('2290048','12','13','10','9819','3600000','0','0','0','0','0','16','1','2290057','-1','7','110.57569885253906','-368.2123107910156','116.92780303955078','0','0','Lord Victor Nefarius - spectator 9'),
('2290048','12','12','10','9819','3600000','0','0','0','0','0','16','1','2290056','-1','7','112.72450256347656','-368.9635009765625','116.93070220947266','0','0','Lord Victor Nefarius - spectator 8'),
('2290048','12','11','10','9819','3600000','0','0','0','0','0','16','1','2290055','-1','7','113.97260284423828','-366.08050537109375','116.91950225830078','0','0','Lord Victor Nefarius - spectator 7'),
('2290048','12','10','10','9819','3600000','0','0','0','0','0','16','1','2290054','-1','7','161.83470153808594','-335.79229736328125','111.03520202636719','0','0','Lord Victor Nefarius - spectator 6'),
('2290048','12','9','10','9819','3600000','0','0','0','0','0','16','1','2290053','-1','7','160.98959350585938','-337.7715148925781','111.03679656982422','0','0','Lord Victor Nefarius - spectator 5'),
('2290048','12','8','10','10317','3600000','0','0','0','0','0','16','1','2290052','-1','7','162.50450134277344','-337.8100891113281','111.03669738769531','0','0','Lord Victor Nefarius - spectator 4'),
('2290048','12','7','10','9819','3600000','0','0','0','0','0','16','1','2290051','-1','7','161.12399291992188','-339.5177917480469','111.03810119628906','0','0','Lord Victor Nefarius - spectator 3'),
('2290048','12','6','10','9819','3600000','0','0','0','0','0','16','1','2290050','-1','7','164.24710083007812','-339.03131103515625','111.03679656982422','0','0','Lord Victor Nefarius - spectator 2'),
('2290048','12','5','10','9819','3600000','0','0','0','0','0','16','1','2290049','-1','7','163.32090759277344','-340.9818115234375','111.02159881591797','0','0','Lord Victor Nefarius - spectator 1'),
('2290048','12','4','3','0','0','0','2','0','0','0','16','1','0','0','0','164.63999938964844','-443.29998779296875','121.97000122070312','1.6100000143051147','0','Lord Victor Nefarius - to his place (point 1)'),
('2290048','7','1','0','1','0','0','0','0','0','0','16','5640','0','0','0','0','0','0','0','4623','Lord Victor Nefarius - "Let not even a drop of their blood remain upon the arena floor..."'),
('2290048','0','0','0','1','0','0','0','0','0','0','16','5635','0','0','0','0','0','0','0','0','Lord Victor Nefarius - "Excellent... it would appear as if the meddlesome insects have arrived..."');
DELETE FROM `generic_scripts` WHERE `id`='2290049';
REPLACE INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('2290049','0','0','112','1','0','0','0','0','0','0','16','0','0','0','0','1','0','0','0','0','Blackhand Veteran (spectator 1) - sees a player within 1 yd, calls no one'),
('2290049','0','1','34','0','0','0','0','0','0','0','16','0','0','0','0','160.61900329589844','-395.82598876953125','121.9751968383789','4.780588150024414','0','Blackhand Veteran (spectator 1) - home in the stands'),
('2290049','0','2','3','0','0','1','2','0','0','0','16','1','0','0','0','160.61900329589844','-395.82598876953125','121.9751968383789','4.780588150024414','0','Blackhand Veteran (spectator 1) - to the stands (point 1)');
DELETE FROM `generic_scripts` WHERE `id`='2290050';
REPLACE INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('2290050','0','0','112','1','0','0','0','0','0','0','16','0','0','0','0','1','0','0','0','0','Blackhand Veteran (spectator 2) - sees a player within 1 yd, calls no one'),
('2290050','0','1','34','0','0','0','0','0','0','0','16','0','0','0','0','162.14280700683594','-395.11749267578125','121.97509765625','4.605655193328857','0','Blackhand Veteran (spectator 2) - home in the stands'),
('2290050','0','2','3','0','0','1','2','0','0','0','16','1','0','0','0','162.14280700683594','-395.11749267578125','121.97509765625','4.605655193328857','0','Blackhand Veteran (spectator 2) - to the stands (point 1)');
DELETE FROM `generic_scripts` WHERE `id`='2290051';
REPLACE INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('2290051','0','0','112','1','0','0','0','0','0','0','16','0','0','0','0','1','0','0','0','0','Blackhand Veteran (spectator 3) - sees a player within 1 yd, calls no one'),
('2290051','0','1','34','0','0','0','0','0','0','0','16','0','0','0','0','158.6822052001953','-395.7096862792969','121.97530364990234','4.495207786560059','0','Blackhand Veteran (spectator 3) - home in the stands'),
('2290051','0','2','3','0','0','1','2','0','0','0','16','1','0','0','0','158.6822052001953','-395.7096862792969','121.97530364990234','4.495207786560059','0','Blackhand Veteran (spectator 3) - to the stands (point 1)');
DELETE FROM `generic_scripts` WHERE `id`='2290052';
REPLACE INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('2290052','0','0','112','1','0','0','0','0','0','0','16','0','0','0','0','1','0','0','0','0','Blackhand Elite (spectator 4) - sees a player within 1 yd, calls no one'),
('2290052','0','1','34','0','0','0','0','0','0','0','16','0','0','0','0','164.38400268554688','-395.3786926269531','121.97509765625','4.780588150024414','0','Blackhand Elite (spectator 4) - home in the stands'),
('2290052','0','2','3','0','0','1','2','0','0','0','16','1','0','0','0','164.38400268554688','-395.3786926269531','121.97509765625','4.780588150024414','0','Blackhand Elite (spectator 4) - to the stands (point 1)');
DELETE FROM `generic_scripts` WHERE `id`='2290053';
REPLACE INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('2290053','0','0','112','1','0','0','0','0','0','0','16','0','0','0','0','1','0','0','0','0','Blackhand Veteran (spectator 5) - sees a player within 1 yd, calls no one'),
('2290053','0','1','34','0','0','0','0','0','0','0','16','0','0','0','0','156.96690368652344','-395.21881103515625','121.9751968383789','4.604523181915283','0','Blackhand Veteran (spectator 5) - home in the stands'),
('2290053','0','2','3','0','0','1','2','0','0','0','16','1','0','0','0','156.96690368652344','-395.21881103515625','121.9751968383789','4.604523181915283','0','Blackhand Veteran (spectator 5) - to the stands (point 1)');
DELETE FROM `generic_scripts` WHERE `id`='2290055';
REPLACE INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('2290055','0','0','112','1','0','0','0','0','0','0','16','0','0','0','0','1','0','0','0','0','Blackhand Veteran (spectator 7) - sees a player within 1 yd, calls no one'),
('2290055','0','1','34','0','0','0','0','0','0','0','16','0','0','0','0','143.81399536132812','-396.7091979980469','121.97530364990234','4.881824970245361','0','Blackhand Veteran (spectator 7) - home in the stands'),
('2290055','0','2','3','0','0','1','2','0','0','0','16','1','0','0','0','143.81399536132812','-396.7091979980469','121.97530364990234','4.881824970245361','0','Blackhand Veteran (spectator 7) - to the stands (point 1)');
DELETE FROM `generic_scripts` WHERE `id`='2290056';
REPLACE INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('2290056','0','0','112','1','0','0','0','0','0','0','16','0','0','0','0','1','0','0','0','0','Blackhand Veteran (spectator 8) - sees a player within 1 yd, calls no one'),
('2290056','0','1','34','0','0','0','0','0','0','0','16','0','0','0','0','145.38929748535156','-396.1958923339844','121.9751968383789','4.863706111907959','0','Blackhand Veteran (spectator 8) - home in the stands'),
('2290056','0','2','3','0','0','1','2','0','0','0','16','1','0','0','0','145.38929748535156','-396.1958923339844','121.9751968383789','4.863706111907959','0','Blackhand Veteran (spectator 8) - to the stands (point 1)');
DELETE FROM `generic_scripts` WHERE `id`='2290057';
REPLACE INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('2290057','0','0','112','1','0','0','0','0','0','0','16','0','0','0','0','1','0','0','0','0','Blackhand Veteran (spectator 9) - sees a player within 1 yd, calls no one'),
('2290057','0','1','34','0','0','0','0','0','0','0','16','0','0','0','0','142.15980529785156','-396.0284118652344','121.9751968383789','4.621740818023682','0','Blackhand Veteran (spectator 9) - home in the stands'),
('2290057','0','2','3','0','0','1','2','0','0','0','16','1','0','0','0','142.15980529785156','-396.0284118652344','121.9751968383789','4.621740818023682','0','Blackhand Veteran (spectator 9) - to the stands (point 1)');
DELETE FROM `generic_scripts` WHERE `id`='2290058';
REPLACE INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('2290058','0','0','112','1','0','0','0','0','0','0','16','0','0','0','0','1','0','0','0','0','Blackhand Elite (spectator 10) - sees a player within 1 yd, calls no one'),
('2290058','0','1','34','0','0','0','0','0','0','0','16','0','0','0','0','147.72740173339844','-396.30419921875','121.97530364990234','4.881824970245361','0','Blackhand Elite (spectator 10) - home in the stands'),
('2290058','0','2','3','0','0','1','2','0','0','0','16','1','0','0','0','147.72740173339844','-396.30419921875','121.97530364990234','4.881824970245361','0','Blackhand Elite (spectator 10) - to the stands (point 1)');
DELETE FROM `generic_scripts` WHERE `id`='2290059';
REPLACE INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('2290059','0','0','112','1','0','0','0','0','0','0','16','0','0','0','0','1','0','0','0','0','Blackhand Veteran (spectator 11) - sees a player within 1 yd, calls no one'),
('2290059','0','1','34','0','0','0','0','0','0','0','16','0','0','0','0','139.94459533691406','-396.7276916503906','121.97530364990234','4.854771137237549','0','Blackhand Veteran (spectator 11) - home in the stands'),
('2290059','0','2','3','0','0','1','2','0','0','0','16','1','0','0','0','139.94459533691406','-396.7276916503906','121.97530364990234','4.854771137237549','0','Blackhand Veteran (spectator 11) - to the stands (point 1)');
DELETE FROM `generic_scripts` WHERE `id`='2290060';
REPLACE INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('2290060','0','0','112','1','0','0','0','0','0','0','16','0','0','0','0','1','0','0','0','0','Blackhand Veteran (spectator 12) - sees a player within 1 yd, calls no one'),
('2290060','0','1','34','0','0','0','0','0','0','0','16','0','0','0','0','149.37539672851562','-395.74969482421875','121.97530364990234','4.568416118621826','0','Blackhand Veteran (spectator 12) - home in the stands'),
('2290060','0','2','3','0','0','1','2','0','0','0','16','1','0','0','0','149.37539672851562','-395.74969482421875','121.97530364990234','4.568416118621826','0','Blackhand Veteran (spectator 12) - to the stands (point 1)');
DELETE FROM `generic_scripts` WHERE `id`='2290087';
REPLACE INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('2290087','0','2','113','2290086','30000','40000','0','399066','0','14','22','0','0','0','0','0','0','0','0','818012','The rookery - wave 2 in 30-40 s'),
('2290087','0','1','10','10683','3600000','0','0','40153','0','11','18','0','0','-1','7','60.01133346557617','-263.9147033691406','94.02200317382812','5','818012','The rookery - a Rookery Hatcher'),
('2290087','0','0','10','10683','3600000','0','0','40153','0','11','18','0','2290019','-1','7','55.23234176635742','-265.75128173828125','93.88300323486328','5','818012','The rookery - a Rookery Hatcher');
DELETE FROM `spell_script_target` WHERE `entry`='16452';
REPLACE INTO `spell_script_target` (`entry`,`type`,`targetEntry`,`conditionId`,`inverseEffectMask`,`build_min`,`build_max`) VALUES
('16452','1','10602','0','0','0','5875'),
('16452','1','10601','0','0','0','5875');
UPDATE `spell_template` SET `effect2`='86', `effectImplicitTargetA2`='23', `effectMiscValue2`='12' WHERE `entry`='15748' AND `build`='5875';
UPDATE `spell_template` SET `effect3`='86', `effectImplicitTargetA3`='23', `effectMiscValue3`='12' WHERE `entry`='16028' AND `build`='5875';
UPDATE `creature_template` SET `script_name`='' WHERE `ai_name`='EventAI' AND `entry` IN (9196, 9236, 9237, 9568, 9818, 9819, 10220, 10430, 10601, 10602)
  AND `script_name` IN ('boss_halycon', 'boss_highlord_omokk', 'boss_overlord_wyrmthalak', 'boss_shadow_hunter_voshgajin', 'boss_the_beast', 'boss_warmaster_voone', 'npc_blackhand_summoner', 'npc_blackhand_veteran', 'npc_urok_enforcer', 'npc_urok_ogre_magus');
