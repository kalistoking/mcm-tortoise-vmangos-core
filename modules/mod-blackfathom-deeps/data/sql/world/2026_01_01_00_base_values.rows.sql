-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
DELETE FROM `conditions` WHERE `condition_entry` IN (10048003,10048010,10048011,10048012,10048013,10048014,10048025,10048026,10048027,10048028);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(10048003,-1,43001,8506,0,0,0),
(10048010,1071,0,4832,0,0,0),
(10048011,-1,116,10048010,0,0,0),
(10048012,1080,10048011,533,2,1,1),
(10048013,-1,229213,10048012,0,0,0),
(10048014,-1,10048013,8506,0,0,0),
(10048025,-1,807003,229561,0,0,0),
(10048026,-1,807003,531080,0,0,0),
(10048027,-1,35023,531413,0,0,0),
(10048028,1,51187,-1,0,0,3);
DELETE FROM `creature_ai_events` WHERE `id` IN (6253001,6253002,6253003,6253004,6253005,6253006,6253007,6253008,6253009,6253010);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(6253001,62530,329152,1,0,100,129,1000,1000,1000,1000,4800101,0,0,'Velthelaxx the Defiler - idle: the beam on Woji, 1 s after a reset, again 1 s after it went off'),
(6253002,62530,999,38,0,100,128,0,0,0,0,4800101,0,0,'Velthelaxx the Defiler - evade + 1 s (armed by 6253008): the beam, out of combat'),
(6253003,62530,0,4,0,100,0,0,0,0,0,4800102,0,0,'Velthelaxx the Defiler - aggro: beam off, aggro line (velt:59-64)'),
(6253004,62530,10048025,0,0,100,129,100,100,100,100,4800103,0,0,'Velthelaxx the Defiler - below 50 %: the half-health line, once (velt:85-89)'),
(6253005,62530,10048026,0,0,100,141,100,100,100,100,4800104,0,0,'Velthelaxx the Defiler - below 50 %: Howl of Terror, tried every update until it lands (velt:91-95)'),
(6253006,62530,10048027,0,0,100,141,100,100,100,100,4800105,0,0,'Velthelaxx the Defiler - below 20 %: Enrage, tried every update until it lands (velt:98-104)'),
(6253007,62530,0,0,0,100,141,1000,1000,16000,19000,4800106,0,0,'Velthelaxx the Defiler - Mind Flay: 1 s, then 16-19 s after each cast that lands (velt:107-116)'),
(6253008,62530,0,7,0,100,0,0,0,0,0,4800107,0,0,'Velthelaxx the Defiler - evade: Reset (data 0-3), the beam in 1 s'),
(6253009,62530,0,11,0,100,1,0,0,0,0,4800108,0,0,'Velthelaxx the Defiler - spawned: Reset (data 0-3)'),
(6253010,62530,0,6,0,100,0,0,0,0,0,4800109,0,0,'Velthelaxx the Defiler - death: beam off, death line (velt:66-70)');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (4800101,4800102,4800103,4800104,4800105,4800106,4800107,4800108,4800109);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(4800101,0,0,2,20,0,1,0,2589822,0,11,24,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - channel object = Woji (no Woji: nothing)'),
(4800101,0,1,2,144,51187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - channel spell = 51187'),
(4800101,0,2,74,51187,0,1,0,2589822,0,11,18,0,0,0,0,0,0,0,0,10048028,'Velthelaxx the Defiler - 51187 on Woji, Velthelaxx its caster, if Woji has none'),
(4800101,0,3,114,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 0 = 1: the beam is on'),
(4800102,0,0,2,20,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - channel object cleared (low half)'),
(4800102,0,1,2,21,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - channel object cleared (high half)'),
(4800102,0,2,2,144,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - channel spell cleared'),
(4800102,0,3,14,51187,0,0,0,2589822,0,11,18,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - Woji\'s 51187 off'),
(4800102,0,4,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 0 = 0: the beam is off'),
(4800102,0,5,115,6253002,86400000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - the evade beam pushed off a day: a pull inside its second does not keep it for the next evade'),
(4800102,0,6,0,0,0,0,0,0,0,0,0,6253001,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - The power of Elune shall be mine!'),
(4800103,0,0,0,0,0,0,0,0,0,0,0,6253002,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - Behold the power of Velthelaxx!'),
(4800103,0,1,114,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 1 = 1: said'),
(4800104,0,0,15,5484,0,0,0,0,0,1,8,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - Howl of Terror at the victim; the rest only once it lands'),
(4800104,0,1,114,2,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 2 = 1: Howl done'),
(4800105,0,0,15,8269,0,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - Enrage on himself; the rest only once it lands'),
(4800105,0,1,114,3,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 3 = 1: Enrage done'),
(4800106,0,0,15,18807,0,0,0,0,0,1,8,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - Mind Flay at the victim'),
(4800107,0,0,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 0 = 0 (Reset)'),
(4800107,0,1,114,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 1 = 0 (Reset)'),
(4800107,0,2,114,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 2 = 0 (Reset)'),
(4800107,0,3,114,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 3 = 0 (Reset)'),
(4800107,0,4,115,6253002,1000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - the beam 1 s into the evade (Reset: m_idleChannelTimer = 1 s)'),
(4800108,0,0,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 0 = 0 (Reset)'),
(4800108,0,1,114,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 1 = 0 (Reset)'),
(4800108,0,2,114,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 2 = 0 (Reset)'),
(4800108,0,3,114,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 3 = 0 (Reset)'),
(4800109,0,0,2,20,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - channel object cleared (low half)'),
(4800109,0,1,2,21,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - channel object cleared (high half)'),
(4800109,0,2,2,144,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - channel spell cleared'),
(4800109,0,3,14,51187,0,0,0,2589822,0,11,18,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - Woji\'s 51187 off'),
(4800109,0,4,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 0 = 0: the beam is off'),
(4800109,0,5,0,0,0,0,0,0,0,0,0,6253003,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - I serve in death?');
DELETE FROM `gameobject_scripts` WHERE `id` IN (32686);
INSERT INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(32686,0,0,10,12876,0,0,0,0,0,0,0,0,0,-1,7,-782.2100219726562,-63.2599983215332,-42.43000030517578,2.359999895095825,48004,'Fathom Stone - Baron Aquanis summoned'),
(32686,0,1,37,12,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,48004,'Fathom Stone - slot 12 = 1: Aquanis in progress');
DELETE FROM `gameobject_spawn_state` WHERE (`guid`=32682 AND `ord`=0);
INSERT INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
(32682,0,48003,0,0,0,0,0,'Portal of Aku\'mai: open at spawn once the shrine and Kelris are done (OnObjectCreate)');
DELETE FROM `gameobject_use_generic_script` WHERE (`entry`=21118 AND `script_id`=4800101) OR (`entry`=21119 AND `script_id`=4800101) OR (`entry`=21120 AND `script_id`=4800101) OR (`entry`=21121 AND `script_id`=4800101);
INSERT INTO `gameobject_use_generic_script` (`entry`,`script_id`,`condition_id`,`flags`,`comment`) VALUES
(21118,4800101,10048003,2,'Fire of Aku\'mai: lit, a wave, once Kelris is done (go_fire_of_akumai OnUse returns true)'),
(21119,4800101,10048003,2,'Fire of Aku\'mai: lit, a wave, once Kelris is done (go_fire_of_akumai OnUse returns true)'),
(21120,4800101,10048003,2,'Fire of Aku\'mai: lit, a wave, once Kelris is done (go_fire_of_akumai OnUse returns true)'),
(21121,4800101,10048003,2,'Fire of Aku\'mai: lit, a wave, once Kelris is done (go_fire_of_akumai OnUse returns true)');
DELETE FROM `generic_scripts` WHERE `id` IN (4800101,4800102,4800103,4800104,4800105,4800106,4800107,4800108);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(4800101,0,0,80,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Fire of Aku\'mai - lit (SetGoState ACTIVE)'),
(4800101,0,1,4,9,16,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Fire of Aku\'mai - No Interact'),
(4800101,0,2,37,11,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Fire of Aku\'mai - slot 11 = 1: the shrine in progress'),
(4800101,0,3,37,13,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Fire of Aku\'mai - slot 13 += 1: the fires lit (the C++ m_uiShrinesLit)'),
(4800101,0,4,113,4800102,3000,3000,0,0,0,0,0,0,0,0,0,0,0,0,0,14351,'Fire of Aku\'mai - fire 1: wave 1 in 3 s (m_uiSpawnMobsTimer[0])'),
(4800101,0,5,113,4800103,3000,3000,0,0,0,0,0,0,0,0,0,0,0,0,0,48007,'Fire of Aku\'mai - fire 2: wave 2 in 3 s (m_uiSpawnMobsTimer[1])'),
(4800101,0,6,113,4800104,3000,3000,0,0,0,0,0,0,0,0,0,0,0,0,0,48008,'Fire of Aku\'mai - fire 3: wave 3 in 3 s (m_uiSpawnMobsTimer[2])'),
(4800101,0,7,113,4800105,3000,3000,0,0,0,0,0,0,0,0,0,0,0,0,0,48009,'Fire of Aku\'mai - fire 4: wave 4 in 3 s (m_uiSpawnMobsTimer[3])'),
(4800101,0,8,113,4800107,5000,5000,0,0,0,0,0,0,0,0,0,0,0,0,0,48009,'Fire of Aku\'mai - fire 4: the end checked in 5 s, then each second (m_uiCheckEventEnd; before the 4th fire IsWaveEventFinished is false)'),
(4800102,0,0,10,4825,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.948974609375,-174.41299438476562,-25.8700008392334,3.0899999141693115,0,'Twilight Lord Kelris - wave 1: Aku\'mai Snapjaw at 0'),
(4800102,0,1,10,4825,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.8880004882812,-164.23800659179688,-25.8700008392334,3.0899999141693115,0,'Twilight Lord Kelris - wave 1: Aku\'mai Snapjaw at 1'),
(4800102,0,2,10,4825,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.8590087890625,-153.927001953125,-25.8799991607666,6.269999980926514,0,'Twilight Lord Kelris - wave 1: Aku\'mai Snapjaw at 5'),
(4800102,0,3,10,4825,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.875,-164.08900451660156,-25.8700008392334,6.269999980926514,0,'Twilight Lord Kelris - wave 1: Aku\'mai Snapjaw at 4'),
(4800103,0,0,10,4978,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.8880004882812,-164.23800659179688,-25.8700008392334,3.0899999141693115,0,'Twilight Lord Kelris - wave 2: Aku\'mai Servant at 1'),
(4800103,0,1,10,4978,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.875,-164.08900451660156,-25.8700008392334,6.269999980926514,0,'Twilight Lord Kelris - wave 2: Aku\'mai Servant at 4'),
(4800104,0,0,10,4815,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.948974609375,-174.41299438476562,-25.8700008392334,3.0899999141693115,0,'Twilight Lord Kelris - wave 3: Murkshallow Snapclaw at 0'),
(4800104,0,1,10,4815,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.9509887695312,-153.91099548339844,-25.8799991607666,3.0899999141693115,0,'Twilight Lord Kelris - wave 3: Murkshallow Snapclaw at 2'),
(4800104,0,2,10,4815,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.781982421875,-174.3520050048828,-25.8700008392334,6.269999980926514,0,'Twilight Lord Kelris - wave 3: Murkshallow Snapclaw at 3'),
(4800104,0,3,10,4815,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.875,-164.08900451660156,-25.8700008392334,6.269999980926514,0,'Twilight Lord Kelris - wave 3: Murkshallow Snapclaw at 4'),
(4800105,0,0,10,4977,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.948974609375,-176.91299438476562,-25.8700008392334,3.0899999141693115,0,'Twilight Lord Kelris - wave 4: Murkshallow Softshell at 0'),
(4800105,0,1,10,4977,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.948974609375,-174.41299438476562,-25.8700008392334,3.0899999141693115,0,'Twilight Lord Kelris - wave 4: Murkshallow Softshell at 0'),
(4800105,0,2,10,4977,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.8880004882812,-164.23800659179688,-25.8700008392334,3.0899999141693115,0,'Twilight Lord Kelris - wave 4: Murkshallow Softshell at 1'),
(4800105,0,3,10,4977,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.9509887695312,-153.91099548339844,-25.8799991607666,3.0899999141693115,0,'Twilight Lord Kelris - wave 4: Murkshallow Softshell at 2'),
(4800105,0,4,10,4977,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.781982421875,-174.3520050048828,-25.8700008392334,6.269999980926514,0,'Twilight Lord Kelris - wave 4: Murkshallow Softshell at 3'),
(4800105,0,5,10,4977,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.875,-164.08900451660156,-25.8700008392334,6.269999980926514,0,'Twilight Lord Kelris - wave 4: Murkshallow Softshell at 4'),
(4800105,0,6,10,4977,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.8590087890625,-156.427001953125,-25.8799991607666,6.269999980926514,0,'Twilight Lord Kelris - wave 4: Murkshallow Softshell at 5'),
(4800105,0,7,10,4977,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.8590087890625,-153.927001953125,-25.8799991607666,6.269999980926514,0,'Twilight Lord Kelris - wave 4: Murkshallow Softshell at 5'),
(4800106,0,0,25,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Blackfathom wave - walks (SetWalk(true))'),
(4800106,0,1,15,7741,2,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Blackfathom wave - Summoned Demon (visual)'),
(4800106,0,2,34,0,0,0,0,0,0,0,0,0,0,0,0,-818.8319702148438,-155.5760040283203,-25.792299270629883,0,0,'Blackfathom wave - home = Kelris\'s respawn point, o 0'),
(4800106,0,3,114,0,4832,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Blackfathom wave - data 0 = 4832: one of the shrine\'s (m_lWaveMobsGUIDList)'),
(4800106,0,4,49,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Blackfathom wave - SetInCombatWithZone'),
(4800107,0,0,87,0,0,0,0,32682,0,14,16,0,0,0,0,0,0,0,0,10048014,'Shrine of Aku\'mai - no wave mob alive, the portal opened by a script this session: shut (ResetDoorOrButton)'),
(4800107,0,1,12,32682,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,10048014,'Shrine of Aku\'mai - no wave mob alive, the portal open (OnObjectCreate after a load): shut (DoUseDoorOrButton toggles)'),
(4800107,0,2,11,32682,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,10048014,'Shrine of Aku\'mai - no wave mob alive, the portal shut: the Portal of Aku\'mai opens (DoUseDoorOrButton)'),
(4800107,0,3,37,11,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,10048013,'Shrine of Aku\'mai - no wave mob alive: slot 11 = 3, the shrine done'),
(4800107,0,4,113,4800107,1000,1000,0,0,0,0,0,0,0,0,0,0,0,0,0,229213,'Shrine of Aku\'mai - still in progress: again in 1 s'),
(4800108,0,0,37,12,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Baron Aquanis - dead: slot 12 = 3 (OnCreatureDeath)');
DELETE FROM `instance_data_slot` WHERE (`map`=48 AND `slot`=10) OR (`map`=48 AND `slot`=11) OR (`map`=48 AND `slot`=12) OR (`map`=48 AND `slot`=13);
INSERT INTO `instance_data_slot` (`map`,`slot`,`flags`,`name`) VALUES
(48,10,17,'Twilight Lord Kelris (TYPE_KELRIS)'),
(48,11,17,'the shrine (TYPE_SHRINE)'),
(48,12,17,'Baron Aquanis (TYPE_AQUANIS)'),
(48,13,4,'fires lit (m_uiShrinesLit, not saved)');
DELETE FROM `instance_hook_script` WHERE (`map`=48 AND `event`=1 AND `entry`=12876 AND `script_id`=4800108);
INSERT INTO `instance_hook_script` (`map`,`event`,`entry`,`script_id`,`condition_id`,`comment`) VALUES
(48,1,12876,4800108,0,'Baron Aquanis: dead -> slot 12 = 3 (OnCreatureDeath; the rows\' store only)');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(229213,34,11,1,0,0,0),
(229561,1071,1,0,0,0,2),
(35023,1041,19,2,0,0,2),
(48007,34,13,2,0,0,0),
(48009,34,13,4,0,0,0),
(531080,1071,2,0,0,0,2),
(531413,1071,3,0,0,0,2),
(807003,1041,49,2,0,0,2);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (62530) AND `ai_name`='';
DELETE FROM `conditions` WHERE `condition_entry` IN (10048003,10048010,10048011,10048012,10048013,10048014,10048025,10048026,10048027,10048028);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(10048003,-1,43001,8506,0,0,0),
(10048010,1071,0,4832,0,0,0),
(10048011,-1,116,10048010,0,0,0),
(10048012,1080,10048011,533,2,1,1),
(10048013,-1,229213,10048012,0,0,0),
(10048014,-1,10048013,8506,0,0,0),
(10048025,-1,807003,229561,0,0,0),
(10048026,-1,807003,531080,0,0,0),
(10048027,-1,35023,531413,0,0,0),
(10048028,1,51187,-1,0,0,3);
DELETE FROM `creature_ai_events` WHERE `id` IN (6253001,6253002,6253003,6253004,6253005,6253006,6253007,6253008,6253009,6253010);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(6253001,62530,329152,1,0,100,129,1000,1000,1000,1000,4800101,0,0,'Velthelaxx the Defiler - idle: the beam on Woji, 1 s after a reset, again 1 s after it went off'),
(6253002,62530,999,38,0,100,128,0,0,0,0,4800101,0,0,'Velthelaxx the Defiler - evade + 1 s (armed by 6253008): the beam, out of combat'),
(6253003,62530,0,4,0,100,0,0,0,0,0,4800102,0,0,'Velthelaxx the Defiler - aggro: beam off, aggro line (velt:59-64)'),
(6253004,62530,10048025,0,0,100,129,100,100,100,100,4800103,0,0,'Velthelaxx the Defiler - below 50 %: the half-health line, once (velt:85-89)'),
(6253005,62530,10048026,0,0,100,141,100,100,100,100,4800104,0,0,'Velthelaxx the Defiler - below 50 %: Howl of Terror, tried every update until it lands (velt:91-95)'),
(6253006,62530,10048027,0,0,100,141,100,100,100,100,4800105,0,0,'Velthelaxx the Defiler - below 20 %: Enrage, tried every update until it lands (velt:98-104)'),
(6253007,62530,0,0,0,100,141,1000,1000,16000,19000,4800106,0,0,'Velthelaxx the Defiler - Mind Flay: 1 s, then 16-19 s after each cast that lands (velt:107-116)'),
(6253008,62530,0,7,0,100,0,0,0,0,0,4800107,0,0,'Velthelaxx the Defiler - evade: Reset (data 0-3), the beam in 1 s'),
(6253009,62530,0,11,0,100,1,0,0,0,0,4800108,0,0,'Velthelaxx the Defiler - spawned: Reset (data 0-3)'),
(6253010,62530,0,6,0,100,0,0,0,0,0,4800109,0,0,'Velthelaxx the Defiler - death: beam off, death line (velt:66-70)');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (4800101,4800102,4800103,4800104,4800105,4800106,4800107,4800108,4800109);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(4800101,0,0,2,20,0,1,0,2589822,0,11,24,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - channel object = Woji (no Woji: nothing)'),
(4800101,0,1,2,144,51187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - channel spell = 51187'),
(4800101,0,2,74,51187,0,1,0,2589822,0,11,18,0,0,0,0,0,0,0,0,10048028,'Velthelaxx the Defiler - 51187 on Woji, Velthelaxx its caster, if Woji has none'),
(4800101,0,3,114,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 0 = 1: the beam is on'),
(4800102,0,0,2,20,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - channel object cleared (low half)'),
(4800102,0,1,2,21,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - channel object cleared (high half)'),
(4800102,0,2,2,144,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - channel spell cleared'),
(4800102,0,3,14,51187,0,0,0,2589822,0,11,18,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - Woji\'s 51187 off'),
(4800102,0,4,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 0 = 0: the beam is off'),
(4800102,0,5,115,6253002,86400000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - the evade beam pushed off a day: a pull inside its second does not keep it for the next evade'),
(4800102,0,6,0,0,0,0,0,0,0,0,0,6253001,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - The power of Elune shall be mine!'),
(4800103,0,0,0,0,0,0,0,0,0,0,0,6253002,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - Behold the power of Velthelaxx!'),
(4800103,0,1,114,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 1 = 1: said'),
(4800104,0,0,15,5484,0,0,0,0,0,1,8,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - Howl of Terror at the victim; the rest only once it lands'),
(4800104,0,1,114,2,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 2 = 1: Howl done'),
(4800105,0,0,15,8269,0,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - Enrage on himself; the rest only once it lands'),
(4800105,0,1,114,3,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 3 = 1: Enrage done'),
(4800106,0,0,15,18807,0,0,0,0,0,1,8,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - Mind Flay at the victim'),
(4800107,0,0,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 0 = 0 (Reset)'),
(4800107,0,1,114,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 1 = 0 (Reset)'),
(4800107,0,2,114,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 2 = 0 (Reset)'),
(4800107,0,3,114,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 3 = 0 (Reset)'),
(4800107,0,4,115,6253002,1000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - the beam 1 s into the evade (Reset: m_idleChannelTimer = 1 s)'),
(4800108,0,0,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 0 = 0 (Reset)'),
(4800108,0,1,114,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 1 = 0 (Reset)'),
(4800108,0,2,114,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 2 = 0 (Reset)'),
(4800108,0,3,114,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 3 = 0 (Reset)'),
(4800109,0,0,2,20,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - channel object cleared (low half)'),
(4800109,0,1,2,21,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - channel object cleared (high half)'),
(4800109,0,2,2,144,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - channel spell cleared'),
(4800109,0,3,14,51187,0,0,0,2589822,0,11,18,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - Woji\'s 51187 off'),
(4800109,0,4,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 0 = 0: the beam is off'),
(4800109,0,5,0,0,0,0,0,0,0,0,0,6253003,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - I serve in death?');
DELETE FROM `gameobject_scripts` WHERE `id` IN (32686);
INSERT INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(32686,0,0,10,12876,0,0,0,0,0,0,0,0,0,-1,7,-782.2100219726562,-63.2599983215332,-42.43000030517578,2.359999895095825,48004,'Fathom Stone - Baron Aquanis summoned'),
(32686,0,1,37,12,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,48004,'Fathom Stone - slot 12 = 1: Aquanis in progress');
DELETE FROM `gameobject_spawn_state` WHERE (`guid`=32682 AND `ord`=0);
INSERT INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
(32682,0,48003,0,0,0,0,0,'Portal of Aku\'mai: open at spawn once the shrine and Kelris are done (OnObjectCreate)');
DELETE FROM `gameobject_use_generic_script` WHERE (`entry`=21118 AND `script_id`=4800101) OR (`entry`=21119 AND `script_id`=4800101) OR (`entry`=21120 AND `script_id`=4800101) OR (`entry`=21121 AND `script_id`=4800101);
INSERT INTO `gameobject_use_generic_script` (`entry`,`script_id`,`condition_id`,`flags`,`comment`) VALUES
(21118,4800101,10048003,2,'Fire of Aku\'mai: lit, a wave, once Kelris is done (go_fire_of_akumai OnUse returns true)'),
(21119,4800101,10048003,2,'Fire of Aku\'mai: lit, a wave, once Kelris is done (go_fire_of_akumai OnUse returns true)'),
(21120,4800101,10048003,2,'Fire of Aku\'mai: lit, a wave, once Kelris is done (go_fire_of_akumai OnUse returns true)'),
(21121,4800101,10048003,2,'Fire of Aku\'mai: lit, a wave, once Kelris is done (go_fire_of_akumai OnUse returns true)');
DELETE FROM `generic_scripts` WHERE `id` IN (4800101,4800102,4800103,4800104,4800105,4800106,4800107,4800108);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(4800101,0,0,80,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Fire of Aku\'mai - lit (SetGoState ACTIVE)'),
(4800101,0,1,4,9,16,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Fire of Aku\'mai - No Interact'),
(4800101,0,2,37,11,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Fire of Aku\'mai - slot 11 = 1: the shrine in progress'),
(4800101,0,3,37,13,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Fire of Aku\'mai - slot 13 += 1: the fires lit (the C++ m_uiShrinesLit)'),
(4800101,0,4,113,4800102,3000,3000,0,0,0,0,0,0,0,0,0,0,0,0,0,14351,'Fire of Aku\'mai - fire 1: wave 1 in 3 s (m_uiSpawnMobsTimer[0])'),
(4800101,0,5,113,4800103,3000,3000,0,0,0,0,0,0,0,0,0,0,0,0,0,48007,'Fire of Aku\'mai - fire 2: wave 2 in 3 s (m_uiSpawnMobsTimer[1])'),
(4800101,0,6,113,4800104,3000,3000,0,0,0,0,0,0,0,0,0,0,0,0,0,48008,'Fire of Aku\'mai - fire 3: wave 3 in 3 s (m_uiSpawnMobsTimer[2])'),
(4800101,0,7,113,4800105,3000,3000,0,0,0,0,0,0,0,0,0,0,0,0,0,48009,'Fire of Aku\'mai - fire 4: wave 4 in 3 s (m_uiSpawnMobsTimer[3])'),
(4800101,0,8,113,4800107,5000,5000,0,0,0,0,0,0,0,0,0,0,0,0,0,48009,'Fire of Aku\'mai - fire 4: the end checked in 5 s, then each second (m_uiCheckEventEnd; before the 4th fire IsWaveEventFinished is false)'),
(4800102,0,0,10,4825,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.948974609375,-174.41299438476562,-25.8700008392334,3.0899999141693115,0,'Twilight Lord Kelris - wave 1: Aku\'mai Snapjaw at 0'),
(4800102,0,1,10,4825,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.8880004882812,-164.23800659179688,-25.8700008392334,3.0899999141693115,0,'Twilight Lord Kelris - wave 1: Aku\'mai Snapjaw at 1'),
(4800102,0,2,10,4825,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.8590087890625,-153.927001953125,-25.8799991607666,6.269999980926514,0,'Twilight Lord Kelris - wave 1: Aku\'mai Snapjaw at 5'),
(4800102,0,3,10,4825,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.875,-164.08900451660156,-25.8700008392334,6.269999980926514,0,'Twilight Lord Kelris - wave 1: Aku\'mai Snapjaw at 4'),
(4800103,0,0,10,4978,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.8880004882812,-164.23800659179688,-25.8700008392334,3.0899999141693115,0,'Twilight Lord Kelris - wave 2: Aku\'mai Servant at 1'),
(4800103,0,1,10,4978,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.875,-164.08900451660156,-25.8700008392334,6.269999980926514,0,'Twilight Lord Kelris - wave 2: Aku\'mai Servant at 4'),
(4800104,0,0,10,4815,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.948974609375,-174.41299438476562,-25.8700008392334,3.0899999141693115,0,'Twilight Lord Kelris - wave 3: Murkshallow Snapclaw at 0'),
(4800104,0,1,10,4815,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.9509887695312,-153.91099548339844,-25.8799991607666,3.0899999141693115,0,'Twilight Lord Kelris - wave 3: Murkshallow Snapclaw at 2'),
(4800104,0,2,10,4815,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.781982421875,-174.3520050048828,-25.8700008392334,6.269999980926514,0,'Twilight Lord Kelris - wave 3: Murkshallow Snapclaw at 3'),
(4800104,0,3,10,4815,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.875,-164.08900451660156,-25.8700008392334,6.269999980926514,0,'Twilight Lord Kelris - wave 3: Murkshallow Snapclaw at 4'),
(4800105,0,0,10,4977,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.948974609375,-176.91299438476562,-25.8700008392334,3.0899999141693115,0,'Twilight Lord Kelris - wave 4: Murkshallow Softshell at 0'),
(4800105,0,1,10,4977,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.948974609375,-174.41299438476562,-25.8700008392334,3.0899999141693115,0,'Twilight Lord Kelris - wave 4: Murkshallow Softshell at 0'),
(4800105,0,2,10,4977,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.8880004882812,-164.23800659179688,-25.8700008392334,3.0899999141693115,0,'Twilight Lord Kelris - wave 4: Murkshallow Softshell at 1'),
(4800105,0,3,10,4977,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.9509887695312,-153.91099548339844,-25.8799991607666,3.0899999141693115,0,'Twilight Lord Kelris - wave 4: Murkshallow Softshell at 2'),
(4800105,0,4,10,4977,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.781982421875,-174.3520050048828,-25.8700008392334,6.269999980926514,0,'Twilight Lord Kelris - wave 4: Murkshallow Softshell at 3'),
(4800105,0,5,10,4977,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.875,-164.08900451660156,-25.8700008392334,6.269999980926514,0,'Twilight Lord Kelris - wave 4: Murkshallow Softshell at 4'),
(4800105,0,6,10,4977,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.8590087890625,-156.427001953125,-25.8799991607666,6.269999980926514,0,'Twilight Lord Kelris - wave 4: Murkshallow Softshell at 5'),
(4800105,0,7,10,4977,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.8590087890625,-153.927001953125,-25.8799991607666,6.269999980926514,0,'Twilight Lord Kelris - wave 4: Murkshallow Softshell at 5'),
(4800106,0,0,25,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Blackfathom wave - walks (SetWalk(true))'),
(4800106,0,1,15,7741,2,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Blackfathom wave - Summoned Demon (visual)'),
(4800106,0,2,34,0,0,0,0,0,0,0,0,0,0,0,0,-818.8319702148438,-155.5760040283203,-25.792299270629883,0,0,'Blackfathom wave - home = Kelris\'s respawn point, o 0'),
(4800106,0,3,114,0,4832,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Blackfathom wave - data 0 = 4832: one of the shrine\'s (m_lWaveMobsGUIDList)'),
(4800106,0,4,49,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Blackfathom wave - SetInCombatWithZone'),
(4800107,0,0,87,0,0,0,0,32682,0,14,16,0,0,0,0,0,0,0,0,10048014,'Shrine of Aku\'mai - no wave mob alive, the portal opened by a script this session: shut (ResetDoorOrButton)'),
(4800107,0,1,12,32682,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,10048014,'Shrine of Aku\'mai - no wave mob alive, the portal open (OnObjectCreate after a load): shut (DoUseDoorOrButton toggles)'),
(4800107,0,2,11,32682,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,10048014,'Shrine of Aku\'mai - no wave mob alive, the portal shut: the Portal of Aku\'mai opens (DoUseDoorOrButton)'),
(4800107,0,3,37,11,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,10048013,'Shrine of Aku\'mai - no wave mob alive: slot 11 = 3, the shrine done'),
(4800107,0,4,113,4800107,1000,1000,0,0,0,0,0,0,0,0,0,0,0,0,0,229213,'Shrine of Aku\'mai - still in progress: again in 1 s'),
(4800108,0,0,37,12,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Baron Aquanis - dead: slot 12 = 3 (OnCreatureDeath)');
DELETE FROM `instance_data_slot` WHERE (`map`=48 AND `slot`=10) OR (`map`=48 AND `slot`=11) OR (`map`=48 AND `slot`=12) OR (`map`=48 AND `slot`=13);
INSERT INTO `instance_data_slot` (`map`,`slot`,`flags`,`name`) VALUES
(48,10,17,'Twilight Lord Kelris (TYPE_KELRIS)'),
(48,11,17,'the shrine (TYPE_SHRINE)'),
(48,12,17,'Baron Aquanis (TYPE_AQUANIS)'),
(48,13,4,'fires lit (m_uiShrinesLit, not saved)');
DELETE FROM `instance_hook_script` WHERE (`map`=48 AND `event`=1 AND `entry`=12876 AND `script_id`=4800108);
INSERT INTO `instance_hook_script` (`map`,`event`,`entry`,`script_id`,`condition_id`,`comment`) VALUES
(48,1,12876,4800108,0,'Baron Aquanis: dead -> slot 12 = 3 (OnCreatureDeath; the rows\' store only)');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(229213,34,11,1,0,0,0),
(229561,1071,1,0,0,0,2),
(35023,1041,19,2,0,0,2),
(48007,34,13,2,0,0,0),
(48009,34,13,4,0,0,0),
(531080,1071,2,0,0,0,2),
(531413,1071,3,0,0,0,2),
(807003,1041,49,2,0,0,2);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (62530) AND `ai_name`='';
DELETE FROM `conditions` WHERE `condition_entry` IN (10048003,10048010,10048011,10048012,10048013,10048014,10048025,10048026,10048027,10048028);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(10048003,-1,43001,8506,0,0,0),
(10048010,1071,0,4832,0,0,0),
(10048011,-1,116,10048010,0,0,0),
(10048012,1080,10048011,533,2,1,1),
(10048013,-1,229213,10048012,0,0,0),
(10048014,-1,10048013,8506,0,0,0),
(10048025,-1,807003,229561,0,0,0),
(10048026,-1,807003,531080,0,0,0),
(10048027,-1,35023,531413,0,0,0),
(10048028,1,51187,-1,0,0,3);
DELETE FROM `creature_ai_events` WHERE `id` IN (6253001,6253002,6253003,6253004,6253005,6253006,6253007,6253008,6253009,6253010);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(6253001,62530,329152,1,0,100,129,1000,1000,1000,1000,4800101,0,0,'Velthelaxx the Defiler - idle: the beam on Woji, 1 s after a reset, again 1 s after it went off'),
(6253002,62530,999,38,0,100,128,0,0,0,0,4800101,0,0,'Velthelaxx the Defiler - evade + 1 s (armed by 6253008): the beam, out of combat'),
(6253003,62530,0,4,0,100,0,0,0,0,0,4800102,0,0,'Velthelaxx the Defiler - aggro: beam off, aggro line (velt:59-64)'),
(6253004,62530,10048025,0,0,100,129,100,100,100,100,4800103,0,0,'Velthelaxx the Defiler - below 50 %: the half-health line, once (velt:85-89)'),
(6253005,62530,10048026,0,0,100,141,100,100,100,100,4800104,0,0,'Velthelaxx the Defiler - below 50 %: Howl of Terror, tried every update until it lands (velt:91-95)'),
(6253006,62530,10048027,0,0,100,141,100,100,100,100,4800105,0,0,'Velthelaxx the Defiler - below 20 %: Enrage, tried every update until it lands (velt:98-104)'),
(6253007,62530,0,0,0,100,141,1000,1000,16000,19000,4800106,0,0,'Velthelaxx the Defiler - Mind Flay: 1 s, then 16-19 s after each cast that lands (velt:107-116)'),
(6253008,62530,0,7,0,100,0,0,0,0,0,4800107,0,0,'Velthelaxx the Defiler - evade: Reset (data 0-3), the beam in 1 s'),
(6253009,62530,0,11,0,100,1,0,0,0,0,4800108,0,0,'Velthelaxx the Defiler - spawned: Reset (data 0-3)'),
(6253010,62530,0,6,0,100,0,0,0,0,0,4800109,0,0,'Velthelaxx the Defiler - death: beam off, death line (velt:66-70)');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (4800101,4800102,4800103,4800104,4800105,4800106,4800107,4800108,4800109);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(4800101,0,0,2,20,0,1,0,2589822,0,11,24,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - channel object = Woji (no Woji: nothing)'),
(4800101,0,1,2,144,51187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - channel spell = 51187'),
(4800101,0,2,74,51187,0,1,0,2589822,0,11,18,0,0,0,0,0,0,0,0,10048028,'Velthelaxx the Defiler - 51187 on Woji, Velthelaxx its caster, if Woji has none'),
(4800101,0,3,114,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 0 = 1: the beam is on'),
(4800102,0,0,2,20,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - channel object cleared (low half)'),
(4800102,0,1,2,21,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - channel object cleared (high half)'),
(4800102,0,2,2,144,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - channel spell cleared'),
(4800102,0,3,14,51187,0,0,0,2589822,0,11,18,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - Woji\'s 51187 off'),
(4800102,0,4,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 0 = 0: the beam is off'),
(4800102,0,5,115,6253002,86400000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - the evade beam pushed off a day: a pull inside its second does not keep it for the next evade'),
(4800102,0,6,0,0,0,0,0,0,0,0,0,6253001,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - The power of Elune shall be mine!'),
(4800103,0,0,0,0,0,0,0,0,0,0,0,6253002,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - Behold the power of Velthelaxx!'),
(4800103,0,1,114,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 1 = 1: said'),
(4800104,0,0,15,5484,0,0,0,0,0,1,8,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - Howl of Terror at the victim; the rest only once it lands'),
(4800104,0,1,114,2,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 2 = 1: Howl done'),
(4800105,0,0,15,8269,0,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - Enrage on himself; the rest only once it lands'),
(4800105,0,1,114,3,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 3 = 1: Enrage done'),
(4800106,0,0,15,18807,0,0,0,0,0,1,8,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - Mind Flay at the victim'),
(4800107,0,0,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 0 = 0 (Reset)'),
(4800107,0,1,114,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 1 = 0 (Reset)'),
(4800107,0,2,114,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 2 = 0 (Reset)'),
(4800107,0,3,114,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 3 = 0 (Reset)'),
(4800107,0,4,115,6253002,1000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - the beam 1 s into the evade (Reset: m_idleChannelTimer = 1 s)'),
(4800108,0,0,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 0 = 0 (Reset)'),
(4800108,0,1,114,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 1 = 0 (Reset)'),
(4800108,0,2,114,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 2 = 0 (Reset)'),
(4800108,0,3,114,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 3 = 0 (Reset)'),
(4800109,0,0,2,20,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - channel object cleared (low half)'),
(4800109,0,1,2,21,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - channel object cleared (high half)'),
(4800109,0,2,2,144,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - channel spell cleared'),
(4800109,0,3,14,51187,0,0,0,2589822,0,11,18,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - Woji\'s 51187 off'),
(4800109,0,4,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 0 = 0: the beam is off'),
(4800109,0,5,0,0,0,0,0,0,0,0,0,6253003,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - I serve in death?');
DELETE FROM `gameobject_scripts` WHERE `id` IN (32686);
INSERT INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(32686,0,0,10,12876,0,0,0,0,0,0,0,0,0,-1,7,-782.2100219726562,-63.2599983215332,-42.43000030517578,2.359999895095825,48004,'Fathom Stone - Baron Aquanis summoned'),
(32686,0,1,37,12,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,48004,'Fathom Stone - slot 12 = 1: Aquanis in progress');
DELETE FROM `gameobject_spawn_state` WHERE (`guid`=32682 AND `ord`=0);
INSERT INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
(32682,0,48003,0,0,0,0,0,'Portal of Aku\'mai: open at spawn once the shrine and Kelris are done (OnObjectCreate)');
DELETE FROM `gameobject_use_generic_script` WHERE (`entry`=21118 AND `script_id`=4800101) OR (`entry`=21119 AND `script_id`=4800101) OR (`entry`=21120 AND `script_id`=4800101) OR (`entry`=21121 AND `script_id`=4800101);
INSERT INTO `gameobject_use_generic_script` (`entry`,`script_id`,`condition_id`,`flags`,`comment`) VALUES
(21118,4800101,10048003,2,'Fire of Aku\'mai: lit, a wave, once Kelris is done (go_fire_of_akumai OnUse returns true)'),
(21119,4800101,10048003,2,'Fire of Aku\'mai: lit, a wave, once Kelris is done (go_fire_of_akumai OnUse returns true)'),
(21120,4800101,10048003,2,'Fire of Aku\'mai: lit, a wave, once Kelris is done (go_fire_of_akumai OnUse returns true)'),
(21121,4800101,10048003,2,'Fire of Aku\'mai: lit, a wave, once Kelris is done (go_fire_of_akumai OnUse returns true)');
DELETE FROM `generic_scripts` WHERE `id` IN (4800101,4800102,4800103,4800104,4800105,4800106,4800107,4800108);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(4800101,0,0,80,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Fire of Aku\'mai - lit (SetGoState ACTIVE)'),
(4800101,0,1,4,9,16,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Fire of Aku\'mai - No Interact'),
(4800101,0,2,37,11,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Fire of Aku\'mai - slot 11 = 1: the shrine in progress'),
(4800101,0,3,37,13,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Fire of Aku\'mai - slot 13 += 1: the fires lit (the C++ m_uiShrinesLit)'),
(4800101,0,4,113,4800102,3000,3000,0,0,0,0,0,0,0,0,0,0,0,0,0,14351,'Fire of Aku\'mai - fire 1: wave 1 in 3 s (m_uiSpawnMobsTimer[0])'),
(4800101,0,5,113,4800103,3000,3000,0,0,0,0,0,0,0,0,0,0,0,0,0,48007,'Fire of Aku\'mai - fire 2: wave 2 in 3 s (m_uiSpawnMobsTimer[1])'),
(4800101,0,6,113,4800104,3000,3000,0,0,0,0,0,0,0,0,0,0,0,0,0,48008,'Fire of Aku\'mai - fire 3: wave 3 in 3 s (m_uiSpawnMobsTimer[2])'),
(4800101,0,7,113,4800105,3000,3000,0,0,0,0,0,0,0,0,0,0,0,0,0,48009,'Fire of Aku\'mai - fire 4: wave 4 in 3 s (m_uiSpawnMobsTimer[3])'),
(4800101,0,8,113,4800107,5000,5000,0,0,0,0,0,0,0,0,0,0,0,0,0,48009,'Fire of Aku\'mai - fire 4: the end checked in 5 s, then each second (m_uiCheckEventEnd; before the 4th fire IsWaveEventFinished is false)'),
(4800102,0,0,10,4825,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.948974609375,-174.41299438476562,-25.8700008392334,3.0899999141693115,0,'Twilight Lord Kelris - wave 1: Aku\'mai Snapjaw at 0'),
(4800102,0,1,10,4825,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.8880004882812,-164.23800659179688,-25.8700008392334,3.0899999141693115,0,'Twilight Lord Kelris - wave 1: Aku\'mai Snapjaw at 1'),
(4800102,0,2,10,4825,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.8590087890625,-153.927001953125,-25.8799991607666,6.269999980926514,0,'Twilight Lord Kelris - wave 1: Aku\'mai Snapjaw at 5'),
(4800102,0,3,10,4825,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.875,-164.08900451660156,-25.8700008392334,6.269999980926514,0,'Twilight Lord Kelris - wave 1: Aku\'mai Snapjaw at 4'),
(4800103,0,0,10,4978,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.8880004882812,-164.23800659179688,-25.8700008392334,3.0899999141693115,0,'Twilight Lord Kelris - wave 2: Aku\'mai Servant at 1'),
(4800103,0,1,10,4978,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.875,-164.08900451660156,-25.8700008392334,6.269999980926514,0,'Twilight Lord Kelris - wave 2: Aku\'mai Servant at 4'),
(4800104,0,0,10,4815,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.948974609375,-174.41299438476562,-25.8700008392334,3.0899999141693115,0,'Twilight Lord Kelris - wave 3: Murkshallow Snapclaw at 0'),
(4800104,0,1,10,4815,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.9509887695312,-153.91099548339844,-25.8799991607666,3.0899999141693115,0,'Twilight Lord Kelris - wave 3: Murkshallow Snapclaw at 2'),
(4800104,0,2,10,4815,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.781982421875,-174.3520050048828,-25.8700008392334,6.269999980926514,0,'Twilight Lord Kelris - wave 3: Murkshallow Snapclaw at 3'),
(4800104,0,3,10,4815,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.875,-164.08900451660156,-25.8700008392334,6.269999980926514,0,'Twilight Lord Kelris - wave 3: Murkshallow Snapclaw at 4'),
(4800105,0,0,10,4977,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.948974609375,-176.91299438476562,-25.8700008392334,3.0899999141693115,0,'Twilight Lord Kelris - wave 4: Murkshallow Softshell at 0'),
(4800105,0,1,10,4977,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.948974609375,-174.41299438476562,-25.8700008392334,3.0899999141693115,0,'Twilight Lord Kelris - wave 4: Murkshallow Softshell at 0'),
(4800105,0,2,10,4977,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.8880004882812,-164.23800659179688,-25.8700008392334,3.0899999141693115,0,'Twilight Lord Kelris - wave 4: Murkshallow Softshell at 1'),
(4800105,0,3,10,4977,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.9509887695312,-153.91099548339844,-25.8799991607666,3.0899999141693115,0,'Twilight Lord Kelris - wave 4: Murkshallow Softshell at 2'),
(4800105,0,4,10,4977,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.781982421875,-174.3520050048828,-25.8700008392334,6.269999980926514,0,'Twilight Lord Kelris - wave 4: Murkshallow Softshell at 3'),
(4800105,0,5,10,4977,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.875,-164.08900451660156,-25.8700008392334,6.269999980926514,0,'Twilight Lord Kelris - wave 4: Murkshallow Softshell at 4'),
(4800105,0,6,10,4977,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.8590087890625,-156.427001953125,-25.8799991607666,6.269999980926514,0,'Twilight Lord Kelris - wave 4: Murkshallow Softshell at 5'),
(4800105,0,7,10,4977,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.8590087890625,-153.927001953125,-25.8799991607666,6.269999980926514,0,'Twilight Lord Kelris - wave 4: Murkshallow Softshell at 5'),
(4800106,0,0,25,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Blackfathom wave - walks (SetWalk(true))'),
(4800106,0,1,15,7741,2,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Blackfathom wave - Summoned Demon (visual)'),
(4800106,0,2,34,0,0,0,0,0,0,0,0,0,0,0,0,-818.8319702148438,-155.5760040283203,-25.792299270629883,0,0,'Blackfathom wave - home = Kelris\'s respawn point, o 0'),
(4800106,0,3,114,0,4832,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Blackfathom wave - data 0 = 4832: one of the shrine\'s (m_lWaveMobsGUIDList)'),
(4800106,0,4,49,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Blackfathom wave - SetInCombatWithZone'),
(4800107,0,0,87,0,0,0,0,32682,0,14,16,0,0,0,0,0,0,0,0,10048014,'Shrine of Aku\'mai - no wave mob alive, the portal opened by a script this session: shut (ResetDoorOrButton)'),
(4800107,0,1,12,32682,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,10048014,'Shrine of Aku\'mai - no wave mob alive, the portal open (OnObjectCreate after a load): shut (DoUseDoorOrButton toggles)'),
(4800107,0,2,11,32682,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,10048014,'Shrine of Aku\'mai - no wave mob alive, the portal shut: the Portal of Aku\'mai opens (DoUseDoorOrButton)'),
(4800107,0,3,37,11,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,10048013,'Shrine of Aku\'mai - no wave mob alive: slot 11 = 3, the shrine done'),
(4800107,0,4,113,4800107,1000,1000,0,0,0,0,0,0,0,0,0,0,0,0,0,229213,'Shrine of Aku\'mai - still in progress: again in 1 s'),
(4800108,0,0,37,12,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Baron Aquanis - dead: slot 12 = 3 (OnCreatureDeath)');
DELETE FROM `instance_data_slot` WHERE (`map`=48 AND `slot`=10) OR (`map`=48 AND `slot`=11) OR (`map`=48 AND `slot`=12) OR (`map`=48 AND `slot`=13);
INSERT INTO `instance_data_slot` (`map`,`slot`,`flags`,`name`) VALUES
(48,10,17,'Twilight Lord Kelris (TYPE_KELRIS)'),
(48,11,17,'the shrine (TYPE_SHRINE)'),
(48,12,17,'Baron Aquanis (TYPE_AQUANIS)'),
(48,13,4,'fires lit (m_uiShrinesLit, not saved)');
DELETE FROM `instance_hook_script` WHERE (`map`=48 AND `event`=1 AND `entry`=12876 AND `script_id`=4800108);
INSERT INTO `instance_hook_script` (`map`,`event`,`entry`,`script_id`,`condition_id`,`comment`) VALUES
(48,1,12876,4800108,0,'Baron Aquanis: dead -> slot 12 = 3 (OnCreatureDeath; the rows\' store only)');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(229213,34,11,1,0,0,0),
(229561,1071,1,0,0,0,2),
(35023,1041,19,2,0,0,2),
(48007,34,13,2,0,0,0),
(48009,34,13,4,0,0,0),
(531080,1071,2,0,0,0,2),
(531413,1071,3,0,0,0,2),
(807003,1041,49,2,0,0,2);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (62530) AND `ai_name`='';
DELETE FROM `conditions` WHERE `condition_entry` IN (10048003,10048010,10048011,10048012,10048013,10048014,10048025,10048026,10048027,10048028);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(10048003,-1,43001,8506,0,0,0),
(10048010,1071,0,4832,0,0,0),
(10048011,-1,116,10048010,0,0,0),
(10048012,1080,10048011,533,2,1,1),
(10048013,-1,229213,10048012,0,0,0),
(10048014,-1,10048013,8506,0,0,0),
(10048025,-1,807003,229561,0,0,0),
(10048026,-1,807003,531080,0,0,0),
(10048027,-1,35023,531413,0,0,0),
(10048028,1,51187,-1,0,0,3);
DELETE FROM `creature_ai_events` WHERE `id` IN (6253001,6253002,6253003,6253004,6253005,6253006,6253007,6253008,6253009,6253010);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(6253001,62530,329152,1,0,100,129,1000,1000,1000,1000,4800101,0,0,'Velthelaxx the Defiler - idle: the beam on Woji, 1 s after a reset, again 1 s after it went off'),
(6253002,62530,999,38,0,100,128,0,0,0,0,4800101,0,0,'Velthelaxx the Defiler - evade + 1 s (armed by 6253008): the beam, out of combat'),
(6253003,62530,0,4,0,100,0,0,0,0,0,4800102,0,0,'Velthelaxx the Defiler - aggro: beam off, aggro line (velt:59-64)'),
(6253004,62530,10048025,0,0,100,129,100,100,100,100,4800103,0,0,'Velthelaxx the Defiler - below 50 %: the half-health line, once (velt:85-89)'),
(6253005,62530,10048026,0,0,100,141,100,100,100,100,4800104,0,0,'Velthelaxx the Defiler - below 50 %: Howl of Terror, tried every update until it lands (velt:91-95)'),
(6253006,62530,10048027,0,0,100,141,100,100,100,100,4800105,0,0,'Velthelaxx the Defiler - below 20 %: Enrage, tried every update until it lands (velt:98-104)'),
(6253007,62530,0,0,0,100,141,1000,1000,16000,19000,4800106,0,0,'Velthelaxx the Defiler - Mind Flay: 1 s, then 16-19 s after each cast that lands (velt:107-116)'),
(6253008,62530,0,7,0,100,0,0,0,0,0,4800107,0,0,'Velthelaxx the Defiler - evade: Reset (data 0-3), the beam in 1 s'),
(6253009,62530,0,11,0,100,1,0,0,0,0,4800108,0,0,'Velthelaxx the Defiler - spawned: Reset (data 0-3)'),
(6253010,62530,0,6,0,100,0,0,0,0,0,4800109,0,0,'Velthelaxx the Defiler - death: beam off, death line (velt:66-70)');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (4800101,4800102,4800103,4800104,4800105,4800106,4800107,4800108,4800109);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(4800101,0,0,2,20,0,1,0,2589822,0,11,24,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - channel object = Woji (no Woji: nothing)'),
(4800101,0,1,2,144,51187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - channel spell = 51187'),
(4800101,0,2,74,51187,0,1,0,2589822,0,11,18,0,0,0,0,0,0,0,0,10048028,'Velthelaxx the Defiler - 51187 on Woji, Velthelaxx its caster, if Woji has none'),
(4800101,0,3,114,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 0 = 1: the beam is on'),
(4800102,0,0,2,20,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - channel object cleared (low half)'),
(4800102,0,1,2,21,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - channel object cleared (high half)'),
(4800102,0,2,2,144,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - channel spell cleared'),
(4800102,0,3,14,51187,0,0,0,2589822,0,11,18,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - Woji\'s 51187 off'),
(4800102,0,4,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 0 = 0: the beam is off'),
(4800102,0,5,115,6253002,86400000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - the evade beam pushed off a day: a pull inside its second does not keep it for the next evade'),
(4800102,0,6,0,0,0,0,0,0,0,0,0,6253001,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - The power of Elune shall be mine!'),
(4800103,0,0,0,0,0,0,0,0,0,0,0,6253002,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - Behold the power of Velthelaxx!'),
(4800103,0,1,114,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 1 = 1: said'),
(4800104,0,0,15,5484,0,0,0,0,0,1,8,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - Howl of Terror at the victim; the rest only once it lands'),
(4800104,0,1,114,2,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 2 = 1: Howl done'),
(4800105,0,0,15,8269,0,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - Enrage on himself; the rest only once it lands'),
(4800105,0,1,114,3,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 3 = 1: Enrage done'),
(4800106,0,0,15,18807,0,0,0,0,0,1,8,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - Mind Flay at the victim'),
(4800107,0,0,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 0 = 0 (Reset)'),
(4800107,0,1,114,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 1 = 0 (Reset)'),
(4800107,0,2,114,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 2 = 0 (Reset)'),
(4800107,0,3,114,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 3 = 0 (Reset)'),
(4800107,0,4,115,6253002,1000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - the beam 1 s into the evade (Reset: m_idleChannelTimer = 1 s)'),
(4800108,0,0,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 0 = 0 (Reset)'),
(4800108,0,1,114,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 1 = 0 (Reset)'),
(4800108,0,2,114,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 2 = 0 (Reset)'),
(4800108,0,3,114,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 3 = 0 (Reset)'),
(4800109,0,0,2,20,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - channel object cleared (low half)'),
(4800109,0,1,2,21,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - channel object cleared (high half)'),
(4800109,0,2,2,144,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - channel spell cleared'),
(4800109,0,3,14,51187,0,0,0,2589822,0,11,18,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - Woji\'s 51187 off'),
(4800109,0,4,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 0 = 0: the beam is off'),
(4800109,0,5,0,0,0,0,0,0,0,0,0,6253003,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - I serve in death?');
DELETE FROM `gameobject_scripts` WHERE `id` IN (32686);
INSERT INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(32686,0,0,10,12876,0,0,0,0,0,0,0,0,0,-1,7,-782.2100219726562,-63.2599983215332,-42.43000030517578,2.359999895095825,48004,'Fathom Stone - Baron Aquanis summoned'),
(32686,0,1,37,12,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,48004,'Fathom Stone - slot 12 = 1: Aquanis in progress');
DELETE FROM `gameobject_spawn_state` WHERE (`guid`=32682 AND `ord`=0);
INSERT INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
(32682,0,48003,0,0,0,0,0,'Portal of Aku\'mai: open at spawn once the shrine and Kelris are done (OnObjectCreate)');
DELETE FROM `gameobject_use_generic_script` WHERE (`entry`=21118 AND `script_id`=4800101) OR (`entry`=21119 AND `script_id`=4800101) OR (`entry`=21120 AND `script_id`=4800101) OR (`entry`=21121 AND `script_id`=4800101);
INSERT INTO `gameobject_use_generic_script` (`entry`,`script_id`,`condition_id`,`flags`,`comment`) VALUES
(21118,4800101,10048003,2,'Fire of Aku\'mai: lit, a wave, once Kelris is done (go_fire_of_akumai OnUse returns true)'),
(21119,4800101,10048003,2,'Fire of Aku\'mai: lit, a wave, once Kelris is done (go_fire_of_akumai OnUse returns true)'),
(21120,4800101,10048003,2,'Fire of Aku\'mai: lit, a wave, once Kelris is done (go_fire_of_akumai OnUse returns true)'),
(21121,4800101,10048003,2,'Fire of Aku\'mai: lit, a wave, once Kelris is done (go_fire_of_akumai OnUse returns true)');
DELETE FROM `generic_scripts` WHERE `id` IN (4800101,4800102,4800103,4800104,4800105,4800106,4800107,4800108);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(4800101,0,0,80,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Fire of Aku\'mai - lit (SetGoState ACTIVE)'),
(4800101,0,1,4,9,16,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Fire of Aku\'mai - No Interact'),
(4800101,0,2,37,11,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Fire of Aku\'mai - slot 11 = 1: the shrine in progress'),
(4800101,0,3,37,13,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Fire of Aku\'mai - slot 13 += 1: the fires lit (the C++ m_uiShrinesLit)'),
(4800101,0,4,113,4800102,3000,3000,0,0,0,0,0,0,0,0,0,0,0,0,0,14351,'Fire of Aku\'mai - fire 1: wave 1 in 3 s (m_uiSpawnMobsTimer[0])'),
(4800101,0,5,113,4800103,3000,3000,0,0,0,0,0,0,0,0,0,0,0,0,0,48007,'Fire of Aku\'mai - fire 2: wave 2 in 3 s (m_uiSpawnMobsTimer[1])'),
(4800101,0,6,113,4800104,3000,3000,0,0,0,0,0,0,0,0,0,0,0,0,0,48008,'Fire of Aku\'mai - fire 3: wave 3 in 3 s (m_uiSpawnMobsTimer[2])'),
(4800101,0,7,113,4800105,3000,3000,0,0,0,0,0,0,0,0,0,0,0,0,0,48009,'Fire of Aku\'mai - fire 4: wave 4 in 3 s (m_uiSpawnMobsTimer[3])'),
(4800101,0,8,113,4800107,5000,5000,0,0,0,0,0,0,0,0,0,0,0,0,0,48009,'Fire of Aku\'mai - fire 4: the end checked in 5 s, then each second (m_uiCheckEventEnd; before the 4th fire IsWaveEventFinished is false)'),
(4800102,0,0,10,4825,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.948974609375,-174.41299438476562,-25.8700008392334,3.0899999141693115,0,'Twilight Lord Kelris - wave 1: Aku\'mai Snapjaw at 0'),
(4800102,0,1,10,4825,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.8880004882812,-164.23800659179688,-25.8700008392334,3.0899999141693115,0,'Twilight Lord Kelris - wave 1: Aku\'mai Snapjaw at 1'),
(4800102,0,2,10,4825,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.8590087890625,-153.927001953125,-25.8799991607666,6.269999980926514,0,'Twilight Lord Kelris - wave 1: Aku\'mai Snapjaw at 5'),
(4800102,0,3,10,4825,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.875,-164.08900451660156,-25.8700008392334,6.269999980926514,0,'Twilight Lord Kelris - wave 1: Aku\'mai Snapjaw at 4'),
(4800103,0,0,10,4978,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.8880004882812,-164.23800659179688,-25.8700008392334,3.0899999141693115,0,'Twilight Lord Kelris - wave 2: Aku\'mai Servant at 1'),
(4800103,0,1,10,4978,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.875,-164.08900451660156,-25.8700008392334,6.269999980926514,0,'Twilight Lord Kelris - wave 2: Aku\'mai Servant at 4'),
(4800104,0,0,10,4815,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.948974609375,-174.41299438476562,-25.8700008392334,3.0899999141693115,0,'Twilight Lord Kelris - wave 3: Murkshallow Snapclaw at 0'),
(4800104,0,1,10,4815,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.9509887695312,-153.91099548339844,-25.8799991607666,3.0899999141693115,0,'Twilight Lord Kelris - wave 3: Murkshallow Snapclaw at 2'),
(4800104,0,2,10,4815,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.781982421875,-174.3520050048828,-25.8700008392334,6.269999980926514,0,'Twilight Lord Kelris - wave 3: Murkshallow Snapclaw at 3'),
(4800104,0,3,10,4815,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.875,-164.08900451660156,-25.8700008392334,6.269999980926514,0,'Twilight Lord Kelris - wave 3: Murkshallow Snapclaw at 4'),
(4800105,0,0,10,4977,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.948974609375,-176.91299438476562,-25.8700008392334,3.0899999141693115,0,'Twilight Lord Kelris - wave 4: Murkshallow Softshell at 0'),
(4800105,0,1,10,4977,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.948974609375,-174.41299438476562,-25.8700008392334,3.0899999141693115,0,'Twilight Lord Kelris - wave 4: Murkshallow Softshell at 0'),
(4800105,0,2,10,4977,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.8880004882812,-164.23800659179688,-25.8700008392334,3.0899999141693115,0,'Twilight Lord Kelris - wave 4: Murkshallow Softshell at 1'),
(4800105,0,3,10,4977,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.9509887695312,-153.91099548339844,-25.8799991607666,3.0899999141693115,0,'Twilight Lord Kelris - wave 4: Murkshallow Softshell at 2'),
(4800105,0,4,10,4977,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.781982421875,-174.3520050048828,-25.8700008392334,6.269999980926514,0,'Twilight Lord Kelris - wave 4: Murkshallow Softshell at 3'),
(4800105,0,5,10,4977,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.875,-164.08900451660156,-25.8700008392334,6.269999980926514,0,'Twilight Lord Kelris - wave 4: Murkshallow Softshell at 4'),
(4800105,0,6,10,4977,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.8590087890625,-156.427001953125,-25.8799991607666,6.269999980926514,0,'Twilight Lord Kelris - wave 4: Murkshallow Softshell at 5'),
(4800105,0,7,10,4977,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.8590087890625,-153.927001953125,-25.8799991607666,6.269999980926514,0,'Twilight Lord Kelris - wave 4: Murkshallow Softshell at 5'),
(4800106,0,0,25,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Blackfathom wave - walks (SetWalk(true))'),
(4800106,0,1,15,7741,2,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Blackfathom wave - Summoned Demon (visual)'),
(4800106,0,2,34,0,0,0,0,0,0,0,0,0,0,0,0,-818.8319702148438,-155.5760040283203,-25.792299270629883,0,0,'Blackfathom wave - home = Kelris\'s respawn point, o 0'),
(4800106,0,3,114,0,4832,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Blackfathom wave - data 0 = 4832: one of the shrine\'s (m_lWaveMobsGUIDList)'),
(4800106,0,4,49,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Blackfathom wave - SetInCombatWithZone'),
(4800107,0,0,87,0,0,0,0,32682,0,14,16,0,0,0,0,0,0,0,0,10048014,'Shrine of Aku\'mai - no wave mob alive, the portal opened by a script this session: shut (ResetDoorOrButton)'),
(4800107,0,1,12,32682,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,10048014,'Shrine of Aku\'mai - no wave mob alive, the portal open (OnObjectCreate after a load): shut (DoUseDoorOrButton toggles)'),
(4800107,0,2,11,32682,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,10048014,'Shrine of Aku\'mai - no wave mob alive, the portal shut: the Portal of Aku\'mai opens (DoUseDoorOrButton)'),
(4800107,0,3,37,11,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,10048013,'Shrine of Aku\'mai - no wave mob alive: slot 11 = 3, the shrine done'),
(4800107,0,4,113,4800107,1000,1000,0,0,0,0,0,0,0,0,0,0,0,0,0,229213,'Shrine of Aku\'mai - still in progress: again in 1 s'),
(4800108,0,0,37,12,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Baron Aquanis - dead: slot 12 = 3 (OnCreatureDeath)');
DELETE FROM `instance_data_slot` WHERE (`map`=48 AND `slot`=10) OR (`map`=48 AND `slot`=11) OR (`map`=48 AND `slot`=12) OR (`map`=48 AND `slot`=13);
INSERT INTO `instance_data_slot` (`map`,`slot`,`flags`,`name`) VALUES
(48,10,17,'Twilight Lord Kelris (TYPE_KELRIS)'),
(48,11,17,'the shrine (TYPE_SHRINE)'),
(48,12,17,'Baron Aquanis (TYPE_AQUANIS)'),
(48,13,4,'fires lit (m_uiShrinesLit, not saved)');
DELETE FROM `instance_hook_script` WHERE (`map`=48 AND `event`=1 AND `entry`=12876 AND `script_id`=4800108);
INSERT INTO `instance_hook_script` (`map`,`event`,`entry`,`script_id`,`condition_id`,`comment`) VALUES
(48,1,12876,4800108,0,'Baron Aquanis: dead -> slot 12 = 3 (OnCreatureDeath; the rows\' store only)');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(229213,34,11,1,0,0,0),
(229561,1071,1,0,0,0,2),
(35023,1041,19,2,0,0,2),
(48007,34,13,2,0,0,0),
(48009,34,13,4,0,0,0),
(531080,1071,2,0,0,0,2),
(531413,1071,3,0,0,0,2),
(807003,1041,49,2,0,0,2);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (62530) AND `ai_name`='';
DELETE FROM `conditions` WHERE `condition_entry` IN (10048003,10048010,10048011,10048012,10048013,10048014,10048025,10048026,10048027,10048028);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(10048003,-1,43001,8506,0,0,0),
(10048010,1071,0,4832,0,0,0),
(10048011,-1,116,10048010,0,0,0),
(10048012,1080,10048011,533,2,1,1),
(10048013,-1,229213,10048012,0,0,0),
(10048014,-1,10048013,8506,0,0,0),
(10048025,-1,807003,229561,0,0,0),
(10048026,-1,807003,531080,0,0,0),
(10048027,-1,35023,531413,0,0,0),
(10048028,1,51187,-1,0,0,3);
DELETE FROM `creature_ai_events` WHERE `id` IN (6253001,6253002,6253003,6253004,6253005,6253006,6253007,6253008,6253009,6253010);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(6253001,62530,329152,1,0,100,129,1000,1000,1000,1000,4800101,0,0,'Velthelaxx the Defiler - idle: the beam on Woji, 1 s after a reset, again 1 s after it went off'),
(6253002,62530,999,38,0,100,128,0,0,0,0,4800101,0,0,'Velthelaxx the Defiler - evade + 1 s (armed by 6253008): the beam, out of combat'),
(6253003,62530,0,4,0,100,0,0,0,0,0,4800102,0,0,'Velthelaxx the Defiler - aggro: beam off, aggro line (velt:59-64)'),
(6253004,62530,10048025,0,0,100,129,100,100,100,100,4800103,0,0,'Velthelaxx the Defiler - below 50 %: the half-health line, once (velt:85-89)'),
(6253005,62530,10048026,0,0,100,141,100,100,100,100,4800104,0,0,'Velthelaxx the Defiler - below 50 %: Howl of Terror, tried every update until it lands (velt:91-95)'),
(6253006,62530,10048027,0,0,100,141,100,100,100,100,4800105,0,0,'Velthelaxx the Defiler - below 20 %: Enrage, tried every update until it lands (velt:98-104)'),
(6253007,62530,0,0,0,100,141,1000,1000,16000,19000,4800106,0,0,'Velthelaxx the Defiler - Mind Flay: 1 s, then 16-19 s after each cast that lands (velt:107-116)'),
(6253008,62530,0,7,0,100,0,0,0,0,0,4800107,0,0,'Velthelaxx the Defiler - evade: Reset (data 0-3), the beam in 1 s'),
(6253009,62530,0,11,0,100,1,0,0,0,0,4800108,0,0,'Velthelaxx the Defiler - spawned: Reset (data 0-3)'),
(6253010,62530,0,6,0,100,0,0,0,0,0,4800109,0,0,'Velthelaxx the Defiler - death: beam off, death line (velt:66-70)');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (4800101,4800102,4800103,4800104,4800105,4800106,4800107,4800108,4800109);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(4800101,0,0,2,20,0,1,0,2589822,0,11,24,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - channel object = Woji (no Woji: nothing)'),
(4800101,0,1,2,144,51187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - channel spell = 51187'),
(4800101,0,2,74,51187,0,1,0,2589822,0,11,18,0,0,0,0,0,0,0,0,10048028,'Velthelaxx the Defiler - 51187 on Woji, Velthelaxx its caster, if Woji has none'),
(4800101,0,3,114,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 0 = 1: the beam is on'),
(4800102,0,0,2,20,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - channel object cleared (low half)'),
(4800102,0,1,2,21,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - channel object cleared (high half)'),
(4800102,0,2,2,144,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - channel spell cleared'),
(4800102,0,3,14,51187,0,0,0,2589822,0,11,18,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - Woji\'s 51187 off'),
(4800102,0,4,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 0 = 0: the beam is off'),
(4800102,0,5,115,6253002,86400000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - the evade beam pushed off a day: a pull inside its second does not keep it for the next evade'),
(4800102,0,6,0,0,0,0,0,0,0,0,0,6253001,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - The power of Elune shall be mine!'),
(4800103,0,0,0,0,0,0,0,0,0,0,0,6253002,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - Behold the power of Velthelaxx!'),
(4800103,0,1,114,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 1 = 1: said'),
(4800104,0,0,15,5484,0,0,0,0,0,1,8,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - Howl of Terror at the victim; the rest only once it lands'),
(4800104,0,1,114,2,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 2 = 1: Howl done'),
(4800105,0,0,15,8269,0,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - Enrage on himself; the rest only once it lands'),
(4800105,0,1,114,3,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 3 = 1: Enrage done'),
(4800106,0,0,15,18807,0,0,0,0,0,1,8,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - Mind Flay at the victim'),
(4800107,0,0,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 0 = 0 (Reset)'),
(4800107,0,1,114,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 1 = 0 (Reset)'),
(4800107,0,2,114,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 2 = 0 (Reset)'),
(4800107,0,3,114,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 3 = 0 (Reset)'),
(4800107,0,4,115,6253002,1000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - the beam 1 s into the evade (Reset: m_idleChannelTimer = 1 s)'),
(4800108,0,0,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 0 = 0 (Reset)'),
(4800108,0,1,114,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 1 = 0 (Reset)'),
(4800108,0,2,114,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 2 = 0 (Reset)'),
(4800108,0,3,114,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 3 = 0 (Reset)'),
(4800109,0,0,2,20,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - channel object cleared (low half)'),
(4800109,0,1,2,21,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - channel object cleared (high half)'),
(4800109,0,2,2,144,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - channel spell cleared'),
(4800109,0,3,14,51187,0,0,0,2589822,0,11,18,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - Woji\'s 51187 off'),
(4800109,0,4,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 0 = 0: the beam is off'),
(4800109,0,5,0,0,0,0,0,0,0,0,0,6253003,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - I serve in death?');
DELETE FROM `gameobject_scripts` WHERE `id` IN (32686);
INSERT INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(32686,0,0,10,12876,0,0,0,0,0,0,0,0,0,-1,7,-782.2100219726562,-63.2599983215332,-42.43000030517578,2.359999895095825,48004,'Fathom Stone - Baron Aquanis summoned'),
(32686,0,1,37,12,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,48004,'Fathom Stone - slot 12 = 1: Aquanis in progress');
DELETE FROM `gameobject_spawn_state` WHERE (`guid`=32682 AND `ord`=0);
INSERT INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
(32682,0,48003,0,0,0,0,0,'Portal of Aku\'mai: open at spawn once the shrine and Kelris are done (OnObjectCreate)');
DELETE FROM `gameobject_use_generic_script` WHERE (`entry`=21118 AND `script_id`=4800101) OR (`entry`=21119 AND `script_id`=4800101) OR (`entry`=21120 AND `script_id`=4800101) OR (`entry`=21121 AND `script_id`=4800101);
INSERT INTO `gameobject_use_generic_script` (`entry`,`script_id`,`condition_id`,`flags`,`comment`) VALUES
(21118,4800101,10048003,2,'Fire of Aku\'mai: lit, a wave, once Kelris is done (go_fire_of_akumai OnUse returns true)'),
(21119,4800101,10048003,2,'Fire of Aku\'mai: lit, a wave, once Kelris is done (go_fire_of_akumai OnUse returns true)'),
(21120,4800101,10048003,2,'Fire of Aku\'mai: lit, a wave, once Kelris is done (go_fire_of_akumai OnUse returns true)'),
(21121,4800101,10048003,2,'Fire of Aku\'mai: lit, a wave, once Kelris is done (go_fire_of_akumai OnUse returns true)');
DELETE FROM `generic_scripts` WHERE `id` IN (4800101,4800102,4800103,4800104,4800105,4800106,4800107,4800108);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(4800101,0,0,80,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Fire of Aku\'mai - lit (SetGoState ACTIVE)'),
(4800101,0,1,4,9,16,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Fire of Aku\'mai - No Interact'),
(4800101,0,2,37,11,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Fire of Aku\'mai - slot 11 = 1: the shrine in progress'),
(4800101,0,3,37,13,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Fire of Aku\'mai - slot 13 += 1: the fires lit (the C++ m_uiShrinesLit)'),
(4800101,0,4,113,4800102,3000,3000,0,0,0,0,0,0,0,0,0,0,0,0,0,14351,'Fire of Aku\'mai - fire 1: wave 1 in 3 s (m_uiSpawnMobsTimer[0])'),
(4800101,0,5,113,4800103,3000,3000,0,0,0,0,0,0,0,0,0,0,0,0,0,48007,'Fire of Aku\'mai - fire 2: wave 2 in 3 s (m_uiSpawnMobsTimer[1])'),
(4800101,0,6,113,4800104,3000,3000,0,0,0,0,0,0,0,0,0,0,0,0,0,48008,'Fire of Aku\'mai - fire 3: wave 3 in 3 s (m_uiSpawnMobsTimer[2])'),
(4800101,0,7,113,4800105,3000,3000,0,0,0,0,0,0,0,0,0,0,0,0,0,48009,'Fire of Aku\'mai - fire 4: wave 4 in 3 s (m_uiSpawnMobsTimer[3])'),
(4800101,0,8,113,4800107,5000,5000,0,0,0,0,0,0,0,0,0,0,0,0,0,48009,'Fire of Aku\'mai - fire 4: the end checked in 5 s, then each second (m_uiCheckEventEnd; before the 4th fire IsWaveEventFinished is false)'),
(4800102,0,0,10,4825,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.948974609375,-174.41299438476562,-25.8700008392334,3.0899999141693115,0,'Twilight Lord Kelris - wave 1: Aku\'mai Snapjaw at 0'),
(4800102,0,1,10,4825,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.8880004882812,-164.23800659179688,-25.8700008392334,3.0899999141693115,0,'Twilight Lord Kelris - wave 1: Aku\'mai Snapjaw at 1'),
(4800102,0,2,10,4825,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.8590087890625,-153.927001953125,-25.8799991607666,6.269999980926514,0,'Twilight Lord Kelris - wave 1: Aku\'mai Snapjaw at 5'),
(4800102,0,3,10,4825,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.875,-164.08900451660156,-25.8700008392334,6.269999980926514,0,'Twilight Lord Kelris - wave 1: Aku\'mai Snapjaw at 4'),
(4800103,0,0,10,4978,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.8880004882812,-164.23800659179688,-25.8700008392334,3.0899999141693115,0,'Twilight Lord Kelris - wave 2: Aku\'mai Servant at 1'),
(4800103,0,1,10,4978,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.875,-164.08900451660156,-25.8700008392334,6.269999980926514,0,'Twilight Lord Kelris - wave 2: Aku\'mai Servant at 4'),
(4800104,0,0,10,4815,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.948974609375,-174.41299438476562,-25.8700008392334,3.0899999141693115,0,'Twilight Lord Kelris - wave 3: Murkshallow Snapclaw at 0'),
(4800104,0,1,10,4815,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.9509887695312,-153.91099548339844,-25.8799991607666,3.0899999141693115,0,'Twilight Lord Kelris - wave 3: Murkshallow Snapclaw at 2'),
(4800104,0,2,10,4815,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.781982421875,-174.3520050048828,-25.8700008392334,6.269999980926514,0,'Twilight Lord Kelris - wave 3: Murkshallow Snapclaw at 3'),
(4800104,0,3,10,4815,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.875,-164.08900451660156,-25.8700008392334,6.269999980926514,0,'Twilight Lord Kelris - wave 3: Murkshallow Snapclaw at 4'),
(4800105,0,0,10,4977,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.948974609375,-176.91299438476562,-25.8700008392334,3.0899999141693115,0,'Twilight Lord Kelris - wave 4: Murkshallow Softshell at 0'),
(4800105,0,1,10,4977,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.948974609375,-174.41299438476562,-25.8700008392334,3.0899999141693115,0,'Twilight Lord Kelris - wave 4: Murkshallow Softshell at 0'),
(4800105,0,2,10,4977,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.8880004882812,-164.23800659179688,-25.8700008392334,3.0899999141693115,0,'Twilight Lord Kelris - wave 4: Murkshallow Softshell at 1'),
(4800105,0,3,10,4977,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.9509887695312,-153.91099548339844,-25.8799991607666,3.0899999141693115,0,'Twilight Lord Kelris - wave 4: Murkshallow Softshell at 2'),
(4800105,0,4,10,4977,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.781982421875,-174.3520050048828,-25.8700008392334,6.269999980926514,0,'Twilight Lord Kelris - wave 4: Murkshallow Softshell at 3'),
(4800105,0,5,10,4977,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.875,-164.08900451660156,-25.8700008392334,6.269999980926514,0,'Twilight Lord Kelris - wave 4: Murkshallow Softshell at 4'),
(4800105,0,6,10,4977,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.8590087890625,-156.427001953125,-25.8799991607666,6.269999980926514,0,'Twilight Lord Kelris - wave 4: Murkshallow Softshell at 5'),
(4800105,0,7,10,4977,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.8590087890625,-153.927001953125,-25.8799991607666,6.269999980926514,0,'Twilight Lord Kelris - wave 4: Murkshallow Softshell at 5'),
(4800106,0,0,25,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Blackfathom wave - walks (SetWalk(true))'),
(4800106,0,1,15,7741,2,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Blackfathom wave - Summoned Demon (visual)'),
(4800106,0,2,34,0,0,0,0,0,0,0,0,0,0,0,0,-818.8319702148438,-155.5760040283203,-25.792299270629883,0,0,'Blackfathom wave - home = Kelris\'s respawn point, o 0'),
(4800106,0,3,114,0,4832,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Blackfathom wave - data 0 = 4832: one of the shrine\'s (m_lWaveMobsGUIDList)'),
(4800106,0,4,49,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Blackfathom wave - SetInCombatWithZone'),
(4800107,0,0,87,0,0,0,0,32682,0,14,16,0,0,0,0,0,0,0,0,10048014,'Shrine of Aku\'mai - no wave mob alive, the portal opened by a script this session: shut (ResetDoorOrButton)'),
(4800107,0,1,12,32682,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,10048014,'Shrine of Aku\'mai - no wave mob alive, the portal open (OnObjectCreate after a load): shut (DoUseDoorOrButton toggles)'),
(4800107,0,2,11,32682,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,10048014,'Shrine of Aku\'mai - no wave mob alive, the portal shut: the Portal of Aku\'mai opens (DoUseDoorOrButton)'),
(4800107,0,3,37,11,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,10048013,'Shrine of Aku\'mai - no wave mob alive: slot 11 = 3, the shrine done'),
(4800107,0,4,113,4800107,1000,1000,0,0,0,0,0,0,0,0,0,0,0,0,0,229213,'Shrine of Aku\'mai - still in progress: again in 1 s'),
(4800108,0,0,37,12,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Baron Aquanis - dead: slot 12 = 3 (OnCreatureDeath)');
DELETE FROM `instance_data_slot` WHERE (`map`=48 AND `slot`=10) OR (`map`=48 AND `slot`=11) OR (`map`=48 AND `slot`=12) OR (`map`=48 AND `slot`=13);
INSERT INTO `instance_data_slot` (`map`,`slot`,`flags`,`name`) VALUES
(48,10,17,'Twilight Lord Kelris (TYPE_KELRIS)'),
(48,11,17,'the shrine (TYPE_SHRINE)'),
(48,12,17,'Baron Aquanis (TYPE_AQUANIS)'),
(48,13,4,'fires lit (m_uiShrinesLit, not saved)');
DELETE FROM `instance_hook_script` WHERE (`map`=48 AND `event`=1 AND `entry`=12876 AND `script_id`=4800108);
INSERT INTO `instance_hook_script` (`map`,`event`,`entry`,`script_id`,`condition_id`,`comment`) VALUES
(48,1,12876,4800108,0,'Baron Aquanis: dead -> slot 12 = 3 (OnCreatureDeath; the rows\' store only)');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(229213,34,11,1,0,0,0),
(229561,1071,1,0,0,0,2),
(35023,1041,19,2,0,0,2),
(48007,34,13,2,0,0,0),
(48009,34,13,4,0,0,0),
(531080,1071,2,0,0,0,2),
(531413,1071,3,0,0,0,2),
(807003,1041,49,2,0,0,2);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (62530) AND `ai_name`='';
DELETE FROM `conditions` WHERE `condition_entry` IN (10048003,10048010,10048011,10048012,10048013,10048014,10048025,10048026,10048027,10048028);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(10048003,-1,43001,8506,0,0,0),
(10048010,1071,0,4832,0,0,0),
(10048011,-1,116,10048010,0,0,0),
(10048012,1080,10048011,533,2,1,1),
(10048013,-1,229213,10048012,0,0,0),
(10048014,-1,10048013,8506,0,0,0),
(10048025,-1,807003,229561,0,0,0),
(10048026,-1,807003,531080,0,0,0),
(10048027,-1,35023,531413,0,0,0),
(10048028,1,51187,-1,0,0,3);
DELETE FROM `creature_ai_events` WHERE `id` IN (6253001,6253002,6253003,6253004,6253005,6253006,6253007,6253008,6253009,6253010);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(6253001,62530,329152,1,0,100,129,1000,1000,1000,1000,4800101,0,0,'Velthelaxx the Defiler - idle: the beam on Woji, 1 s after a reset, again 1 s after it went off'),
(6253002,62530,999,38,0,100,128,0,0,0,0,4800101,0,0,'Velthelaxx the Defiler - evade + 1 s (armed by 6253008): the beam, out of combat'),
(6253003,62530,0,4,0,100,0,0,0,0,0,4800102,0,0,'Velthelaxx the Defiler - aggro: beam off, aggro line (velt:59-64)'),
(6253004,62530,10048025,0,0,100,129,100,100,100,100,4800103,0,0,'Velthelaxx the Defiler - below 50 %: the half-health line, once (velt:85-89)'),
(6253005,62530,10048026,0,0,100,141,100,100,100,100,4800104,0,0,'Velthelaxx the Defiler - below 50 %: Howl of Terror, tried every update until it lands (velt:91-95)'),
(6253006,62530,10048027,0,0,100,141,100,100,100,100,4800105,0,0,'Velthelaxx the Defiler - below 20 %: Enrage, tried every update until it lands (velt:98-104)'),
(6253007,62530,0,0,0,100,141,1000,1000,16000,19000,4800106,0,0,'Velthelaxx the Defiler - Mind Flay: 1 s, then 16-19 s after each cast that lands (velt:107-116)'),
(6253008,62530,0,7,0,100,0,0,0,0,0,4800107,0,0,'Velthelaxx the Defiler - evade: Reset (data 0-3), the beam in 1 s'),
(6253009,62530,0,11,0,100,1,0,0,0,0,4800108,0,0,'Velthelaxx the Defiler - spawned: Reset (data 0-3)'),
(6253010,62530,0,6,0,100,0,0,0,0,0,4800109,0,0,'Velthelaxx the Defiler - death: beam off, death line (velt:66-70)');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (4800101,4800102,4800103,4800104,4800105,4800106,4800107,4800108,4800109);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(4800101,0,0,2,20,0,1,0,2589822,0,11,24,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - channel object = Woji (no Woji: nothing)'),
(4800101,0,1,2,144,51187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - channel spell = 51187'),
(4800101,0,2,74,51187,0,1,0,2589822,0,11,18,0,0,0,0,0,0,0,0,10048028,'Velthelaxx the Defiler - 51187 on Woji, Velthelaxx its caster, if Woji has none'),
(4800101,0,3,114,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 0 = 1: the beam is on'),
(4800102,0,0,2,20,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - channel object cleared (low half)'),
(4800102,0,1,2,21,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - channel object cleared (high half)'),
(4800102,0,2,2,144,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - channel spell cleared'),
(4800102,0,3,14,51187,0,0,0,2589822,0,11,18,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - Woji\'s 51187 off'),
(4800102,0,4,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 0 = 0: the beam is off'),
(4800102,0,5,115,6253002,86400000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - the evade beam pushed off a day: a pull inside its second does not keep it for the next evade'),
(4800102,0,6,0,0,0,0,0,0,0,0,0,6253001,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - The power of Elune shall be mine!'),
(4800103,0,0,0,0,0,0,0,0,0,0,0,6253002,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - Behold the power of Velthelaxx!'),
(4800103,0,1,114,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 1 = 1: said'),
(4800104,0,0,15,5484,0,0,0,0,0,1,8,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - Howl of Terror at the victim; the rest only once it lands'),
(4800104,0,1,114,2,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 2 = 1: Howl done'),
(4800105,0,0,15,8269,0,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - Enrage on himself; the rest only once it lands'),
(4800105,0,1,114,3,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 3 = 1: Enrage done'),
(4800106,0,0,15,18807,0,0,0,0,0,1,8,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - Mind Flay at the victim'),
(4800107,0,0,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 0 = 0 (Reset)'),
(4800107,0,1,114,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 1 = 0 (Reset)'),
(4800107,0,2,114,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 2 = 0 (Reset)'),
(4800107,0,3,114,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 3 = 0 (Reset)'),
(4800107,0,4,115,6253002,1000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - the beam 1 s into the evade (Reset: m_idleChannelTimer = 1 s)'),
(4800108,0,0,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 0 = 0 (Reset)'),
(4800108,0,1,114,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 1 = 0 (Reset)'),
(4800108,0,2,114,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 2 = 0 (Reset)'),
(4800108,0,3,114,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 3 = 0 (Reset)'),
(4800109,0,0,2,20,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - channel object cleared (low half)'),
(4800109,0,1,2,21,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - channel object cleared (high half)'),
(4800109,0,2,2,144,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - channel spell cleared'),
(4800109,0,3,14,51187,0,0,0,2589822,0,11,18,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - Woji\'s 51187 off'),
(4800109,0,4,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 0 = 0: the beam is off'),
(4800109,0,5,0,0,0,0,0,0,0,0,0,6253003,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - I serve in death?');
DELETE FROM `gameobject_scripts` WHERE `id` IN (32686);
INSERT INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(32686,0,0,10,12876,0,0,0,0,0,0,0,0,0,-1,7,-782.2100219726562,-63.2599983215332,-42.43000030517578,2.359999895095825,48004,'Fathom Stone - Baron Aquanis summoned'),
(32686,0,1,37,12,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,48004,'Fathom Stone - slot 12 = 1: Aquanis in progress');
DELETE FROM `gameobject_spawn_state` WHERE (`guid`=32682 AND `ord`=0);
INSERT INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
(32682,0,48003,0,0,0,0,0,'Portal of Aku\'mai: open at spawn once the shrine and Kelris are done (OnObjectCreate)');
DELETE FROM `gameobject_use_generic_script` WHERE (`entry`=21118 AND `script_id`=4800101) OR (`entry`=21119 AND `script_id`=4800101) OR (`entry`=21120 AND `script_id`=4800101) OR (`entry`=21121 AND `script_id`=4800101);
INSERT INTO `gameobject_use_generic_script` (`entry`,`script_id`,`condition_id`,`flags`,`comment`) VALUES
(21118,4800101,10048003,2,'Fire of Aku\'mai: lit, a wave, once Kelris is done (go_fire_of_akumai OnUse returns true)'),
(21119,4800101,10048003,2,'Fire of Aku\'mai: lit, a wave, once Kelris is done (go_fire_of_akumai OnUse returns true)'),
(21120,4800101,10048003,2,'Fire of Aku\'mai: lit, a wave, once Kelris is done (go_fire_of_akumai OnUse returns true)'),
(21121,4800101,10048003,2,'Fire of Aku\'mai: lit, a wave, once Kelris is done (go_fire_of_akumai OnUse returns true)');
DELETE FROM `generic_scripts` WHERE `id` IN (4800101,4800102,4800103,4800104,4800105,4800106,4800107,4800108);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(4800101,0,0,80,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Fire of Aku\'mai - lit (SetGoState ACTIVE)'),
(4800101,0,1,4,9,16,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Fire of Aku\'mai - No Interact'),
(4800101,0,2,37,11,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Fire of Aku\'mai - slot 11 = 1: the shrine in progress'),
(4800101,0,3,37,13,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Fire of Aku\'mai - slot 13 += 1: the fires lit (the C++ m_uiShrinesLit)'),
(4800101,0,4,113,4800102,3000,3000,0,0,0,0,0,0,0,0,0,0,0,0,0,14351,'Fire of Aku\'mai - fire 1: wave 1 in 3 s (m_uiSpawnMobsTimer[0])'),
(4800101,0,5,113,4800103,3000,3000,0,0,0,0,0,0,0,0,0,0,0,0,0,48007,'Fire of Aku\'mai - fire 2: wave 2 in 3 s (m_uiSpawnMobsTimer[1])'),
(4800101,0,6,113,4800104,3000,3000,0,0,0,0,0,0,0,0,0,0,0,0,0,48008,'Fire of Aku\'mai - fire 3: wave 3 in 3 s (m_uiSpawnMobsTimer[2])'),
(4800101,0,7,113,4800105,3000,3000,0,0,0,0,0,0,0,0,0,0,0,0,0,48009,'Fire of Aku\'mai - fire 4: wave 4 in 3 s (m_uiSpawnMobsTimer[3])'),
(4800101,0,8,113,4800107,5000,5000,0,0,0,0,0,0,0,0,0,0,0,0,0,48009,'Fire of Aku\'mai - fire 4: the end checked in 5 s, then each second (m_uiCheckEventEnd; before the 4th fire IsWaveEventFinished is false)'),
(4800102,0,0,10,4825,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.948974609375,-174.41299438476562,-25.8700008392334,3.0899999141693115,0,'Twilight Lord Kelris - wave 1: Aku\'mai Snapjaw at 0'),
(4800102,0,1,10,4825,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.8880004882812,-164.23800659179688,-25.8700008392334,3.0899999141693115,0,'Twilight Lord Kelris - wave 1: Aku\'mai Snapjaw at 1'),
(4800102,0,2,10,4825,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.8590087890625,-153.927001953125,-25.8799991607666,6.269999980926514,0,'Twilight Lord Kelris - wave 1: Aku\'mai Snapjaw at 5'),
(4800102,0,3,10,4825,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.875,-164.08900451660156,-25.8700008392334,6.269999980926514,0,'Twilight Lord Kelris - wave 1: Aku\'mai Snapjaw at 4'),
(4800103,0,0,10,4978,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.8880004882812,-164.23800659179688,-25.8700008392334,3.0899999141693115,0,'Twilight Lord Kelris - wave 2: Aku\'mai Servant at 1'),
(4800103,0,1,10,4978,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.875,-164.08900451660156,-25.8700008392334,6.269999980926514,0,'Twilight Lord Kelris - wave 2: Aku\'mai Servant at 4'),
(4800104,0,0,10,4815,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.948974609375,-174.41299438476562,-25.8700008392334,3.0899999141693115,0,'Twilight Lord Kelris - wave 3: Murkshallow Snapclaw at 0'),
(4800104,0,1,10,4815,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.9509887695312,-153.91099548339844,-25.8799991607666,3.0899999141693115,0,'Twilight Lord Kelris - wave 3: Murkshallow Snapclaw at 2'),
(4800104,0,2,10,4815,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.781982421875,-174.3520050048828,-25.8700008392334,6.269999980926514,0,'Twilight Lord Kelris - wave 3: Murkshallow Snapclaw at 3'),
(4800104,0,3,10,4815,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.875,-164.08900451660156,-25.8700008392334,6.269999980926514,0,'Twilight Lord Kelris - wave 3: Murkshallow Snapclaw at 4'),
(4800105,0,0,10,4977,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.948974609375,-176.91299438476562,-25.8700008392334,3.0899999141693115,0,'Twilight Lord Kelris - wave 4: Murkshallow Softshell at 0'),
(4800105,0,1,10,4977,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.948974609375,-174.41299438476562,-25.8700008392334,3.0899999141693115,0,'Twilight Lord Kelris - wave 4: Murkshallow Softshell at 0'),
(4800105,0,2,10,4977,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.8880004882812,-164.23800659179688,-25.8700008392334,3.0899999141693115,0,'Twilight Lord Kelris - wave 4: Murkshallow Softshell at 1'),
(4800105,0,3,10,4977,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.9509887695312,-153.91099548339844,-25.8799991607666,3.0899999141693115,0,'Twilight Lord Kelris - wave 4: Murkshallow Softshell at 2'),
(4800105,0,4,10,4977,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.781982421875,-174.3520050048828,-25.8700008392334,6.269999980926514,0,'Twilight Lord Kelris - wave 4: Murkshallow Softshell at 3'),
(4800105,0,5,10,4977,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.875,-164.08900451660156,-25.8700008392334,6.269999980926514,0,'Twilight Lord Kelris - wave 4: Murkshallow Softshell at 4'),
(4800105,0,6,10,4977,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.8590087890625,-156.427001953125,-25.8799991607666,6.269999980926514,0,'Twilight Lord Kelris - wave 4: Murkshallow Softshell at 5'),
(4800105,0,7,10,4977,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.8590087890625,-153.927001953125,-25.8799991607666,6.269999980926514,0,'Twilight Lord Kelris - wave 4: Murkshallow Softshell at 5'),
(4800106,0,0,25,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Blackfathom wave - walks (SetWalk(true))'),
(4800106,0,1,15,7741,2,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Blackfathom wave - Summoned Demon (visual)'),
(4800106,0,2,34,0,0,0,0,0,0,0,0,0,0,0,0,-818.8319702148438,-155.5760040283203,-25.792299270629883,0,0,'Blackfathom wave - home = Kelris\'s respawn point, o 0'),
(4800106,0,3,114,0,4832,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Blackfathom wave - data 0 = 4832: one of the shrine\'s (m_lWaveMobsGUIDList)'),
(4800106,0,4,49,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Blackfathom wave - SetInCombatWithZone'),
(4800107,0,0,87,0,0,0,0,32682,0,14,16,0,0,0,0,0,0,0,0,10048014,'Shrine of Aku\'mai - no wave mob alive, the portal opened by a script this session: shut (ResetDoorOrButton)'),
(4800107,0,1,12,32682,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,10048014,'Shrine of Aku\'mai - no wave mob alive, the portal open (OnObjectCreate after a load): shut (DoUseDoorOrButton toggles)'),
(4800107,0,2,11,32682,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,10048014,'Shrine of Aku\'mai - no wave mob alive, the portal shut: the Portal of Aku\'mai opens (DoUseDoorOrButton)'),
(4800107,0,3,37,11,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,10048013,'Shrine of Aku\'mai - no wave mob alive: slot 11 = 3, the shrine done'),
(4800107,0,4,113,4800107,1000,1000,0,0,0,0,0,0,0,0,0,0,0,0,0,229213,'Shrine of Aku\'mai - still in progress: again in 1 s'),
(4800108,0,0,37,12,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Baron Aquanis - dead: slot 12 = 3 (OnCreatureDeath)');
DELETE FROM `instance_data_slot` WHERE (`map`=48 AND `slot`=10) OR (`map`=48 AND `slot`=11) OR (`map`=48 AND `slot`=12) OR (`map`=48 AND `slot`=13);
INSERT INTO `instance_data_slot` (`map`,`slot`,`flags`,`name`) VALUES
(48,10,17,'Twilight Lord Kelris (TYPE_KELRIS)'),
(48,11,17,'the shrine (TYPE_SHRINE)'),
(48,12,17,'Baron Aquanis (TYPE_AQUANIS)'),
(48,13,4,'fires lit (m_uiShrinesLit, not saved)');
DELETE FROM `instance_hook_script` WHERE (`map`=48 AND `event`=1 AND `entry`=12876 AND `script_id`=4800108);
INSERT INTO `instance_hook_script` (`map`,`event`,`entry`,`script_id`,`condition_id`,`comment`) VALUES
(48,1,12876,4800108,0,'Baron Aquanis: dead -> slot 12 = 3 (OnCreatureDeath; the rows\' store only)');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(229213,34,11,1,0,0,0),
(229561,1071,1,0,0,0,2),
(35023,1041,19,2,0,0,2),
(48007,34,13,2,0,0,0),
(48009,34,13,4,0,0,0),
(531080,1071,2,0,0,0,2),
(531413,1071,3,0,0,0,2),
(807003,1041,49,2,0,0,2);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (62530) AND `ai_name`='';
DELETE FROM `conditions` WHERE `condition_entry` IN (10048003,10048010,10048011,10048012,10048013,10048014,10048025,10048026,10048027,10048028);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(10048003,-1,43001,8506,0,0,0),
(10048010,1071,0,4832,0,0,0),
(10048011,-1,116,10048010,0,0,0),
(10048012,1080,10048011,533,2,1,1),
(10048013,-1,229213,10048012,0,0,0),
(10048014,-1,10048013,8506,0,0,0),
(10048025,-1,807003,229561,0,0,0),
(10048026,-1,807003,531080,0,0,0),
(10048027,-1,35023,531413,0,0,0),
(10048028,1,51187,-1,0,0,3);
DELETE FROM `creature_ai_events` WHERE `id` IN (6253001,6253002,6253003,6253004,6253005,6253006,6253007,6253008,6253009,6253010);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(6253001,62530,329152,1,0,100,129,1000,1000,1000,1000,4800101,0,0,'Velthelaxx the Defiler - idle: the beam on Woji, 1 s after a reset, again 1 s after it went off'),
(6253002,62530,999,38,0,100,128,0,0,0,0,4800101,0,0,'Velthelaxx the Defiler - evade + 1 s (armed by 6253008): the beam, out of combat'),
(6253003,62530,0,4,0,100,0,0,0,0,0,4800102,0,0,'Velthelaxx the Defiler - aggro: beam off, aggro line (velt:59-64)'),
(6253004,62530,10048025,0,0,100,129,100,100,100,100,4800103,0,0,'Velthelaxx the Defiler - below 50 %: the half-health line, once (velt:85-89)'),
(6253005,62530,10048026,0,0,100,141,100,100,100,100,4800104,0,0,'Velthelaxx the Defiler - below 50 %: Howl of Terror, tried every update until it lands (velt:91-95)'),
(6253006,62530,10048027,0,0,100,141,100,100,100,100,4800105,0,0,'Velthelaxx the Defiler - below 20 %: Enrage, tried every update until it lands (velt:98-104)'),
(6253007,62530,0,0,0,100,141,1000,1000,16000,19000,4800106,0,0,'Velthelaxx the Defiler - Mind Flay: 1 s, then 16-19 s after each cast that lands (velt:107-116)'),
(6253008,62530,0,7,0,100,0,0,0,0,0,4800107,0,0,'Velthelaxx the Defiler - evade: Reset (data 0-3), the beam in 1 s'),
(6253009,62530,0,11,0,100,1,0,0,0,0,4800108,0,0,'Velthelaxx the Defiler - spawned: Reset (data 0-3)'),
(6253010,62530,0,6,0,100,0,0,0,0,0,4800109,0,0,'Velthelaxx the Defiler - death: beam off, death line (velt:66-70)');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (4800101,4800102,4800103,4800104,4800105,4800106,4800107,4800108,4800109);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(4800101,0,0,2,20,0,1,0,2589822,0,11,24,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - channel object = Woji (no Woji: nothing)'),
(4800101,0,1,2,144,51187,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - channel spell = 51187'),
(4800101,0,2,74,51187,0,1,0,2589822,0,11,18,0,0,0,0,0,0,0,0,10048028,'Velthelaxx the Defiler - 51187 on Woji, Velthelaxx its caster, if Woji has none'),
(4800101,0,3,114,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 0 = 1: the beam is on'),
(4800102,0,0,2,20,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - channel object cleared (low half)'),
(4800102,0,1,2,21,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - channel object cleared (high half)'),
(4800102,0,2,2,144,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - channel spell cleared'),
(4800102,0,3,14,51187,0,0,0,2589822,0,11,18,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - Woji\'s 51187 off'),
(4800102,0,4,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 0 = 0: the beam is off'),
(4800102,0,5,115,6253002,86400000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - the evade beam pushed off a day: a pull inside its second does not keep it for the next evade'),
(4800102,0,6,0,0,0,0,0,0,0,0,0,6253001,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - The power of Elune shall be mine!'),
(4800103,0,0,0,0,0,0,0,0,0,0,0,6253002,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - Behold the power of Velthelaxx!'),
(4800103,0,1,114,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 1 = 1: said'),
(4800104,0,0,15,5484,0,0,0,0,0,1,8,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - Howl of Terror at the victim; the rest only once it lands'),
(4800104,0,1,114,2,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 2 = 1: Howl done'),
(4800105,0,0,15,8269,0,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - Enrage on himself; the rest only once it lands'),
(4800105,0,1,114,3,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 3 = 1: Enrage done'),
(4800106,0,0,15,18807,0,0,0,0,0,1,8,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - Mind Flay at the victim'),
(4800107,0,0,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 0 = 0 (Reset)'),
(4800107,0,1,114,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 1 = 0 (Reset)'),
(4800107,0,2,114,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 2 = 0 (Reset)'),
(4800107,0,3,114,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 3 = 0 (Reset)'),
(4800107,0,4,115,6253002,1000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - the beam 1 s into the evade (Reset: m_idleChannelTimer = 1 s)'),
(4800108,0,0,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 0 = 0 (Reset)'),
(4800108,0,1,114,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 1 = 0 (Reset)'),
(4800108,0,2,114,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 2 = 0 (Reset)'),
(4800108,0,3,114,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 3 = 0 (Reset)'),
(4800109,0,0,2,20,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - channel object cleared (low half)'),
(4800109,0,1,2,21,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - channel object cleared (high half)'),
(4800109,0,2,2,144,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - channel spell cleared'),
(4800109,0,3,14,51187,0,0,0,2589822,0,11,18,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - Woji\'s 51187 off'),
(4800109,0,4,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - data 0 = 0: the beam is off'),
(4800109,0,5,0,0,0,0,0,0,0,0,0,6253003,0,0,0,0,0,0,0,0,'Velthelaxx the Defiler - I serve in death?');
DELETE FROM `gameobject_scripts` WHERE `id` IN (32686);
INSERT INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(32686,0,0,10,12876,0,0,0,0,0,0,0,0,0,-1,7,-782.2100219726562,-63.2599983215332,-42.43000030517578,2.359999895095825,48004,'Fathom Stone - Baron Aquanis summoned'),
(32686,0,1,37,12,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,48004,'Fathom Stone - slot 12 = 1: Aquanis in progress');
DELETE FROM `gameobject_spawn_state` WHERE (`guid`=32682 AND `ord`=0);
INSERT INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
(32682,0,48003,0,0,0,0,0,'Portal of Aku\'mai: open at spawn once the shrine and Kelris are done (OnObjectCreate)');
DELETE FROM `gameobject_use_generic_script` WHERE (`entry`=21118 AND `script_id`=4800101) OR (`entry`=21119 AND `script_id`=4800101) OR (`entry`=21120 AND `script_id`=4800101) OR (`entry`=21121 AND `script_id`=4800101);
INSERT INTO `gameobject_use_generic_script` (`entry`,`script_id`,`condition_id`,`flags`,`comment`) VALUES
(21118,4800101,10048003,2,'Fire of Aku\'mai: lit, a wave, once Kelris is done (go_fire_of_akumai OnUse returns true)'),
(21119,4800101,10048003,2,'Fire of Aku\'mai: lit, a wave, once Kelris is done (go_fire_of_akumai OnUse returns true)'),
(21120,4800101,10048003,2,'Fire of Aku\'mai: lit, a wave, once Kelris is done (go_fire_of_akumai OnUse returns true)'),
(21121,4800101,10048003,2,'Fire of Aku\'mai: lit, a wave, once Kelris is done (go_fire_of_akumai OnUse returns true)');
DELETE FROM `generic_scripts` WHERE `id` IN (4800101,4800102,4800103,4800104,4800105,4800106,4800107,4800108);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(4800101,0,0,80,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Fire of Aku\'mai - lit (SetGoState ACTIVE)'),
(4800101,0,1,4,9,16,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Fire of Aku\'mai - No Interact'),
(4800101,0,2,37,11,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Fire of Aku\'mai - slot 11 = 1: the shrine in progress'),
(4800101,0,3,37,13,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Fire of Aku\'mai - slot 13 += 1: the fires lit (the C++ m_uiShrinesLit)'),
(4800101,0,4,113,4800102,3000,3000,0,0,0,0,0,0,0,0,0,0,0,0,0,14351,'Fire of Aku\'mai - fire 1: wave 1 in 3 s (m_uiSpawnMobsTimer[0])'),
(4800101,0,5,113,4800103,3000,3000,0,0,0,0,0,0,0,0,0,0,0,0,0,48007,'Fire of Aku\'mai - fire 2: wave 2 in 3 s (m_uiSpawnMobsTimer[1])'),
(4800101,0,6,113,4800104,3000,3000,0,0,0,0,0,0,0,0,0,0,0,0,0,48008,'Fire of Aku\'mai - fire 3: wave 3 in 3 s (m_uiSpawnMobsTimer[2])'),
(4800101,0,7,113,4800105,3000,3000,0,0,0,0,0,0,0,0,0,0,0,0,0,48009,'Fire of Aku\'mai - fire 4: wave 4 in 3 s (m_uiSpawnMobsTimer[3])'),
(4800101,0,8,113,4800107,5000,5000,0,0,0,0,0,0,0,0,0,0,0,0,0,48009,'Fire of Aku\'mai - fire 4: the end checked in 5 s, then each second (m_uiCheckEventEnd; before the 4th fire IsWaveEventFinished is false)'),
(4800102,0,0,10,4825,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.948974609375,-174.41299438476562,-25.8700008392334,3.0899999141693115,0,'Twilight Lord Kelris - wave 1: Aku\'mai Snapjaw at 0'),
(4800102,0,1,10,4825,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.8880004882812,-164.23800659179688,-25.8700008392334,3.0899999141693115,0,'Twilight Lord Kelris - wave 1: Aku\'mai Snapjaw at 1'),
(4800102,0,2,10,4825,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.8590087890625,-153.927001953125,-25.8799991607666,6.269999980926514,0,'Twilight Lord Kelris - wave 1: Aku\'mai Snapjaw at 5'),
(4800102,0,3,10,4825,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.875,-164.08900451660156,-25.8700008392334,6.269999980926514,0,'Twilight Lord Kelris - wave 1: Aku\'mai Snapjaw at 4'),
(4800103,0,0,10,4978,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.8880004882812,-164.23800659179688,-25.8700008392334,3.0899999141693115,0,'Twilight Lord Kelris - wave 2: Aku\'mai Servant at 1'),
(4800103,0,1,10,4978,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.875,-164.08900451660156,-25.8700008392334,6.269999980926514,0,'Twilight Lord Kelris - wave 2: Aku\'mai Servant at 4'),
(4800104,0,0,10,4815,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.948974609375,-174.41299438476562,-25.8700008392334,3.0899999141693115,0,'Twilight Lord Kelris - wave 3: Murkshallow Snapclaw at 0'),
(4800104,0,1,10,4815,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.9509887695312,-153.91099548339844,-25.8799991607666,3.0899999141693115,0,'Twilight Lord Kelris - wave 3: Murkshallow Snapclaw at 2'),
(4800104,0,2,10,4815,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.781982421875,-174.3520050048828,-25.8700008392334,6.269999980926514,0,'Twilight Lord Kelris - wave 3: Murkshallow Snapclaw at 3'),
(4800104,0,3,10,4815,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.875,-164.08900451660156,-25.8700008392334,6.269999980926514,0,'Twilight Lord Kelris - wave 3: Murkshallow Snapclaw at 4'),
(4800105,0,0,10,4977,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.948974609375,-176.91299438476562,-25.8700008392334,3.0899999141693115,0,'Twilight Lord Kelris - wave 4: Murkshallow Softshell at 0'),
(4800105,0,1,10,4977,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.948974609375,-174.41299438476562,-25.8700008392334,3.0899999141693115,0,'Twilight Lord Kelris - wave 4: Murkshallow Softshell at 0'),
(4800105,0,2,10,4977,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.8880004882812,-164.23800659179688,-25.8700008392334,3.0899999141693115,0,'Twilight Lord Kelris - wave 4: Murkshallow Softshell at 1'),
(4800105,0,3,10,4977,0,0,0,27424,0,11,18,0,4800106,-1,7,-768.9509887695312,-153.91099548339844,-25.8799991607666,3.0899999141693115,0,'Twilight Lord Kelris - wave 4: Murkshallow Softshell at 2'),
(4800105,0,4,10,4977,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.781982421875,-174.3520050048828,-25.8700008392334,6.269999980926514,0,'Twilight Lord Kelris - wave 4: Murkshallow Softshell at 3'),
(4800105,0,5,10,4977,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.875,-164.08900451660156,-25.8700008392334,6.269999980926514,0,'Twilight Lord Kelris - wave 4: Murkshallow Softshell at 4'),
(4800105,0,6,10,4977,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.8590087890625,-156.427001953125,-25.8799991607666,6.269999980926514,0,'Twilight Lord Kelris - wave 4: Murkshallow Softshell at 5'),
(4800105,0,7,10,4977,0,0,0,27424,0,11,18,0,4800106,-1,7,-867.8590087890625,-153.927001953125,-25.8799991607666,6.269999980926514,0,'Twilight Lord Kelris - wave 4: Murkshallow Softshell at 5'),
(4800106,0,0,25,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Blackfathom wave - walks (SetWalk(true))'),
(4800106,0,1,15,7741,2,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Blackfathom wave - Summoned Demon (visual)'),
(4800106,0,2,34,0,0,0,0,0,0,0,0,0,0,0,0,-818.8319702148438,-155.5760040283203,-25.792299270629883,0,0,'Blackfathom wave - home = Kelris\'s respawn point, o 0'),
(4800106,0,3,114,0,4832,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Blackfathom wave - data 0 = 4832: one of the shrine\'s (m_lWaveMobsGUIDList)'),
(4800106,0,4,49,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Blackfathom wave - SetInCombatWithZone'),
(4800107,0,0,87,0,0,0,0,32682,0,14,16,0,0,0,0,0,0,0,0,10048014,'Shrine of Aku\'mai - no wave mob alive, the portal opened by a script this session: shut (ResetDoorOrButton)'),
(4800107,0,1,12,32682,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,10048014,'Shrine of Aku\'mai - no wave mob alive, the portal open (OnObjectCreate after a load): shut (DoUseDoorOrButton toggles)'),
(4800107,0,2,11,32682,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,10048014,'Shrine of Aku\'mai - no wave mob alive, the portal shut: the Portal of Aku\'mai opens (DoUseDoorOrButton)'),
(4800107,0,3,37,11,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,10048013,'Shrine of Aku\'mai - no wave mob alive: slot 11 = 3, the shrine done'),
(4800107,0,4,113,4800107,1000,1000,0,0,0,0,0,0,0,0,0,0,0,0,0,229213,'Shrine of Aku\'mai - still in progress: again in 1 s'),
(4800108,0,0,37,12,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Baron Aquanis - dead: slot 12 = 3 (OnCreatureDeath)');
DELETE FROM `instance_data_slot` WHERE (`map`=48 AND `slot`=10) OR (`map`=48 AND `slot`=11) OR (`map`=48 AND `slot`=12) OR (`map`=48 AND `slot`=13);
INSERT INTO `instance_data_slot` (`map`,`slot`,`flags`,`name`) VALUES
(48,10,17,'Twilight Lord Kelris (TYPE_KELRIS)'),
(48,11,17,'the shrine (TYPE_SHRINE)'),
(48,12,17,'Baron Aquanis (TYPE_AQUANIS)'),
(48,13,4,'fires lit (m_uiShrinesLit, not saved)');
DELETE FROM `instance_hook_script` WHERE (`map`=48 AND `event`=1 AND `entry`=12876 AND `script_id`=4800108);
INSERT INTO `instance_hook_script` (`map`,`event`,`entry`,`script_id`,`condition_id`,`comment`) VALUES
(48,1,12876,4800108,0,'Baron Aquanis: dead -> slot 12 = 3 (OnCreatureDeath; the rows\' store only)');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(229213,34,11,1,0,0,0),
(229561,1071,1,0,0,0,2),
(35023,1041,19,2,0,0,2),
(48007,34,13,2,0,0,0),
(48009,34,13,4,0,0,0),
(531080,1071,2,0,0,0,2),
(531413,1071,3,0,0,0,2),
(807003,1041,49,2,0,0,2);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (62530) AND `ai_name`='';
