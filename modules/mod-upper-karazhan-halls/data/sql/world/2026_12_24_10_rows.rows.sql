-- Rows of this module: what stands in for its C++ where the module's C++ switch is off (the installer applies
-- *.rows.sql only there). Idempotent.
REPLACE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
('814037','1038','20','2','0','0','0');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('5996701','59967','8140172','0','0','100','16513','20000','20000','20000','20000','5996701','0','0','the King - Void Zone at a random player, not while a King\'s Fury goes now');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('5996702','59967','8140172','0','0','100','49289','8000','14000','8000','14000','5996702','0','0','the King - Summon Pawn, not while a King\'s Fury goes now');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('5996703','59967','8140172','0','0','100','49289','40000','50000','40000','50000','5996703','0','0','the King - King\'s Curse at his victim, not while a King\'s Fury goes now');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('5996704','59967','8140173','0','0','100','129','0','0','100','100','5996704','0','0','the King - alone and invulnerable: Invulnerability off, checked on every update, not while a King\'s Fury goes now');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('5996801','59968','0','6','0','100','0','0','0','0','0','5996801','0','0','the Knight - dead: the King\'s Fury');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('5996802','59968','0','11','0','100','1','0','0','0','0','5996802','0','0','the Knight - spawned: Knight\'s Glory');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('5996803','59968','0','7','0','100','0','0','0','0','0','5996803','0','0','the Knight - evading: Knight\'s Glory');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('5996804','59968','0','0','0','100','129','11000','11000','11000','11000','5996804','0','0','the Knight - the Rook dead: Trample at his victim');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('5996805','59968','0','0','0','100','129','20000','30000','20000','30000','5996805','0','0','the Knight - the Bishop dead: Summon Ghastly Horseman, one every 20-30 s, three every 10-15 s once he is the last piece standing');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('5996807','59968','0','0','0','100','32905','1300','1300','1300','1300','5996807','0','0','the Knight - Glorious Cleave at his victim');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('5996808','59968','814023','0','0','100','129','0','0','100','100','5996808','0','0','the Knight - the last piece standing: Episcopacy, checked on every update');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('5997001','59970','0','6','0','100','0','0','0','0','0','5997001','0','0','the Rook - dead: the King\'s Fury');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('5997002','59970','0','0','0','100','32905','11000','11000','11000','11000','5997002','0','0','the Rook - Shield Bash at his victim, every 11 s, every 5.5 s once he is the last piece standing');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('5997004','59970','0','0','0','100','129','20000','20000','20000','20000','5997004','0','0','the Rook - Advance at a random player out of melee range, every 20 s, every 10 s once he is the last piece standing');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('5997006','59970','0','0','0','100','129','35000','35000','35000','35000','5997006','0','0','the Rook - the Bishop dead: Fortify');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('5997007','59970','0','0','0','100','129','25000','25000','25000','25000','5997007','0','0','the Rook - the Knight dead: Siege Equipment, every 25 s, every 12.5 s once he is the last piece standing');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('5997009','59970','814023','0','0','100','129','0','0','100','100','5997009','0','0','the Rook - the last piece standing: Episcopacy, checked on every update');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('5997101','59971','0','6','0','100','0','0','0','0','0','5997101','0','0','the Bishop - dead: the King\'s Fury');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('5997102','59971','0','0','0','100','129','12000','12000','12000','12000','5997102','0','0','the Bishop - Heal for a Pawn within 40 yd under 75 %, until one is');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('5997103','59971','0','0','0','100','32905','15000','15000','15000','15000','5997103','0','0','the Bishop - Shadow Bolt Volley at his victim');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('5997104','59971','0','0','0','100','129','30000','30000','30000','30000','5997104','0','0','the Bishop - the Knight dead and a Pawn dead within 40 yd: Redemption for the dead Pawns');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('5997105','59971','0','0','0','100','129','14000','14000','14000','14000','5997105','0','0','the Bishop - the Rook dead: Silence at a random mana user');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('5997106','59971','814023','0','0','100','133','0','0','100','100','5997106','0','0','the Bishop - the last piece standing: Episcopacy, checked on every update');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('5997107','59971','0','0','0','100','133','0','0','100','100','5997107','0','0','the Bishop - between casts: Shadow Bolt at his victim, the near one under 10 yd centre to centre, the far one from there, every update');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('5997301','59973','0','11','0','100','1','0','0','0','0','5997301','0','0','Rift Portal - spawned: no melee, no moving');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('5997302','59973','0','1','0','100','1','7000','7000','7000','7000','5997302','0','0','Rift Portal - every 7 s, out of combat: a lost draenei');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('5997303','59973','0','1','0','100','1','30000','50000','30000','50000','5997303','0','0','Rift Portal - every 30-50 s, out of combat: a Riftwalker or a Riftstalker');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('5997304','59973','0','0','0','100','129','7000','7000','7000','7000','5997304','0','0','Rift Portal - every 7 s, in combat: a lost draenei');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('5997305','59973','0','0','0','100','129','30000','50000','30000','50000','5997305','0','0','Rift Portal - every 30-50 s, in combat: a Riftwalker or a Riftstalker');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('5998101','59981','0','2','254','100','0','79','0','0','0','5998101','0','0','Sanv Tas\'dal - under 80 % (phase 0): phase 1, three Rift Portals');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('5998102','59981','0','2','252','100','0','49','0','0','0','5998102','0','0','Sanv Tas\'dal - under 50 % (phases 0 and 1): phase 2, his cast cut, Opening the Rift');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('5998103','59981','0','2','248','100','0','19','0','0','0','5998103','0','0','Sanv Tas\'dal - under 20 % (phases 0-2): phase 3, Leader of the Tribe, Enrage');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('5998104','59981','0','0','242','100','32905','5000','5000','13000','13000','5998104','0','0','Sanv Tas\'dal - out of phase 1: Rift Entanglement at a random player');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('5998105','59981','0','0','242','100','32905','3000','3000','11000','11000','5998105','0','0','Sanv Tas\'dal - out of phase 1: Nether Banishment at a random player');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('5998106','59981','0','0','242','100','32905','7000','7000','15000','15000','5998106','0','0','Sanv Tas\'dal - out of phase 1: Curse of the Rift');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('5998107','59981','0','0','242','100','32905','1500','1500','5500','5500','5998107','0','0','Sanv Tas\'dal - out of phase 1: Netherbolt at a random player');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('5998108','59981','0','0','253','100','32905','6000','6000','8500','8500','5998108','0','0','Sanv Tas\'dal - phase 1: Overflowing Hatred');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('5998109','59981','0','0','243','100','32905','55000','55000','30000','37000','5998109','0','0','Sanv Tas\'dal - phases 2 and 3: Overflowing Hatred');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('5998110','59981','0','0','243','100','32905','60000','60000','45000','45000','5998110','0','0','Sanv Tas\'dal - phases 2 and 3: Rift Feedback');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('5998111','59981','0','7','0','100','0','0','0','0','0','5998111','0','0','Sanv Tas\'dal - evading: the Rift Portals and his guardians gone');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('5999101','59991','0','11','0','100','1','0','0','0','0','5999101','0','0','Kruul - spawned: no melee (his strikes are his spell)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('5999102','59991','0','7','0','100','0','0','0','0','0','5999102','0','0','Kruul - evading: no melee (his strikes are his spell)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('5999103','59991','0','4','0','100','0','0','0','0','0','5999103','0','0','Kruul - aggro: "The Legion will burn this world..."');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('5999104','59991','0','2','254','100','8','24','0','0','0','5999104','0','0','Kruul - under 25 % (phase 0): Wings of Oblivion once it takes, "Tremble before the Legion\'s might!", phase 1');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('5999105','59991','0','0','254','100','129','30000','30000','30000','30000','5999105','0','0','Kruul - phase 0: Mark of the Highlord on three random mana users');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('5999106','59991','0','0','254','100','32905','25000','25000','25000','25000','5999106','0','0','Kruul - phase 0: Call from the Twisting Nether at his victim');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('5999107','59991','0','0','253','100','32905','10000','10000','10000','10000','5999107','0','0','Kruul - enraged (phase 1): Void Bolt Volley at his victim');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('5999108','59991','0','0','253','100','129','15000','15000','15000','15000','5999108','0','0','Kruul - enraged (phase 1): Mark of the Highlord on three random mana users');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('5999109','59991','0','0','253','100','32905','15000','15000','15000','15000','5999109','0','0','Kruul - enraged (phase 1): Call from the Twisting Nether at a random player in sight');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('5999110','59991','0','0','0','100','32905','2000','2000','4000','4000','5999110','0','0','Kruul - Remorseless Strikes at his victim');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('5999601','59996','0','11','0','100','1','0','0','0','0','5999601','0','0','Unstable Magic Zone - spawned: its ground aura, no melee, no moving, dead after 8 s');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('5999602','59996','0','37','0','100','1','100','2','0','0','5999602','0','0','Unstable Magic Zone - hit by another: absorbed (only its own 8 s kill it)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('5999603','59996','0','6','0','100','0','0','0','0','0','5999603','0','0','Unstable Magic Zone - dead: its burst at the player within 8 yd, else at every living player within 200 yd');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('5999901','59999','814016','37','0','100','1','100','2','0','0','5999901','0','0','Blood Raven - hit by one not under the Blue Moon: absorbed');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6193901','61939','0','4','0','100','0','0','0','0','0','6193901','0','0','Keeper Gnarlmoon - aggro: every living player within 100 yd under the Red Moon or the Blue Moon');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6193902','61939','8140165','0','0','100','65664','0','0','0','0','6193902','0','0','Keeper Gnarlmoon - under 66.6 %: the first intermission, Worgen Dimension and four owls');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6193903','61939','8140166','0','0','100','65664','0','0','0','0','6193903','0','0','Keeper Gnarlmoon - under 33.3 %: the second intermission, Worgen Dimension and four owls');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6193904','61939','814015','25','0','100','1','59997','0','0','0','6193904','0','0','Keeper Gnarlmoon - a Red Owl dead and no owl left alive within 100 yd: the intermission over');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6193905','61939','814015','25','0','100','1','59998','0','0','0','6193905','0','0','Keeper Gnarlmoon - a Blue Owl dead and no owl left alive within 100 yd: the intermission over');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6194601','61946','0','11','0','100','1','0','0','0','0','6194601','0','0','Incantagos - spawned: four Manascale Ley-Seekers watching him, a stack of Draconic Ley Charge each');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6194602','61946','0','21','0','100','0','0','0','0','0','6194602','0','0','Incantagos - home: the watchers anew, four stacks');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6194603','61946','0','4','0','100','0','0','0','0','0','6194603','0','0','Incantagos - aggro: "What\'s this?! Intruders in my chamber..."');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6194604','61946','0','6','0','100','0','0','0','0','0','6194604','0','0','Incantagos - dead: the watchers gone');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6194605','61946','0','7','0','100','0','0','0','0','0','6194605','0','0','Incantagos - evading: his guardians gone');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6194606','61946','0','25','254','100','1','59989','0','0','0','6194606','0','0','Incantagos - a watcher dead (phase 0): gone in 10 s, his charge counted again -- a stack per watcher alive within 100 yd');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6194607','61946','814010','25','254','100','1','59989','0','0','0','6194607','0','0','Incantagos - the last watcher dead (phase 0): vulnerable, phase 1');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6194608','61946','814011','25','251','100','1','59989','0','0','0','6194608','0','0','Incantagos - a Ley-Seeker dead while his charge holds (phase 2): gone in 10 s, the charge counted again from the watchers; none left: vulnerable');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6194609','61946','0','2','252','100','0','39','0','0','0','6194609','0','0','Incantagos - under 40 % (phases 0 and 1): "You are more resilient than I thought...", phase 2');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6194610','61946','0','0','249','100','32905','45000','55000','45000','55000','6194610','0','0','Incantagos - no watcher left (phases 1 and 2): Summon Manascale Ley-Seeker');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6194611','61946','0','0','249','100','32905','30000','35000','30000','35000','6194611','0','0','Incantagos - no watcher left (phases 1 and 2): Summon Manascale Whelps');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6194612','61946','0','0','249','100','32905','30000','30000','30000','30000','6194612','0','0','Incantagos - no watcher left (phases 1 and 2): Ley-Line Disturbance');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6194613','61946','0','0','249','100','32905','14000','17000','14000','17000','6194613','0','0','Incantagos - no watcher left (phases 1 and 2): Blizzard at a random player');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6194614','61946','0','0','251','100','32905','13000','13000','13000','13000','6194614','0','0','Incantagos - under 40 % (phase 2): Curse of Manascale');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6194615','61946','0','0','0','100','32905','7000','7000','30000','35000','6194615','0','0','Incantagos - Gaze of Incantagos at a random player');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6194616','61946','0','0','0','100','133','8000','12000','8000','12000','6194616','0','0','Incantagos - between casts: Arcane Missiles (3 in 4) or Guided Ley-Beam at his victim');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6194620','61946','0','17','0','100','1','59987','0','0','0','6194620','0','0','Incantagos - a Crystal Affinity summoned: "begins to siphon...", his channel at it');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6194621','61946','0','17','0','100','1','59986','0','0','0','6194621','0','0','Incantagos - a Red Affinity summoned: "begins to siphon...", his channel at it');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6194622','61946','0','17','0','100','1','59985','0','0','0','6194622','0','0','Incantagos - a Green Affinity summoned: "begins to siphon...", his channel at it');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6194623','61946','0','17','0','100','1','59984','0','0','0','6194623','0','0','Incantagos - a Blue Affinity summoned: "begins to siphon...", his channel at it');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6194624','61946','0','17','0','100','1','59983','0','0','0','6194624','0','0','Incantagos - a Black Affinity summoned: "begins to siphon...", his channel at it');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6194625','61946','0','17','0','100','1','59982','0','0','0','6194625','0','0','Incantagos - a Mana Affinity summoned: "begins to siphon...", his channel at it');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195101','61951','0','0','0','100','32905','7500','7500','15000','15000','6195101','0','0','Anomalus - Arcane Overload: first at 7.5 s, then every 15 s scaled by his health (at least 30 %), at the first player on the threat list that is not his victim and holds none of his three debuffs');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195102','61951','0','0','0','100','32905','14000','14000','24000','24000','6195102','0','0','Anomalus - Unstable Magic: first at 14 s, then every 24 s scaled by his health (at least 30 %), at the first player on the threat list that is not his victim and holds none of his three debuffs');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195103','61951','0','0','0','100','32905','3000','3000','9000','9000','6195103','0','0','Anomalus - Arcane Prison: first at 3 s, then every 9 s scaled by his health (at least 30 %), at the first player on the threat list that is not his victim and holds none of his three debuffs');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195801','61958','0','8','0','100','1','72','127','0','0','6195801','0','0','Echo of Medivh - hit by Shield Bash (72, an interrupt): Guardian\'s Ire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195802','61958','0','8','0','100','1','1671','127','0','0','6195802','0','0','Echo of Medivh - hit by Shield Bash (1671, an interrupt): Guardian\'s Ire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195803','61958','0','8','0','100','1','1672','127','0','0','6195803','0','0','Echo of Medivh - hit by Shield Bash (1672, an interrupt): Guardian\'s Ire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195804','61958','0','8','0','100','1','1766','127','0','0','6195804','0','0','Echo of Medivh - hit by Kick (1766, an interrupt): Guardian\'s Ire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195805','61958','0','8','0','100','1','1767','127','0','0','6195805','0','0','Echo of Medivh - hit by Kick (1767, an interrupt): Guardian\'s Ire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195806','61958','0','8','0','100','1','1768','127','0','0','6195806','0','0','Echo of Medivh - hit by Kick (1768, an interrupt): Guardian\'s Ire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195807','61958','0','8','0','100','1','1769','127','0','0','6195807','0','0','Echo of Medivh - hit by Kick (1769, an interrupt): Guardian\'s Ire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195808','61958','0','8','0','100','1','2139','127','0','0','6195808','0','0','Echo of Medivh - hit by Counterspell (2139, an interrupt): Guardian\'s Ire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195809','61958','0','8','0','100','1','5133','127','0','0','6195809','0','0','Echo of Medivh - hit by Interrupt (PT) (5133, an interrupt): Guardian\'s Ire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195810','61958','0','8','0','100','1','6552','127','0','0','6195810','0','0','Echo of Medivh - hit by Pummel (6552, an interrupt): Guardian\'s Ire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195811','61958','0','8','0','100','1','6554','127','0','0','6195811','0','0','Echo of Medivh - hit by zzOLD Pummel (6554, an interrupt): Guardian\'s Ire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195812','61958','0','8','0','100','1','6555','127','0','0','6195812','0','0','Echo of Medivh - hit by zzOLD Pummel (6555, an interrupt): Guardian\'s Ire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195813','61958','0','8','0','100','1','8042','127','0','0','6195813','0','0','Echo of Medivh - hit by Earth Shock (8042, an interrupt): Guardian\'s Ire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195814','61958','0','8','0','100','1','8044','127','0','0','6195814','0','0','Echo of Medivh - hit by Earth Shock (8044, an interrupt): Guardian\'s Ire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195815','61958','0','8','0','100','1','8045','127','0','0','6195815','0','0','Echo of Medivh - hit by Earth Shock (8045, an interrupt): Guardian\'s Ire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195816','61958','0','8','0','100','1','8046','127','0','0','6195816','0','0','Echo of Medivh - hit by Earth Shock (8046, an interrupt): Guardian\'s Ire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195817','61958','0','8','0','100','1','8714','127','0','0','6195817','0','0','Echo of Medivh - hit by Overwhelming Musk (8714, an interrupt): Guardian\'s Ire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195818','61958','0','8','0','100','1','10412','127','0','0','6195818','0','0','Echo of Medivh - hit by Earth Shock (10412, an interrupt): Guardian\'s Ire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195819','61958','0','8','0','100','1','10413','127','0','0','6195819','0','0','Echo of Medivh - hit by Earth Shock (10413, an interrupt): Guardian\'s Ire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195820','61958','0','8','0','100','1','10414','127','0','0','6195820','0','0','Echo of Medivh - hit by Earth Shock (10414, an interrupt): Guardian\'s Ire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195821','61958','0','8','0','100','1','10887','127','0','0','6195821','0','0','Echo of Medivh - hit by Crowd Pummel (10887, an interrupt): Guardian\'s Ire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195822','61958','0','8','0','100','1','11972','127','0','0','6195822','0','0','Echo of Medivh - hit by Shield Bash (11972, an interrupt): Guardian\'s Ire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195823','61958','0','8','0','100','1','11978','127','0','0','6195823','0','0','Echo of Medivh - hit by Kick (11978, an interrupt): Guardian\'s Ire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195824','61958','0','8','0','100','1','12555','127','0','0','6195824','0','0','Echo of Medivh - hit by Pummel (12555, an interrupt): Guardian\'s Ire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195825','61958','0','8','0','100','1','13281','127','0','0','6195825','0','0','Echo of Medivh - hit by Earth Shock (13281, an interrupt): Guardian\'s Ire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195826','61958','0','8','0','100','1','13491','127','0','0','6195826','0','0','Echo of Medivh - hit by Pummel (13491, an interrupt): Guardian\'s Ire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195827','61958','0','8','0','100','1','13728','127','0','0','6195827','0','0','Echo of Medivh - hit by Earth Shock (13728, an interrupt): Guardian\'s Ire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195828','61958','0','8','0','100','1','15122','127','0','0','6195828','0','0','Echo of Medivh - hit by Counterspell (15122, an interrupt): Guardian\'s Ire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195829','61958','0','8','0','100','1','15501','127','0','0','6195829','0','0','Echo of Medivh - hit by Earth Shock (15501, an interrupt): Guardian\'s Ire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195830','61958','0','8','0','100','1','15610','127','0','0','6195830','0','0','Echo of Medivh - hit by Kick (15610, an interrupt): Guardian\'s Ire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195831','61958','0','8','0','100','1','15614','127','0','0','6195831','0','0','Echo of Medivh - hit by Kick (15614, an interrupt): Guardian\'s Ire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195832','61958','0','8','0','100','1','15615','127','0','0','6195832','0','0','Echo of Medivh - hit by Pummel (15615, an interrupt): Guardian\'s Ire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195833','61958','0','8','0','100','1','19129','127','0','0','6195833','0','0','Echo of Medivh - hit by Massive Tremor (19129, an interrupt): Guardian\'s Ire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195834','61958','0','8','0','100','1','19244','127','0','0','6195834','0','0','Echo of Medivh - hit by Spell Lock (19244, an interrupt): Guardian\'s Ire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195835','61958','0','8','0','100','1','19639','127','0','0','6195835','0','0','Echo of Medivh - hit by Pummel (19639, an interrupt): Guardian\'s Ire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195836','61958','0','8','0','100','1','19647','127','0','0','6195836','0','0','Echo of Medivh - hit by Spell Lock (19647, an interrupt): Guardian\'s Ire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195837','61958','0','8','0','100','1','19675','127','0','0','6195837','0','0','Echo of Medivh - hit by Feral Charge Effect (19675, an interrupt): Guardian\'s Ire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195838','61958','0','8','0','100','1','19715','127','0','0','6195838','0','0','Echo of Medivh - hit by Counterspell (19715, an interrupt): Guardian\'s Ire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195839','61958','0','8','0','100','1','20537','127','0','0','6195839','0','0','Echo of Medivh - hit by Counterspell (20537, an interrupt): Guardian\'s Ire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195840','61958','0','8','0','100','1','20788','127','0','0','6195840','0','0','Echo of Medivh - hit by Counterspell (20788, an interrupt): Guardian\'s Ire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195841','61958','0','8','0','100','1','21832','127','0','0','6195841','0','0','Echo of Medivh - hit by Boulder (21832, an interrupt): Guardian\'s Ire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195842','61958','0','8','0','100','1','22885','127','0','0','6195842','0','0','Echo of Medivh - hit by Earth Shock (22885, an interrupt): Guardian\'s Ire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195843','61958','0','8','0','100','1','23114','127','0','0','6195843','0','0','Echo of Medivh - hit by Earth Shock (23114, an interrupt): Guardian\'s Ire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195844','61958','0','8','0','100','1','24685','127','0','0','6195844','0','0','Echo of Medivh - hit by Earth Shock (24685, an interrupt): Guardian\'s Ire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195845','61958','0','8','0','100','1','25025','127','0','0','6195845','0','0','Echo of Medivh - hit by Earth Shock (25025, an interrupt): Guardian\'s Ire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195846','61958','0','8','0','100','1','25788','127','0','0','6195846','0','0','Echo of Medivh - hit by Head Butt (25788, an interrupt): Guardian\'s Ire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195847','61958','0','8','0','100','1','26194','127','0','0','6195847','0','0','Echo of Medivh - hit by Earth Shock (26194, an interrupt): Guardian\'s Ire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195848','61958','0','8','0','100','1','27613','127','0','0','6195848','0','0','Echo of Medivh - hit by Kick (27613, an interrupt): Guardian\'s Ire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195849','61958','0','8','0','100','1','27620','127','0','0','6195849','0','0','Echo of Medivh - hit by Snap Kick (27620, an interrupt): Guardian\'s Ire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195850','61958','0','8','0','100','1','27814','127','0','0','6195850','0','0','Echo of Medivh - hit by Kick (27814, an interrupt): Guardian\'s Ire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195851','61958','0','8','0','100','1','29443','127','0','0','6195851','0','0','Echo of Medivh - hit by Counterspell (29443, an interrupt): Guardian\'s Ire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195852','61958','0','8','0','100','1','37077','127','0','0','6195852','0','0','Echo of Medivh - hit by Rotten Earth Shock (37077, an interrupt): Guardian\'s Ire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195853','61958','0','8','0','100','1','37092','127','0','0','6195853','0','0','Echo of Medivh - hit by Mind-Shattering Rumble (37092, an interrupt): Guardian\'s Ire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195854','61958','0','8','0','100','1','45605','127','0','0','6195854','0','0','Echo of Medivh - hit by Deadly Throw (45605, an interrupt): Guardian\'s Ire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195855','61958','0','8','0','100','1','45607','127','0','0','6195855','0','0','Echo of Medivh - hit by Flashbang (45607, an interrupt): Guardian\'s Ire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195856','61958','0','8','0','100','1','47404','127','0','0','6195856','0','0','Echo of Medivh - hit by Commanding Shout (47404, an interrupt): Guardian\'s Ire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195857','61958','0','8','0','100','1','57656','127','0','0','6195857','0','0','Echo of Medivh - hit by Counterspell (57656, an interrupt): Guardian\'s Ire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195861','61958','0','2','0','100','0','79','0','0','0','6195861','0','0','Echo of Medivh - under 80 %: an Unstoppable Infernal');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195862','61958','0','2','0','100','0','49','0','0','0','6195862','0','0','Echo of Medivh - under 50 %: Shadowform (phase 1), an Unstoppable Infernal');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195863','61958','0','2','0','100','0','19','0','0','0','6195863','0','0','Echo of Medivh - under 20 %: Enrage, Medivh\'s Fury, an Unstoppable Infernal');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195864','61958','814007','0','253','100','129','10000','10000','10000','10000','6195864','0','0','Echo of Medivh - in Shadowform (phase 1), every 10 s: a Shade of Medivh');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195865','61958','5500918','0','0','100','49293','20000','25000','20000','25000','6195865','0','0','Echo of Medivh - Gaze of the Guardian, its timer counting only while he is not casting');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195866','61958','0','0','0','100','133','0','0','100','100','6195866','0','0','Echo of Medivh - between casts: one of his seven spells at a random player in sight, every update');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('6195867','61958','0','7','0','100','0','0','0','0','0','6195867','0','0','Echo of Medivh - evading: phase 0 again (Reset clears m_phase2..4; EventAI keeps its phase)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('8140217','59967','8140171','0','0','100','129','0','0','100','100','8140217','0','0','the King - a King\'s Fury is due and none is under way: it comes at once');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('8140218','59967','0','7','0','100','0','0','0','0','0','8140218','0','0','the King - evading: no King\'s Fury is due');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('8140219','59981','0','6','0','100','0','0','0','0','0','8140219','0','0','Sanv Tas\'dal - dead: every Rift Portal within 300 yd gone');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('8140220','61939','8140164','26','0','100','1','59997','0','0','0','8140220','0','0','Keeper Gnarlmoon - a Red Owl gone and no other owl left alive within 100 yd: the intermission over');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('8140221','61939','8140164','26','0','100','1','59998','0','0','0','8140221','0','0','Keeper Gnarlmoon - a Blue Owl gone and no other owl left alive within 100 yd: the intermission over');
DELETE FROM `creature_ai_scripts` WHERE `id`='5996701';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5996701','0','3','115','5996701','20000','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','the King - the cast took: the next in 20 s'),
('5996701','0','1','15','28863','16384','0','0','0','0','4','24','0','0','0','0','0','0','0','0','0','the King - Void Zone'),
('5996701','0','2','65','8140102','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','8140169','the King - his cast took, so no King\'s Fury is under way'),
('5996701','0','0','115','5996701','1000','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','the King - the next try in 1 s');
DELETE FROM `creature_ai_scripts` WHERE `id`='5996702';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5996702','0','1','65','8140102','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','8140169','the King - his cast took, so no King\'s Fury is under way'),
('5996702','0','0','15','51230','16384','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','the King - Summon Pawn');
DELETE FROM `creature_ai_scripts` WHERE `id`='5996703';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5996703','0','0','15','51231','16384','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','the King - King\'s Curse'),
('5996703','0','1','65','8140102','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','8140169','the King - his cast took, so no King\'s Fury is under way');
DELETE FROM `creature_ai_scripts` WHERE `id`='5996704';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5996704','0','0','14','51228','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','the King - Invulnerability off');
DELETE FROM `creature_ai_scripts` WHERE `id`='5996801';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5996801','0','1','65','8140102','0','1','1','0','0','0','0','0','0','0','0','0','0','0','0','8140174','the Knight - one King\'s Fury more, a living King within 100 yd'),
('5996801','0','0','61','8140102','86400','0','0','0','0','0','0','0','0','0','0','0','0','0','0','8140174','the Knight - the King\'s Fury count starts if it has not, a living King within 100 yd');
DELETE FROM `creature_ai_scripts` WHERE `id`='5996802';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5996802','0','0','15','51224','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','the Knight - Knight\'s Glory');
DELETE FROM `creature_ai_scripts` WHERE `id`='5996803';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5996803','0','0','15','51224','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','the Knight - Knight\'s Glory');
DELETE FROM `creature_ai_scripts` WHERE `id`='5996804';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5996804','0','0','115','5996804','1000','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','the Knight - the next try in 1 s'),
('5996804','0','1','32','814027','0','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','the Knight - no try unless the Rook is dead'),
('5996804','0','2','15','51226','16384','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','the Knight - Trample'),
('5996804','0','3','115','5996804','11000','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','the Knight - the cast took: the next in 11 s');
DELETE FROM `creature_ai_scripts` WHERE `id`='5996805';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5996805','0','0','115','5996805','1000','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','the Knight - the next try in 1 s'),
('5996805','0','1','32','814025','0','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','the Knight - no try unless the Bishop is dead'),
('5996805','0','2','15','51227','16384','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','the Knight - Summon Ghastly Horseman'),
('5996805','0','3','10','59969','30000','0','0','0','0','0','0','0','0','-1','2','0','0','0','0','0','the Knight - a Ghastly Horseman beside him for 30 s'),
('5996805','0','4','10','59969','30000','0','0','0','0','0','0','0','0','-1','2','0','0','0','0','814023','the Knight - the last piece standing: one more Ghastly Horseman beside him for 30 s'),
('5996805','0','5','10','59969','30000','0','0','0','0','0','0','0','0','-1','2','0','0','0','0','814023','the Knight - the last piece standing: one more Ghastly Horseman beside him for 30 s'),
('5996805','0','6','115','5996805','20000','0','30000','0','0','0','0','0','0','0','0','0','0','0','0','0','the Knight - the cast took: the next in 20-30 s'),
('5996805','0','7','115','5996805','10000','0','15000','0','0','0','0','0','0','0','0','0','0','0','0','814023','the Knight - the last piece standing: the next in 10-15 s');
DELETE FROM `creature_ai_scripts` WHERE `id`='5996807';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5996807','0','0','15','51225','16384','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','the Knight - Glorious Cleave');
DELETE FROM `creature_ai_scripts` WHERE `id`='5996808';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5996808','0','0','15','51218','34','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','the Knight - Episcopacy, unless under it');
DELETE FROM `creature_ai_scripts` WHERE `id`='5997001';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5997001','0','1','65','8140102','0','1','1','0','0','0','0','0','0','0','0','0','0','0','0','8140174','the Rook - one King\'s Fury more, a living King within 100 yd'),
('5997001','0','0','61','8140102','86400','0','0','0','0','0','0','0','0','0','0','0','0','0','0','8140174','the Rook - the King\'s Fury count starts if it has not, a living King within 100 yd');
DELETE FROM `creature_ai_scripts` WHERE `id`='5997002';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5997002','0','0','15','51219','16384','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','the Rook - Shield Bash'),
('5997002','0','1','115','5997002','5500','0','0','0','0','0','0','0','0','0','0','0','0','0','0','814023','the Rook - the last piece standing: the next in 5.5 s');
DELETE FROM `creature_ai_scripts` WHERE `id`='5997004';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5997004','0','0','115','5997004','1000','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','the Rook - the next try in 1 s'),
('5997004','0','1','15','51220','16384','0','0','130','0','4','24','0','0','0','0','0','0','0','0','450028','the Rook - Advance'),
('5997004','0','2','115','5997004','20000','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','the Rook - the cast took: the next in 20 s'),
('5997004','0','3','115','5997004','10000','0','0','0','0','0','0','0','0','0','0','0','0','0','0','814023','the Rook - the last piece standing: the next in 10 s');
DELETE FROM `creature_ai_scripts` WHERE `id`='5997006';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5997006','0','0','115','5997006','1000','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','the Rook - the next try in 1 s'),
('5997006','0','1','32','814025','0','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','the Rook - no try unless the Bishop is dead'),
('5997006','0','2','15','51221','16384','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','the Rook - Fortify'),
('5997006','0','3','115','5997006','35000','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','the Rook - the cast took: the next in 35 s');
DELETE FROM `creature_ai_scripts` WHERE `id`='5997007';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5997007','0','0','115','5997007','1000','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','the Rook - the next try in 1 s'),
('5997007','0','1','32','814026','0','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','the Rook - no try unless the Knight is dead'),
('5997007','0','2','15','51223','16384','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','the Rook - Siege Equipment'),
('5997007','0','3','115','5997007','25000','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','the Rook - the cast took: the next in 25 s'),
('5997007','0','4','115','5997007','12500','0','0','0','0','0','0','0','0','0','0','0','0','0','0','814023','the Rook - the last piece standing: the next in 12.5 s');
DELETE FROM `creature_ai_scripts` WHERE `id`='5997009';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5997009','0','0','15','51218','34','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','the Rook - Episcopacy, unless under it');
DELETE FROM `creature_ai_scripts` WHERE `id`='5997101';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5997101','0','0','61','8140102','86400','0','0','0','0','0','0','0','0','0','0','0','0','0','0','8140174','the Bishop - the King\'s Fury count starts if it has not, a living King within 100 yd'),
('5997101','0','1','65','8140102','0','1','1','0','0','0','0','0','0','0','0','0','0','0','0','8140174','the Bishop - one King\'s Fury more, a living King within 100 yd');
DELETE FROM `creature_ai_scripts` WHERE `id`='5997102';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5997102','0','0','115','5997102','1000','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','the Bishop - the next try in 1 s'),
('5997102','0','1','15','51214','16385','0','0','59972','40','129','24','0','0','0','0','0','0','0','0','814029','the Bishop - Heal for the nearest Pawn within 40 yd under 75 %'),
('5997102','0','2','115','5997102','12000','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','the Bishop - the cast took: the next in 12 s');
DELETE FROM `creature_ai_scripts` WHERE `id`='5997103';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5997103','0','0','15','51215','16384','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','the Bishop - Shadow Bolt Volley');
DELETE FROM `creature_ai_scripts` WHERE `id`='5997104';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5997104','0','0','115','5997104','1000','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','the Bishop - the next try in 1 s'),
('5997104','0','1','32','814031','0','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','the Bishop - no try unless the Knight is dead and a dead Pawn is within 40 yd'),
('5997104','0','2','15','51216','16385','0','0','59972','40','129','24','0','0','0','0','0','0','0','0','121','the Bishop - Redemption for the nearest dead Pawn within 40 yd'),
('5997104','0','3','115','5997104','30000','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','the Bishop - the cast took: the next in 30 s');
DELETE FROM `creature_ai_scripts` WHERE `id`='5997105';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5997105','0','0','115','5997105','1000','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','the Bishop - the next try in 1 s'),
('5997105','0','1','32','814027','0','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','the Bishop - no try unless the Rook is dead'),
('5997105','0','2','15','51217','16385','0','0','6','0','4','24','0','0','0','0','0','0','0','0','0','the Bishop - Silence'),
('5997105','0','3','115','5997105','14000','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','the Bishop - the cast took: the next in 14 s');
DELETE FROM `creature_ai_scripts` WHERE `id`='5997106';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5997106','0','0','15','51218','34','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','the Bishop - Episcopacy, unless under it');
DELETE FROM `creature_ai_scripts` WHERE `id`='5997107';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5997107','0','0','15','51212','0','0','0','0','0','1','16','0','0','0','0','0','0','0','0','8140159','the Bishop - Shadow Bolt (near)'),
('5997107','0','1','15','51213','0','0','0','0','0','1','16','0','0','0','0','0','0','0','0','8140160','the Bishop - Shadow Bolt (far)');
DELETE FROM `creature_ai_scripts` WHERE `id`='5997301';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5997301','0','0','42','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Rift Portal - no melee'),
('5997301','0','1','43','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Rift Portal - no moving');
DELETE FROM `creature_ai_scripts` WHERE `id`='5997302';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5997302','0','0','39','8140025','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','8140168','Rift Portal - a lost draenei, while Sanv Tas\'dal lives');
DELETE FROM `creature_ai_scripts` WHERE `id`='5997303';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5997303','0','0','39','8140029','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','8140168','Rift Portal - a Riftwalker or a Riftstalker, while Sanv Tas\'dal lives');
DELETE FROM `creature_ai_scripts` WHERE `id`='5997304';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5997304','0','0','39','8140025','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','8140168','Rift Portal - a lost draenei, while Sanv Tas\'dal lives');
DELETE FROM `creature_ai_scripts` WHERE `id`='5997305';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5997305','0','0','39','8140029','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','8140168','Rift Portal - a Riftwalker or a Riftstalker, while Sanv Tas\'dal lives');
DELETE FROM `creature_ai_scripts` WHERE `id`='5998101';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5998101','0','0','44','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Sanv Tas\'dal - phase 1: the portals'),
('5998101','0','1','10','59973','30000','0','0','0','0','0','0','0','0','-1','7','-6477.458984375','-2749.202880859375','22.861000061035156','0.6000000238418579','0','Sanv Tas\'dal - a Rift Portal, until dead'),
('5998101','0','2','10','59973','30000','0','0','0','0','0','0','0','0','-1','7','-6434.7939453125','-2688.485107421875','16.566999435424805','5.800000190734863','0','Sanv Tas\'dal - a Rift Portal, until dead'),
('5998101','0','3','10','59973','30000','0','0','0','0','0','0','0','0','-1','7','-6405.19384765625','-2729.055908203125','16.54400062561035','1.5','0','Sanv Tas\'dal - a Rift Portal, until dead');
DELETE FROM `creature_ai_scripts` WHERE `id`='5998102';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5998102','0','0','44','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Sanv Tas\'dal - phase 2: the rift opens'),
('5998102','0','1','5','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Sanv Tas\'dal - his cast cut'),
('5998102','0','2','15','51209','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Sanv Tas\'dal - Opening the Rift');
DELETE FROM `creature_ai_scripts` WHERE `id`='5998103';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5998103','0','0','44','3','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Sanv Tas\'dal - phase 3: enraged'),
('5998103','0','1','15','51207','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Sanv Tas\'dal - Leader of the Tribe'),
('5998103','0','2','15','51206','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Sanv Tas\'dal - Enrage');
DELETE FROM `creature_ai_scripts` WHERE `id`='5998104';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5998104','0','0','15','51194','16384','0','0','2','0','4','24','0','0','0','0','0','0','0','0','0','Sanv Tas\'dal - Rift Entanglement');
DELETE FROM `creature_ai_scripts` WHERE `id`='5998105';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5998105','0','0','15','51195','16384','0','0','2','0','4','24','0','0','0','0','0','0','0','0','0','Sanv Tas\'dal - Nether Banishment');
DELETE FROM `creature_ai_scripts` WHERE `id`='5998106';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5998106','0','0','15','51196','16384','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','Sanv Tas\'dal - Curse of the Rift');
DELETE FROM `creature_ai_scripts` WHERE `id`='5998107';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5998107','0','0','15','51198','16384','0','0','2','0','4','24','0','0','0','0','0','0','0','0','0','Sanv Tas\'dal - Netherbolt');
DELETE FROM `creature_ai_scripts` WHERE `id`='5998108';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5998108','0','0','15','51204','16384','0','0','0','0','0','12','0','0','0','0','0','0','0','0','9028005','Sanv Tas\'dal - Overflowing Hatred');
DELETE FROM `creature_ai_scripts` WHERE `id`='5998109';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5998109','0','0','15','51204','16384','0','0','0','0','0','12','0','0','0','0','0','0','0','0','9028005','Sanv Tas\'dal - Overflowing Hatred');
DELETE FROM `creature_ai_scripts` WHERE `id`='5998110';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5998110','0','0','15','51205','16384','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','Sanv Tas\'dal - Rift Feedback');
DELETE FROM `creature_ai_scripts` WHERE `id`='5998111';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5998111','0','0','68','8140001','2','59973','300','0','0','0','0','0','0','0','0','0','0','0','0','0','Sanv Tas\'dal - every Rift Portal within 300 yd gone'),
('5998111','0','1','56','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Sanv Tas\'dal - his guardians gone'),
('5998111','0','2','44','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Sanv Tas\'dal - phase 0 again (Reset: m_phase = 0)');
DELETE FROM `creature_ai_scripts` WHERE `id`='5999101';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5999101','0','0','42','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Kruul - no melee');
DELETE FROM `creature_ai_scripts` WHERE `id`='5999102';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5999102','0','0','42','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Kruul - no melee'),
('5999102','0','1','44','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Kruul - phase 0 again (Reset: m_enraged = false)');
DELETE FROM `creature_ai_scripts` WHERE `id`='5999103';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5999103','0','0','0','1','0','0','0','0','0','0','0','50877','0','0','0','0','0','0','0','0','Kruul - yells "The Legion will burn this world..."');
DELETE FROM `creature_ai_scripts` WHERE `id`='5999104';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5999104','0','0','15','51172','16384','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','Kruul - Wings of Oblivion'),
('5999104','0','1','115','5999105','0','0','0','0','0','0','0','0','0','1','0','0','0','0','0','0','Kruul - what is left of the Mark of the Highlord wait, kept'),
('5999104','0','2','115','5999106','1','0','0','0','0','0','0','0','0','1','0','0','0','0','0','0','Kruul - what is left of the Call from the Twisting Nether wait, kept'),
('5999104','0','3','44','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Kruul - phase 1: enraged'),
('5999104','0','4','115','5999108','0','0','0','0','0','0','0','0','0','2','0','0','0','0','0','0','Kruul - the enraged Mark of the Highlord goes on from that wait'),
('5999104','0','5','115','5999109','1','0','0','0','0','0','0','0','0','2','0','0','0','0','0','0','Kruul - the enraged Call from the Twisting Nether goes on from that wait'),
('5999104','0','6','0','1','0','0','0','0','0','0','0','50878','0','0','0','0','0','0','0','0','Kruul - yells "Tremble before the Legion\'s might!"');
DELETE FROM `creature_ai_scripts` WHERE `id`='5999105';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5999105','0','0','15','51166','2','0','0','6','0','4','48','0','0','0','0','0','0','0','0','0','Kruul - Mark of the Highlord on a random mana user'),
('5999105','0','1','15','51166','2','0','0','6','0','4','48','0','0','0','0','0','0','0','0','0','Kruul - Mark of the Highlord on a random mana user'),
('5999105','0','2','15','51166','2','0','0','6','0','4','48','0','0','0','0','0','0','0','0','0','Kruul - Mark of the Highlord on a random mana user');
DELETE FROM `creature_ai_scripts` WHERE `id`='5999106';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5999106','0','0','15','51170','16384','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Kruul - Call from the Twisting Nether');
DELETE FROM `creature_ai_scripts` WHERE `id`='5999107';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5999107','0','0','15','51174','16384','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Kruul - Void Bolt Volley');
DELETE FROM `creature_ai_scripts` WHERE `id`='5999108';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5999108','0','0','15','51166','2','0','0','6','0','4','48','0','0','0','0','0','0','0','0','0','Kruul - Mark of the Highlord on a random mana user'),
('5999108','0','1','15','51166','2','0','0','6','0','4','48','0','0','0','0','0','0','0','0','0','Kruul - Mark of the Highlord on a random mana user'),
('5999108','0','2','15','51166','2','0','0','6','0','4','48','0','0','0','0','0','0','0','0','0','Kruul - Mark of the Highlord on a random mana user');
DELETE FROM `creature_ai_scripts` WHERE `id`='5999109';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5999109','0','0','15','51170','16384','0','0','3','0','4','24','0','0','0','0','0','0','0','0','0','Kruul - Call from the Twisting Nether');
DELETE FROM `creature_ai_scripts` WHERE `id`='5999110';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5999110','0','0','15','51164','16384','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Kruul - Remorseless Strikes'),
('5999110','0','1','160','2','1','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','Kruul - the swing animation on his victim, as the C++ sends after the cast took');
DELETE FROM `creature_ai_scripts` WHERE `id`='5999601';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5999601','0','0','15','51103','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Unstable Magic Zone - Unstable Magic, the ground aura'),
('5999601','0','1','42','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Unstable Magic Zone - no melee'),
('5999601','0','2','43','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Unstable Magic Zone - no moving'),
('5999601','0','3','39','8140002','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','0','Unstable Magic Zone - dead after 8 s');
DELETE FROM `creature_ai_scripts` WHERE `id`='5999602';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5999602','0','0','31','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Unstable Magic Zone - the hit absorbed by the rule');
DELETE FROM `creature_ai_scripts` WHERE `id`='5999603';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5999603','0','0','15','51104','2','0','0','8','0','26','16','0','0','0','0','0','0','0','0','0','Unstable Magic Zone - Unstable Magic, the burst, at the player within 8 yd (soaked)'),
('5999603','0','1','31','0','0','0','0','8','0','26','16','0','0','0','0','0','0','0','0','0','Unstable Magic Zone - soaked: no more'),
('5999603','0','2','68','8140003','3','0','200','0','0','0','4','0','0','0','0','0','0','0','0','0','Unstable Magic Zone - nobody within 8 yd: a burst at every player within 200 yd');
DELETE FROM `creature_ai_scripts` WHERE `id`='5999901';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5999901','0','0','31','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Blood Raven - the hit absorbed by the rule');
DELETE FROM `creature_ai_scripts` WHERE `id`='6193901';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6193901','0','0','39','8140101','0','0','0','0','0','0','4','100','0','0','0','0','0','0','0','0','Keeper Gnarlmoon - the players within 100 yd are counted and given the Red Moon or the Blue Moon');
DELETE FROM `creature_ai_scripts` WHERE `id`='6193902';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6193902','0','0','15','51096','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Keeper Gnarlmoon - Worgen Dimension'),
('6193902','0','1','10','59998','60000','0','0','0','0','0','0','0','8140022','-1','2','-11123.232421875','-1849.593017578125','165.76600646972656','5.375','0','Keeper Gnarlmoon - a Blue Owl for a minute, into the fight'),
('6193902','0','2','10','59998','60000','0','0','0','0','0','0','0','8140022','-1','2','-11094.9443359375','-1827.3160400390625','165.76600646972656','5.375','0','Keeper Gnarlmoon - a Blue Owl for a minute, into the fight'),
('6193902','0','3','10','59997','60000','0','0','0','0','0','0','0','8140022','-1','2','-11101.0634765625','-1877.6090087890625','165.76600646972656','2.194000005722046','0','Keeper Gnarlmoon - a Red Owl for a minute, into the fight'),
('6193902','0','4','10','59997','60000','0','0','0','0','0','0','0','8140022','-1','2','-11073.060546875','-1855.1829833984375','165.76499938964844','2.194000005722046','0','Keeper Gnarlmoon - a Red Owl for a minute, into the fight');
DELETE FROM `creature_ai_scripts` WHERE `id`='6193903';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6193903','0','0','15','51096','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Keeper Gnarlmoon - Worgen Dimension'),
('6193903','0','1','10','59998','60000','0','0','0','0','0','0','0','8140022','-1','2','-11123.232421875','-1849.593017578125','165.76600646972656','5.375','0','Keeper Gnarlmoon - a Blue Owl for a minute, into the fight'),
('6193903','0','2','10','59998','60000','0','0','0','0','0','0','0','8140022','-1','2','-11094.9443359375','-1827.3160400390625','165.76600646972656','5.375','0','Keeper Gnarlmoon - a Blue Owl for a minute, into the fight'),
('6193903','0','3','10','59997','60000','0','0','0','0','0','0','0','8140022','-1','2','-11101.0634765625','-1877.6090087890625','165.76600646972656','2.194000005722046','0','Keeper Gnarlmoon - a Red Owl for a minute, into the fight'),
('6193903','0','4','10','59997','60000','0','0','0','0','0','0','0','8140022','-1','2','-11073.060546875','-1855.1829833984375','165.76499938964844','2.194000005722046','0','Keeper Gnarlmoon - a Red Owl for a minute, into the fight');
DELETE FROM `creature_ai_scripts` WHERE `id`='6193904';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6193904','0','0','14','51096','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Keeper Gnarlmoon - Worgen Dimension off');
DELETE FROM `creature_ai_scripts` WHERE `id`='6193905';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6193905','0','0','14','51096','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Keeper Gnarlmoon - Worgen Dimension off');
DELETE FROM `creature_ai_scripts` WHERE `id`='6194601';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6194601','0','0','188','2','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Incantagos - his list of watchers cleared'),
('6194601','0','1','10','59989','3600000','0','0','0','0','0','0','262144','8140013','-1','8','-20','0','0','0','0','Incantagos - a Manascale Ley-Seeker 20 yd south, watching him for an hour'),
('6194601','0','2','10','59989','3600000','0','0','0','0','0','0','262144','8140013','-1','8','20','0','0','0','0','Incantagos - a Manascale Ley-Seeker 20 yd north, watching him for an hour'),
('6194601','0','3','10','59989','3600000','0','0','0','0','0','0','262144','8140013','-1','8','0','20','0','0','0','Incantagos - a Manascale Ley-Seeker 20 yd west, watching him for an hour'),
('6194601','0','4','10','59989','3600000','0','0','0','0','0','0','262144','8140013','-1','8','0','-20','0','0','0','Incantagos - a Manascale Ley-Seeker 20 yd east, watching him for an hour'),
('6194601','0','5','14','51176','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Incantagos - Draconic Ley Charge off'),
('6194601','0','6','15','51176','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Incantagos - Draconic Ley Charge, a stack per watcher'),
('6194601','0','7','15','51176','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Incantagos - Draconic Ley Charge, a stack per watcher'),
('6194601','0','8','15','51176','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Incantagos - Draconic Ley Charge, a stack per watcher'),
('6194601','0','9','15','51176','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Incantagos - Draconic Ley Charge, a stack per watcher');
DELETE FROM `creature_ai_scripts` WHERE `id`='6194602';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6194602','0','0','188','2','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Incantagos - his list of watchers cleared'),
('6194602','0','1','68','8140001','2','59989','100','0','0','0','0','0','0','0','0','0','0','0','0','0','Incantagos - every Manascale Ley-Seeker within 100 yd gone'),
('6194602','0','2','10','59989','3600000','0','0','0','0','0','0','262144','8140013','-1','8','-20','0','0','0','0','Incantagos - a Manascale Ley-Seeker 20 yd south, watching him for an hour'),
('6194602','0','3','10','59989','3600000','0','0','0','0','0','0','262144','8140013','-1','8','20','0','0','0','0','Incantagos - a Manascale Ley-Seeker 20 yd north, watching him for an hour'),
('6194602','0','4','10','59989','3600000','0','0','0','0','0','0','262144','8140013','-1','8','0','20','0','0','0','Incantagos - a Manascale Ley-Seeker 20 yd west, watching him for an hour'),
('6194602','0','5','10','59989','3600000','0','0','0','0','0','0','262144','8140013','-1','8','0','-20','0','0','0','Incantagos - a Manascale Ley-Seeker 20 yd east, watching him for an hour'),
('6194602','0','6','14','51176','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Incantagos - Draconic Ley Charge off'),
('6194602','0','7','15','51176','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Incantagos - Draconic Ley Charge, a stack per watcher'),
('6194602','0','8','15','51176','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Incantagos - Draconic Ley Charge, a stack per watcher'),
('6194602','0','9','15','51176','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Incantagos - Draconic Ley Charge, a stack per watcher'),
('6194602','0','10','15','51176','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Incantagos - Draconic Ley Charge, a stack per watcher');
DELETE FROM `creature_ai_scripts` WHERE `id`='6194603';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6194603','0','0','0','1','0','0','0','0','0','0','0','52135','0','0','0','0','0','0','0','0','Incantagos - yells "What\'s this?! Intruders in my chamber..."');
DELETE FROM `creature_ai_scripts` WHERE `id`='6194604';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6194604','0','0','68','8140001','2','59989','100','0','0','0','0','0','0','0','0','0','0','0','0','0','Incantagos - every Manascale Ley-Seeker within 100 yd gone');
DELETE FROM `creature_ai_scripts` WHERE `id`='6194605';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6194605','0','0','56','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Incantagos - his guardians gone'),
('6194605','0','1','44','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Incantagos - phase 0 again (Reset: m_phase = 0)');
DELETE FROM `creature_ai_scripts` WHERE `id`='6194606';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6194606','0','0','18','10000','0','0','0','0','0','0','2','0','0','0','0','0','0','0','0','0','Manascale Ley-Seeker - gone in 10 s'),
('6194606','0','1','14','51176','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Incantagos - Draconic Ley Charge off'),
('6194606','0','2','68','8140014','7','0','0','0','0','0','4','0','0','1','0','0','0','0','0','0','Incantagos - a stack per living watcher of his list');
DELETE FROM `creature_ai_scripts` WHERE `id`='6194607';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6194607','0','0','0','2','0','0','0','0','0','0','0','52134','0','0','0','0','0','0','0','0','Incantagos - emotes "%s becomes vulnerable to attacks."'),
('6194607','0','1','39','8140015','0','0','0','0','0','0','4','100','0','0','0','0','0','0','0','0','Incantagos - phase 1 once the watcher\'s death is through (after I+6)');
DELETE FROM `creature_ai_scripts` WHERE `id`='6194608';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6194608','0','0','18','10000','0','0','0','0','0','0','2','0','0','0','0','0','0','0','0','0','Manascale Ley-Seeker - gone in 10 s'),
('6194608','0','1','14','51176','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Incantagos - Draconic Ley Charge off'),
('6194608','0','2','68','8140014','7','0','0','0','0','0','4','0','0','1','0','0','0','0','0','0','Incantagos - a stack per living watcher of his list'),
('6194608','0','3','39','8140016','0','0','0','0','0','0','4','100','0','0','0','0','0','0','0','0','Incantagos - no watcher left (1 s on, after the recount): vulnerable');
DELETE FROM `creature_ai_scripts` WHERE `id`='6194609';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6194609','0','0','0','1','0','0','0','0','0','0','0','52136','0','0','0','0','0','0','0','0','Incantagos - yells "You are more resilient than I thought..."'),
('6194609','0','1','44','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Incantagos - phase 2: under 40 %');
DELETE FROM `creature_ai_scripts` WHERE `id`='6194610';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6194610','0','0','15','51178','16384','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','Incantagos - Summon Manascale Ley-Seeker');
DELETE FROM `creature_ai_scripts` WHERE `id`='6194611';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6194611','0','0','15','51179','16384','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','Incantagos - Summon Manascale Whelps');
DELETE FROM `creature_ai_scripts` WHERE `id`='6194612';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6194612','0','0','15','51185','16384','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','Incantagos - Ley-Line Disturbance');
DELETE FROM `creature_ai_scripts` WHERE `id`='6194613';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6194613','0','0','15','51180','16384','0','0','0','0','4','24','0','0','0','0','0','0','0','0','0','Incantagos - Blizzard');
DELETE FROM `creature_ai_scripts` WHERE `id`='6194614';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6194614','0','0','15','51186','16384','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','Incantagos - Curse of Manascale');
DELETE FROM `creature_ai_scripts` WHERE `id`='6194615';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6194615','0','0','15','51181','16384','0','0','0','0','4','24','0','0','0','0','0','0','0','0','0','Incantagos - Gaze of Incantagos');
DELETE FROM `creature_ai_scripts` WHERE `id`='6194616';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6194616','0','0','39','8140017','8140018','0','0','0','0','0','0','75','25','0','0','0','0','0','0','0','Incantagos - Arcane Missiles (3 in 4) or Guided Ley-Beam');
DELETE FROM `creature_ai_scripts` WHERE `id`='6194620';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6194620','0','0','0','2','0','0','0','0','0','0','0','52133','0','0','0','0','0','0','0','0','Incantagos - emotes "%s begins to siphon off the magical affinity\'s power."'),
('6194620','0','1','15','51187','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Incantagos - Targeted Arcane Channeling at the Crystal Affinity');
DELETE FROM `creature_ai_scripts` WHERE `id`='6194621';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6194621','0','0','0','2','0','0','0','0','0','0','0','52133','0','0','0','0','0','0','0','0','Incantagos - emotes "%s begins to siphon off the magical affinity\'s power."'),
('6194621','0','1','15','51187','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Incantagos - Targeted Arcane Channeling at the Red Affinity');
DELETE FROM `creature_ai_scripts` WHERE `id`='6194622';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6194622','0','0','0','2','0','0','0','0','0','0','0','52133','0','0','0','0','0','0','0','0','Incantagos - emotes "%s begins to siphon off the magical affinity\'s power."'),
('6194622','0','1','15','51187','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Incantagos - Targeted Arcane Channeling at the Green Affinity');
DELETE FROM `creature_ai_scripts` WHERE `id`='6194623';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6194623','0','0','0','2','0','0','0','0','0','0','0','52133','0','0','0','0','0','0','0','0','Incantagos - emotes "%s begins to siphon off the magical affinity\'s power."'),
('6194623','0','1','15','51187','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Incantagos - Targeted Arcane Channeling at the Blue Affinity');
DELETE FROM `creature_ai_scripts` WHERE `id`='6194624';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6194624','0','0','0','2','0','0','0','0','0','0','0','52133','0','0','0','0','0','0','0','0','Incantagos - emotes "%s begins to siphon off the magical affinity\'s power."'),
('6194624','0','1','15','51187','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Incantagos - Targeted Arcane Channeling at the Black Affinity');
DELETE FROM `creature_ai_scripts` WHERE `id`='6194625';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6194625','0','0','0','2','0','0','0','0','0','0','0','52133','0','0','0','0','0','0','0','0','Incantagos - emotes "%s begins to siphon off the magical affinity\'s power."'),
('6194625','0','1','15','51187','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Incantagos - Targeted Arcane Channeling at the Mana Affinity');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195101';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195101','0','0','15','51100','16384','0','0','0','141','136','24','0','0','0','0','0','0','0','0','8140176','Anomalus - Arcane Overload at the first eligible player in threat order'),
('6195101','0','1','115','6195101','15000','0','0','0','0','0','0','0','30','0','8','0','0','0','0','0','Anomalus - Arcane Overload took: the next in 15 s scaled by his health, at least 30 %');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195102';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195102','0','0','15','51102','16384','0','0','0','141','136','24','0','0','0','0','0','0','0','0','10814003','Anomalus - Unstable Magic at the first eligible player in threat order'),
('6195102','0','1','115','6195102','24000','0','0','0','0','0','0','0','30','0','8','0','0','0','0','0','Anomalus - Unstable Magic took: the next in 24 s scaled by his health, at least 30 %');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195103';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195103','0','0','15','51107','16384','0','0','0','141','136','24','0','0','0','0','0','0','0','0','8140176','Anomalus - Arcane Prison at the first eligible player in threat order'),
('6195103','0','1','115','6195103','9000','0','0','0','0','0','0','0','30','0','8','0','0','0','0','0','Anomalus - Arcane Prison took: the next in 9 s scaled by his health, at least 30 %');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195801';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195801','0','0','15','51109','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Guardian\'s Ire, a stack'),
('6195801','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','8140155','Echo of Medivh - Medivh\'s Fury once four stacks of Guardian\'s Ire hold');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195802';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195802','0','0','15','51109','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Guardian\'s Ire, a stack'),
('6195802','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','8140155','Echo of Medivh - Medivh\'s Fury once four stacks of Guardian\'s Ire hold');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195803';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195803','0','0','15','51109','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Guardian\'s Ire, a stack'),
('6195803','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','8140155','Echo of Medivh - Medivh\'s Fury once four stacks of Guardian\'s Ire hold');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195804';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195804','0','0','15','51109','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Guardian\'s Ire, a stack'),
('6195804','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','8140155','Echo of Medivh - Medivh\'s Fury once four stacks of Guardian\'s Ire hold');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195805';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195805','0','0','15','51109','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Guardian\'s Ire, a stack'),
('6195805','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','8140155','Echo of Medivh - Medivh\'s Fury once four stacks of Guardian\'s Ire hold');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195806';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195806','0','0','15','51109','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Guardian\'s Ire, a stack'),
('6195806','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','8140155','Echo of Medivh - Medivh\'s Fury once four stacks of Guardian\'s Ire hold');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195807';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195807','0','0','15','51109','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Guardian\'s Ire, a stack'),
('6195807','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','8140155','Echo of Medivh - Medivh\'s Fury once four stacks of Guardian\'s Ire hold');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195808';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195808','0','0','15','51109','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Guardian\'s Ire, a stack'),
('6195808','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','8140155','Echo of Medivh - Medivh\'s Fury once four stacks of Guardian\'s Ire hold');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195809';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195809','0','0','15','51109','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Guardian\'s Ire, a stack'),
('6195809','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','8140155','Echo of Medivh - Medivh\'s Fury once four stacks of Guardian\'s Ire hold');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195810';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195810','0','0','15','51109','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Guardian\'s Ire, a stack'),
('6195810','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','8140155','Echo of Medivh - Medivh\'s Fury once four stacks of Guardian\'s Ire hold');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195811';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195811','0','0','15','51109','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Guardian\'s Ire, a stack'),
('6195811','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','8140155','Echo of Medivh - Medivh\'s Fury once four stacks of Guardian\'s Ire hold');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195812';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195812','0','0','15','51109','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Guardian\'s Ire, a stack'),
('6195812','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','8140155','Echo of Medivh - Medivh\'s Fury once four stacks of Guardian\'s Ire hold');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195813';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195813','0','0','15','51109','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Guardian\'s Ire, a stack'),
('6195813','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','8140155','Echo of Medivh - Medivh\'s Fury once four stacks of Guardian\'s Ire hold');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195814';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195814','0','0','15','51109','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Guardian\'s Ire, a stack'),
('6195814','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','8140155','Echo of Medivh - Medivh\'s Fury once four stacks of Guardian\'s Ire hold');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195815';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195815','0','0','15','51109','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Guardian\'s Ire, a stack'),
('6195815','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','8140155','Echo of Medivh - Medivh\'s Fury once four stacks of Guardian\'s Ire hold');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195816';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195816','0','0','15','51109','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Guardian\'s Ire, a stack'),
('6195816','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','8140155','Echo of Medivh - Medivh\'s Fury once four stacks of Guardian\'s Ire hold');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195817';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195817','0','0','15','51109','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Guardian\'s Ire, a stack'),
('6195817','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','8140155','Echo of Medivh - Medivh\'s Fury once four stacks of Guardian\'s Ire hold');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195818';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195818','0','0','15','51109','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Guardian\'s Ire, a stack'),
('6195818','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','8140155','Echo of Medivh - Medivh\'s Fury once four stacks of Guardian\'s Ire hold');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195819';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195819','0','0','15','51109','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Guardian\'s Ire, a stack'),
('6195819','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','8140155','Echo of Medivh - Medivh\'s Fury once four stacks of Guardian\'s Ire hold');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195820';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195820','0','0','15','51109','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Guardian\'s Ire, a stack'),
('6195820','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','8140155','Echo of Medivh - Medivh\'s Fury once four stacks of Guardian\'s Ire hold');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195821';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195821','0','0','15','51109','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Guardian\'s Ire, a stack'),
('6195821','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','8140155','Echo of Medivh - Medivh\'s Fury once four stacks of Guardian\'s Ire hold');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195822';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195822','0','0','15','51109','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Guardian\'s Ire, a stack'),
('6195822','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','8140155','Echo of Medivh - Medivh\'s Fury once four stacks of Guardian\'s Ire hold');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195823';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195823','0','0','15','51109','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Guardian\'s Ire, a stack'),
('6195823','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','8140155','Echo of Medivh - Medivh\'s Fury once four stacks of Guardian\'s Ire hold');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195824';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195824','0','0','15','51109','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Guardian\'s Ire, a stack'),
('6195824','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','8140155','Echo of Medivh - Medivh\'s Fury once four stacks of Guardian\'s Ire hold');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195825';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195825','0','0','15','51109','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Guardian\'s Ire, a stack'),
('6195825','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','8140155','Echo of Medivh - Medivh\'s Fury once four stacks of Guardian\'s Ire hold');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195826';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195826','0','0','15','51109','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Guardian\'s Ire, a stack'),
('6195826','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','8140155','Echo of Medivh - Medivh\'s Fury once four stacks of Guardian\'s Ire hold');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195827';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195827','0','0','15','51109','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Guardian\'s Ire, a stack'),
('6195827','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','8140155','Echo of Medivh - Medivh\'s Fury once four stacks of Guardian\'s Ire hold');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195828';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195828','0','0','15','51109','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Guardian\'s Ire, a stack'),
('6195828','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','8140155','Echo of Medivh - Medivh\'s Fury once four stacks of Guardian\'s Ire hold');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195829';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195829','0','0','15','51109','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Guardian\'s Ire, a stack'),
('6195829','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','8140155','Echo of Medivh - Medivh\'s Fury once four stacks of Guardian\'s Ire hold');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195830';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195830','0','0','15','51109','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Guardian\'s Ire, a stack'),
('6195830','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','8140155','Echo of Medivh - Medivh\'s Fury once four stacks of Guardian\'s Ire hold');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195831';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195831','0','0','15','51109','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Guardian\'s Ire, a stack'),
('6195831','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','8140155','Echo of Medivh - Medivh\'s Fury once four stacks of Guardian\'s Ire hold');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195832';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195832','0','0','15','51109','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Guardian\'s Ire, a stack'),
('6195832','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','8140155','Echo of Medivh - Medivh\'s Fury once four stacks of Guardian\'s Ire hold');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195833';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195833','0','0','15','51109','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Guardian\'s Ire, a stack'),
('6195833','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','8140155','Echo of Medivh - Medivh\'s Fury once four stacks of Guardian\'s Ire hold');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195834';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195834','0','0','15','51109','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Guardian\'s Ire, a stack'),
('6195834','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','8140155','Echo of Medivh - Medivh\'s Fury once four stacks of Guardian\'s Ire hold');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195835';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195835','0','0','15','51109','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Guardian\'s Ire, a stack'),
('6195835','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','8140155','Echo of Medivh - Medivh\'s Fury once four stacks of Guardian\'s Ire hold');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195836';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195836','0','0','15','51109','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Guardian\'s Ire, a stack'),
('6195836','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','8140155','Echo of Medivh - Medivh\'s Fury once four stacks of Guardian\'s Ire hold');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195837';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195837','0','0','15','51109','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Guardian\'s Ire, a stack'),
('6195837','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','8140155','Echo of Medivh - Medivh\'s Fury once four stacks of Guardian\'s Ire hold');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195838';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195838','0','0','15','51109','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Guardian\'s Ire, a stack'),
('6195838','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','8140155','Echo of Medivh - Medivh\'s Fury once four stacks of Guardian\'s Ire hold');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195839';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195839','0','0','15','51109','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Guardian\'s Ire, a stack'),
('6195839','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','8140155','Echo of Medivh - Medivh\'s Fury once four stacks of Guardian\'s Ire hold');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195840';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195840','0','0','15','51109','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Guardian\'s Ire, a stack'),
('6195840','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','8140155','Echo of Medivh - Medivh\'s Fury once four stacks of Guardian\'s Ire hold');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195841';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195841','0','0','15','51109','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Guardian\'s Ire, a stack'),
('6195841','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','8140155','Echo of Medivh - Medivh\'s Fury once four stacks of Guardian\'s Ire hold');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195842';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195842','0','0','15','51109','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Guardian\'s Ire, a stack'),
('6195842','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','8140155','Echo of Medivh - Medivh\'s Fury once four stacks of Guardian\'s Ire hold');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195843';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195843','0','0','15','51109','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Guardian\'s Ire, a stack'),
('6195843','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','8140155','Echo of Medivh - Medivh\'s Fury once four stacks of Guardian\'s Ire hold');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195844';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195844','0','0','15','51109','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Guardian\'s Ire, a stack'),
('6195844','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','8140155','Echo of Medivh - Medivh\'s Fury once four stacks of Guardian\'s Ire hold');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195845';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195845','0','0','15','51109','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Guardian\'s Ire, a stack'),
('6195845','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','8140155','Echo of Medivh - Medivh\'s Fury once four stacks of Guardian\'s Ire hold');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195846';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195846','0','0','15','51109','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Guardian\'s Ire, a stack'),
('6195846','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','8140155','Echo of Medivh - Medivh\'s Fury once four stacks of Guardian\'s Ire hold');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195847';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195847','0','0','15','51109','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Guardian\'s Ire, a stack'),
('6195847','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','8140155','Echo of Medivh - Medivh\'s Fury once four stacks of Guardian\'s Ire hold');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195848';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195848','0','0','15','51109','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Guardian\'s Ire, a stack'),
('6195848','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','8140155','Echo of Medivh - Medivh\'s Fury once four stacks of Guardian\'s Ire hold');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195849';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195849','0','0','15','51109','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Guardian\'s Ire, a stack'),
('6195849','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','8140155','Echo of Medivh - Medivh\'s Fury once four stacks of Guardian\'s Ire hold');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195850';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195850','0','0','15','51109','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Guardian\'s Ire, a stack'),
('6195850','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','8140155','Echo of Medivh - Medivh\'s Fury once four stacks of Guardian\'s Ire hold');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195851';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195851','0','0','15','51109','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Guardian\'s Ire, a stack'),
('6195851','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','8140155','Echo of Medivh - Medivh\'s Fury once four stacks of Guardian\'s Ire hold');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195852';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195852','0','0','15','51109','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Guardian\'s Ire, a stack'),
('6195852','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','8140155','Echo of Medivh - Medivh\'s Fury once four stacks of Guardian\'s Ire hold');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195853';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195853','0','0','15','51109','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Guardian\'s Ire, a stack'),
('6195853','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','8140155','Echo of Medivh - Medivh\'s Fury once four stacks of Guardian\'s Ire hold');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195854';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195854','0','0','15','51109','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Guardian\'s Ire, a stack'),
('6195854','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','8140155','Echo of Medivh - Medivh\'s Fury once four stacks of Guardian\'s Ire hold');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195855';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195855','0','0','15','51109','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Guardian\'s Ire, a stack'),
('6195855','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','8140155','Echo of Medivh - Medivh\'s Fury once four stacks of Guardian\'s Ire hold');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195856';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195856','0','0','15','51109','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Guardian\'s Ire, a stack'),
('6195856','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','8140155','Echo of Medivh - Medivh\'s Fury once four stacks of Guardian\'s Ire hold');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195857';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195857','0','0','15','51109','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Guardian\'s Ire, a stack'),
('6195857','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','8140155','Echo of Medivh - Medivh\'s Fury once four stacks of Guardian\'s Ire hold');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195861';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195861','0','0','10','59995','30000','0','0','0','0','0','0','0','0','-1','10','0','0','0','0','0','Echo of Medivh - an Unstoppable Infernal beside him');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195862';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195862','0','0','15','51125','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Shadowform'),
('6195862','0','1','44','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Echo of Medivh - phase 1: Shadowform'),
('6195862','0','2','10','59995','30000','0','0','0','0','0','0','0','0','-1','10','0','0','0','0','0','Echo of Medivh - an Unstoppable Infernal beside him');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195863';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195863','0','0','15','8269','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Enrage'),
('6195863','0','1','15','51110','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Echo of Medivh - Medivh\'s Fury'),
('6195863','0','2','10','59995','30000','0','0','0','0','0','0','0','0','-1','10','0','0','0','0','0','Echo of Medivh - an Unstoppable Infernal beside him');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195864';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195864','0','0','10','59994','30000','0','0','0','0','0','0','0','0','-1','10','0','0','0','0','0','Echo of Medivh - a Shade of Medivh beside him');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195865';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195865','0','0','15','51111','16384','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Echo of Medivh - Gaze of the Guardian');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195866';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195866','0','0','39','8140011','8140012','8140010','0','0','0','0','0','43','43','14','0','0','0','0','0','0','Echo of Medivh - one of seven: three fire, three arcane, the bolt');
DELETE FROM `creature_ai_scripts` WHERE `id`='6195867';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6195867','0','0','44','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Echo of Medivh - phase 0 again');
DELETE FROM `creature_ai_scripts` WHERE `id`='8140217';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('8140217','0','2','65','8140102','1','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','the King - a King\'s Fury under way'),
('8140217','0','1','15','51229','16384','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','the King - King\'s Fury at himself'),
('8140217','0','0','5','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','the King - his cast cut, whatever the King\'s Fury does next'),
('8140217','0','3','65','8140102','0','1','2','0','0','0','0','0','0','0','0','0','0','0','0','0','the King - one King\'s Fury less');
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='59973' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='59991' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='59996' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='61939' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='61951' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='61958' AND `patch`='0';
UPDATE `creature_template` SET `ai_name` = 'EventAI' WHERE `ai_name` = '' AND `entry` IN (59967, 59968, 59970, 59971, 59981, 59999, 61946);
