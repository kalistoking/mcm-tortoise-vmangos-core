-- Rows of this module: what stands in for its C++ where the module's C++ switch is off (the installer applies
-- *.rows.sql only there). Idempotent.
DELETE FROM `creature_ai_events` WHERE `id` IN (1592801, 1592802, 1592803, 1592804, 1592805, 1592806, 1592807, 1592808, 1592809, 1592901, 1592902, 1592903, 1592907, 1593001, 1593002, 1593003, 1593007, 1593111, 1593112, 1593113, 1593116, 1593117, 1593118, 1593121, 1593201, 1593203, 1593204, 1593601, 1593602, 1593603, 1593623, 1595201, 1595202, 1595203, 1595204, 1595211, 1595212, 1595213, 1595214, 1595216, 1595217, 1595218, 1595311, 1595312, 1595313, 1595314, 1595315, 1595316, 1595401, 1595402, 1595403, 1595422, 1595423, 1595424, 1595425, 1595426, 1595427, 1595428, 1595429, 1595601, 1595602, 1595603, 1595604, 1595605, 1595614, 1595616, 1598901, 1598902, 1598903, 1598926, 1599002, 1599003, 1599016, 1601101, 1601102, 1601103, 1601104, 1601111, 1601118, 1601119, 1602801, 1602802, 1602803, 1602811, 1602812, 1602813, 1602814, 1605611, 1605612, 1605613, 1605711, 1605712, 1606001, 1606002, 1606003, 1606018, 1606019, 1606020, 1606021, 1606022, 1606101, 1606102, 1606103, 1606112, 1606113, 1606115, 1606117, 1606121, 1606122, 1606123, 1606124, 1606125, 1606126, 1606202, 1606204, 1606205, 1606207, 1606208, 1606209, 1606210, 1606211, 1606212, 1606213, 1606214, 1606215, 1606216, 1606217, 1606218, 1606302, 1606304, 1606305, 1606307, 1606308, 1606309, 1606310, 1606311, 1606312, 1606313, 1606314, 1606315, 1606316, 1606402, 1606404, 1606405, 1606407, 1606408, 1606409, 1606410, 1606411, 1606412, 1606413, 1606414, 1606415, 1606416, 1606502, 1606504, 1606505, 1606507, 1606508, 1606509, 1606510, 1606511, 1606512, 1606513, 1606514, 1606515, 1606516, 1606517, 1613711, 1613712, 1613713, 1613714, 1613715, 1613716, 1613717, 1613718, 1613719, 1615611, 1616411, 1616412, 1616413, 1616414, 1616415, 1616811, 1616812, 1616813, 1616814, 1616815, 1621801, 1621802, 1623601, 1623605, 1623606, 1624311, 1624312, 1624313, 1624314, 1636011, 1636012, 1637501, 1640011, 1640012, 1640013, 1640014, 1642711, 1642713, 1642811, 1642813, 1642911, 1642913, 1644613, 1644614, 1644615, 1644911, 1644912, 1644913, 1644914, 1644915, 1647413, 1648611, 1648612, 1657301, 1657302, 1677511, 1677512, 1677611, 1677612, 1677711, 1677712, 1677811, 1677812, 1678311, 1678312, 1678313, 1678314, 1678411, 1678412, 1678413, 1678414, 1678511, 1678512, 1678513, 1678514, 1680311, 1680312, 1680313, 1680314, 5330391, 5330392, 5330393, 5330394, 5330395, 5330396);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(1592801,15928,0,4,0,100,0,0,0,0,0,1592801,0,0,'Thaddius - aggro: the zone'),
(1592802,15928,0,21,0,100,0,0,0,0,0,1592802,0,0,'Thaddius - home: failed (12 = 2), the add phase anew'),
(1592803,15928,0,6,0,100,0,0,0,0,0,1592803,0,0,'Thaddius - dead: done (12 = 3)'),
(1592804,15928,533127,11,0,100,1,0,0,0,0,1592804,0,0,'Thaddius - spawned, not done: stunned and not selectable, his adds'),
(1592805,15928,0,5,0,100,1,5000,5000,1,0,1592805,0,0,'Thaddius - a player killed: his line, then not again for 5 s'),
(1592806,15928,0,0,1,100,9,3600000,3600000,30000,30000,1592806,0,0,'Thaddius - Polarity Shift from 10 s, every 30 s; the charges 3 s on'),
(1592807,15928,0,0,1,100,9,3600000,3600000,5000,7000,1592807,0,0,'Thaddius - Chain Lightning on a random player of his threat list, every 5-7 s'),
(1592808,15928,0,0,1,100,8,3600000,3600000,0,0,1592808,0,0,'Thaddius - 5 min into phase 2: Berserk'),
(1592809,15928,0,0,1,100,1,3600000,3600000,500,500,1592809,0,0,'Thaddius - Ball Lightning on a victim out of reach for 1 s, then every 1.5 s'),
(1592901,15929,0,4,0,100,0,0,0,0,0,1592901,0,0,'Stalagg - aggro: his line, in progress (12 = 1), the zone, the other add, the door shut'),
(1592902,15929,0,21,0,100,0,0,0,0,0,1592902,0,0,'Stalagg - home: Thaddius failed, the add phase anew'),
(1592903,15929,0,6,0,100,0,0,0,0,0,1592903,0,0,'Stalagg - dead: his line, counted; both dead: Thaddius released; else a new Stalagg 5 s on'),
(1592907,15929,0,5,0,100,1,0,0,1,0,1592907,0,0,'Stalagg - a player killed: his line'),
(1593001,15930,0,4,0,100,0,0,0,0,0,1593001,0,0,'Feugen - aggro: his line, in progress (12 = 1), the zone, the other add, the door shut'),
(1593002,15930,0,21,0,100,0,0,0,0,0,1593002,0,0,'Feugen - home: Thaddius failed, the add phase anew'),
(1593003,15930,0,6,0,100,0,0,0,0,0,1593003,0,0,'Feugen - dead: his line, counted; both dead: Thaddius released; else a new Feugen 5 s on'),
(1593007,15930,0,5,0,100,1,0,0,1,0,1593007,0,0,'Feugen - a player killed: his line'),
(1593111,15931,0,4,0,100,0,0,0,0,0,1593111,0,0,'Grobbulus - aggro: his encounter in progress'),
(1593112,15931,0,6,0,100,0,0,0,0,0,1593112,0,0,'Grobbulus - dead: his encounter done'),
(1593113,15931,0,21,0,100,0,0,0,0,0,1593113,0,0,'Grobbulus - home: his encounter failed'),
(1593116,15931,0,0,0,100,9,16000,16000,16000,16000,1593116,0,0,'Grobbulus - Poison Cloud'),
(1593117,15931,0,0,0,100,9,20000,30000,30000,35000,1593117,0,0,'Grobbulus - Slime Spray'),
(1593118,15931,0,36,0,100,1,28157,1,0,0,1593118,0,0,'Grobbulus - Slime Spray hit a player: a Fallout Slime where he stands'),
(1593121,15931,0,0,0,100,8,720000,720000,0,0,1593121,0,0,'Grobbulus - 12 minutes in: Berserk'),
(1593201,15932,0,4,0,100,0,0,0,0,0,1593201,0,0,'Gluth - aggro: in progress (11 = 1)'),
(1593203,15932,0,6,0,100,0,0,0,0,0,1593203,0,0,'Gluth - dead: done (11 = 3), his Zombie Chows gone, his exit open, the Thaddius door unlocked'),
(1593204,15932,0,10,0,100,1,1793,49,1000,1000,1593204,0,0,'Gluth - a player within 49 yd: the fight, no line of sight asked'),
(1593601,15936,0,4,0,100,0,0,0,0,0,1593601,0,0,'Heigan the Unclean - aggro: in progress (4 = 1)'),
(1593602,15936,0,21,0,100,0,0,0,0,0,1593602,0,0,'Heigan the Unclean - home: failed (4 = 2)'),
(1593603,15936,0,6,0,100,0,0,0,0,0,1593603,0,0,'Heigan the Unclean - dead: done (4 = 3)'),
(1593623,15936,0,7,0,100,0,0,0,0,0,1593623,0,0,'Heigan - evade: the fight, the clouds stopped, the counters from 0'),
(1595201,15952,0,4,0,100,0,0,0,0,0,1595201,0,0,'Maexxna - aggro: in progress (2 = 1)'),
(1595202,15952,0,21,0,100,0,0,0,0,0,1595202,0,0,'Maexxna - home: failed (2 = 2)'),
(1595203,15952,0,6,0,100,0,0,0,0,0,1595203,0,0,'Maexxna - dead: done (2 = 3)'),
(1595204,15952,0,10,0,100,1,1,40,1000,1000,1595204,0,0,'Maexxna - a player within 40 yd: the fight'),
(1595211,15952,0,0,0,100,13,40000,40000,40000,40000,1595211,0,0,'Maexxna - Web Spray'),
(1595212,15952,0,0,0,100,13,9000,11000,9000,11000,1595212,0,0,'Maexxna - Poison Shock'),
(1595213,15952,0,0,0,100,13,15000,15000,5000,10000,1595213,0,0,'Maexxna - Necrotic Poison'),
(1595214,15952,0,0,0,100,13,30000,30000,40000,40000,1595214,0,0,'Maexxna - Summon Spiderlings'),
(1595216,15952,0,17,0,100,1,17055,0,0,0,1595216,0,0,'Maexxna - a Spiderling summoned: at a random one of her threat list, 100 threat'),
(1595217,15952,0,0,0,100,1,20000,20000,40000,40000,1595217,0,0,'Maexxna - Web Wrap: three players of her threat list to the wall, every 40 s (first 20 s)'),
(1595218,15952,533304,0,0,100,129,500,500,500,500,1595218,0,0,'Maexxna - more than 55 yd from home: Web Spray on every player of her threat list'),
(1595311,15953,349003,11,0,100,1,0,0,0,0,1595311,0,0,'Faerlina - spawned, not done: her two followers and four worshippers'),
(1595312,15953,0,21,0,100,0,0,0,0,0,1595312,0,0,'Faerlina - home: her encounter failed'),
(1595313,15953,349003,21,0,100,0,0,0,0,0,1595313,0,0,'Faerlina - home, not done: her followers and worshippers anew'),
(1595314,15953,0,4,0,100,0,0,0,0,0,1595314,0,0,'Faerlina - aggro: her line, her encounter in progress, her adds at her puller'),
(1595315,15953,0,5,0,100,1,0,0,1,0,1595315,0,0,'Faerlina - a player killed: one of her two lines'),
(1595316,15953,0,6,0,100,0,0,0,0,0,1595316,0,0,'Faerlina - dead: her line, her encounter done'),
(1595401,15954,0,4,0,100,0,0,0,0,0,1595401,0,0,'Noth the Plaguebringer - aggro: in progress (3 = 1)'),
(1595402,15954,0,21,0,100,0,0,0,0,0,1595402,0,0,'Noth the Plaguebringer - home: failed (3 = 2)'),
(1595403,15954,0,6,0,100,0,0,0,0,0,1595403,0,0,'Noth the Plaguebringer - dead: done (3 = 3)'),
(1595422,15954,0,17,0,100,1,16981,0,0,0,1595422,0,0,'Noth - a Plagued Guardian summoned: into the fight'),
(1595423,15954,0,17,0,100,1,16982,0,0,0,1595423,0,0,'Noth - a Plagued Construct summoned: into the fight'),
(1595424,15954,0,17,0,100,1,16983,0,0,0,1595424,0,0,'Noth - a Plagued Champion summoned: into the fight'),
(1595425,15954,0,17,0,100,1,16984,0,0,0,1595425,0,0,'Noth - a Plagued Warrior summoned: into the fight'),
(1595426,15954,0,25,0,100,1,16981,0,0,0,1595426,0,0,'Noth - a Plagued Guardian dead: its corpse gone in 3 s'),
(1595427,15954,0,25,0,100,1,16982,0,0,0,1595427,0,0,'Noth - a Plagued Construct dead: its corpse gone in 3 s'),
(1595428,15954,0,25,0,100,1,16983,0,0,0,1595428,0,0,'Noth - a Plagued Champion dead: its corpse gone in 3 s'),
(1595429,15954,0,25,0,100,1,16984,0,0,0,1595429,0,0,'Noth - a Plagued Warrior dead: its corpse gone in 3 s'),
(1595601,15956,349002,11,0,100,1,0,0,0,0,1595601,0,0,'Anub\'Rekhan - spawned, not done: his two Crypt Guards'),
(1595602,15956,0,4,0,100,0,0,0,0,0,1595602,0,0,'Anub\'Rekhan - aggro: in progress (0 = 1), the zone, his guards, his line, his door shut'),
(1595603,15956,0,21,0,100,0,0,0,0,0,1595603,0,0,'Anub\'Rekhan - home: failed (0 = 2), his guards gone and anew, his door open'),
(1595604,15956,0,6,0,100,0,0,0,0,0,1595604,0,0,'Anub\'Rekhan - dead: done (0 = 3), his door open, his gate unlocked'),
(1595605,15956,0,10,0,100,1,1793,55,1000,1000,1595605,0,0,'Anub\'Rekhan - a player within 55 yd: the fight, no line of sight asked'),
(1595614,15956,0,23,4,100,1,28785,1,0,0,1595614,0,0,'Anub\'Rekhan - Locust Swarm on him: the Impale timer stands still (phase 2)'),
(1595616,15956,0,5,0,100,0,0,0,1,0,1595616,0,0,'Anub\'Rekhan - the first player killed in a fight: his line (13005)'),
(1598901,15989,0,4,0,100,0,0,0,0,0,1598901,0,0,'Sapphiron - aggro: in progress (13 = 1)'),
(1598902,15989,0,21,0,100,0,0,0,0,0,1598902,0,0,'Sapphiron - home: not started (13 = 0)'),
(1598903,15989,0,6,0,100,0,0,0,0,0,1598903,0,0,'Sapphiron - dead: done (13 = 3)'),
(1598926,15989,533128,11,0,100,1,0,0,0,0,1598926,0,0,'Sapphiron - spawned, not done: unseen'),
(1599002,15990,0,21,0,100,0,0,0,0,0,1599002,0,0,'Kel\'Thuzad - home: not started (14 = 0), his door open'),
(1599003,15990,0,6,0,100,0,0,0,0,0,1599003,0,0,'Kel\'Thuzad - dead: done (14 = 3), his door open'),
(1599016,15990,0,7,0,100,0,0,0,0,0,1599016,0,0,'Kel\'Thuzad - evade: locked again, the fight as at the pull, the Guardians out, the chain rules off'),
(1601101,16011,0,4,0,100,0,0,0,0,0,1601101,0,0,'Loatheb - aggro: in progress (5 = 1)'),
(1601102,16011,0,21,0,100,0,0,0,0,0,1601102,0,0,'Loatheb - home: failed (5 = 2)'),
(1601103,16011,0,6,0,100,0,0,0,0,0,1601103,0,0,'Loatheb - dead: done (5 = 3)'),
(1601104,16011,0,10,0,100,1,1,19,1000,1000,1601104,0,0,'Loatheb - a player within 19 yd: the fight'),
(1601111,16011,0,11,0,100,1,0,0,0,0,1601111,0,0,'Loatheb - spawned: the stalk spots free, the spore spot picked, six stalks in 0-10 s'),
(1601118,16011,0,17,0,100,1,16286,0,0,0,1601118,0,0,'Loatheb - a spore summoned: at a random one of his threat list'),
(1601119,16011,0,7,0,100,0,0,0,0,0,1601119,0,0,'Loatheb - evade: the spores gone, Fungal Bloom off every player'),
(1602801,16028,0,4,0,100,0,0,0,0,0,1602801,0,0,'Patchwerk - aggro: in progress (9 = 1)'),
(1602802,16028,0,21,0,100,0,0,0,0,0,1602802,0,0,'Patchwerk - home: failed (9 = 2)'),
(1602803,16028,0,6,0,100,0,0,0,0,0,1602803,0,0,'Patchwerk - dead: done (9 = 3)'),
(1602811,16028,0,0,0,100,129,1200,1200,1200,1200,1602811,0,0,'Patchwerk - Hateful Strike every 1.2 s: the strongest counted player but the tank, else the tank; a landed strike gives +500 threat to the counted four; Summon Player after three misses'),
(1602812,16028,0,2,0,100,0,4,0,0,0,1602812,0,0,'Patchwerk - under 5 %: Enrage, with its emote'),
(1602813,16028,0,0,0,100,8,420000,420000,0,0,1602813,0,0,'Patchwerk - 7 min in: Berserk, with its emote'),
(1602814,16028,0,0,0,100,9,450000,450000,5000,5000,1602814,0,0,'Patchwerk - Slimebolt from 7:30, every 5 s'),
(1605611,16056,33003,1,0,100,1,1000,1000,1000,1000,1605611,0,0,'Diseased Maggot - Heigan done: gone'),
(1605612,16056,33003,0,0,100,1,1000,1000,1000,1000,1605612,0,0,'Diseased Maggot - Heigan done: gone'),
(1605613,16056,0,0,0,100,1,0,0,1000,1000,1605613,0,0,'Diseased Maggot - Retching Plague kept up'),
(1605711,16057,33003,1,0,100,1,1000,1000,1000,1000,1605711,0,0,'Rotting Maggot - Heigan done: gone'),
(1605712,16057,33003,0,0,100,1,1000,1000,1000,1000,1605712,0,0,'Rotting Maggot - Heigan done: gone'),
(1606001,16060,0,4,0,100,0,0,0,0,0,1606001,0,0,'Gothik the Harvester - aggro: in progress (7 = 1)'),
(1606002,16060,0,21,0,100,0,0,0,0,0,1606002,0,0,'Gothik the Harvester - home: failed (7 = 2)'),
(1606003,16060,0,6,0,100,0,0,0,0,0,1606003,0,0,'Gothik the Harvester - dead: done (7 = 3)'),
(1606018,16060,0,7,0,100,0,0,0,0,0,1606018,0,0,'Gothik - evade: every add within 1000 yd gone, the phase, the counts and the gates as at the pull, home at once'),
(1606019,16060,0,5,0,50,1,0,0,1,0,1606019,0,0,'Gothik - a player killed: one in two says his line'),
(1606020,16060,0,25,0,100,1,16124,0,0,0,1606020,0,0,'Gothik - an Unrelenting trainee dead: a trigger where it fell, on its way'),
(1606021,16060,0,25,0,100,1,16125,0,0,0,1606021,0,0,'Gothik - an Unrelenting death knight dead: a trigger where it fell, on its way'),
(1606022,16060,0,25,0,100,1,16126,0,0,0,1606022,0,0,'Gothik - an Unrelenting rider dead: a trigger where it fell, on its way'),
(1606101,16061,0,4,0,100,0,0,0,0,0,1606101,0,0,'Instructor Razuvious - aggro: in progress (6 = 1)'),
(1606102,16061,0,21,0,100,0,0,0,0,0,1606102,0,0,'Instructor Razuvious - home: failed (6 = 2)'),
(1606103,16061,0,6,0,100,0,0,0,0,0,1606103,0,0,'Instructor Razuvious - dead: done (6 = 3)'),
(1606112,16061,0,0,0,100,1,30000,30000,30000,30000,1606112,0,0,'Razuvious - Unbalancing Strike on his victim, every 30 s'),
(1606113,16061,0,0,0,100,1,15000,15000,25000,25000,1606113,0,0,'Razuvious - Disrupting Shout every 25 s (the first 15 s in), with his emote'),
(1606115,16061,0,5,0,25,257,0,0,0,0,1606115,0,0,'Razuvious - a kill: one in four says one of two lines (the C++: urand(0, 3) returns)'),
(1606117,16061,0,29,0,100,1,2,6,0,0,1606117,0,0,'Razuvious - at his waypoint 6: the role play with his buddy'),
(1606121,16061,0,1,0,100,1,2000000000,2000000000,2000000000,2000000000,1606121,0,0,'Razuvious - the role play: an exclamation'),
(1606122,16061,0,1,0,100,1,2000000000,2000000000,2000000000,2000000000,1606122,0,0,'Razuvious - the role play: the buddy turns to him, stands'),
(1606123,16061,0,1,0,100,1,2000000000,2000000000,2000000000,2000000000,1606123,0,0,'Razuvious - the role play: the buddy talks'),
(1606124,16061,0,1,0,100,1,2000000000,2000000000,2000000000,2000000000,1606124,0,0,'Razuvious - the role play: the buddy salutes'),
(1606125,16061,0,1,0,100,1,2000000000,2000000000,2000000000,2000000000,1606125,0,0,'Razuvious - the role play: the buddy faces the combat dummy'),
(1606126,16061,0,1,0,100,1,2000000000,2000000000,2000000000,2000000000,1606126,0,0,'Razuvious - the role play: the buddy is ready, a swing in 0.5 s'),
(1606202,16062,533161,21,0,100,0,0,0,0,0,1606202,0,0,'Highlord Mograine - home, not done: failed (8 = 2), the dead Horsemen back, their door open, the spirits gone'),
(1606204,16062,533094,10,0,100,1,1,75,1000,1000,1606204,0,0,'Highlord Mograine - a player within 75 yd: the fight'),
(1606205,16062,533094,4,0,100,0,0,0,0,0,1606205,0,0,'Highlord Mograine - aggro: his line, Righteous Fire on himself'),
(1606207,16062,533094,2,0,100,8,49,0,0,0,1606207,0,0,'Highlord Mograine - under 50 %: Shield Wall, the second one allowed 30 s on'),
(1606208,16062,533094,0,0,100,0,2000000000,2000000000,0,0,1606208,0,0,'Highlord Mograine - 30 s after the first Shield Wall: the second one may come (data 3)'),
(1606209,16062,533094,2,0,100,0,19,0,0,0,1606209,0,0,'Highlord Mograine - under 20 %: Shield Wall, if the first one is 30 s old (else never)'),
(1606210,16062,533094,7,0,100,0,0,0,0,0,1606210,0,0,'Highlord Mograine - reset: the second wall not yet allowed, no say ready'),
(1606211,16062,533094,0,0,100,9,20000,20000,12000,12000,1606211,0,0,'Highlord Mograine - his Mark every 12 s (the first 20 s in), the threat of all halved'),
(1606212,16062,533094,36,0,100,1,28834,0,0,0,1606212,0,0,'Highlord Mograine - his Mark hit a target: Mark damage by its stacks'),
(1606213,16062,533756,0,0,100,1,1000,1000,1000,1000,1606213,0,0,'Highlord Mograine - across the Death Knight line: the four out of the fight');
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(1606214,16062,533766,0,0,100,1,1000,1000,1000,1000,1606214,0,0,'Highlord Mograine - his victim a player\'s pet: its threat gone, 100 on its owner, the owner attacked'),
(1606215,16062,533769,0,0,100,1,1000,1000,1000,1000,1606215,0,0,'Highlord Mograine - his victim beyond 200 yd, or across the Death Knight line while he is not: Summon Player'),
(1606216,16062,533094,0,0,100,1,1000,1000,1000,1000,1606216,0,0,'Highlord Mograine - an idle Horseman at his victim'),
(1606217,16062,533094,0,0,100,0,12000,12000,0,0,1606217,0,0,'Highlord Mograine - 12 s in: his say on a Righteous Fire hit ready (data 2)'),
(1606218,16062,533094,36,0,100,1,28882,0,0,0,1606218,0,0,'Highlord Mograine - Righteous Fire hit a target: his line, the next one 12 s on'),
(1606302,16063,533161,21,0,100,0,0,0,0,0,1606302,0,0,'Sir Zeliek - home, not done: failed (8 = 2), the dead Horsemen back, their door open, the spirits gone'),
(1606304,16063,533094,10,0,100,1,1,75,1000,1000,1606304,0,0,'Sir Zeliek - a player within 75 yd: the fight'),
(1606305,16063,533094,4,0,100,0,0,0,0,0,1606305,0,0,'Sir Zeliek - aggro: his line'),
(1606307,16063,533094,2,0,100,8,49,0,0,0,1606307,0,0,'Sir Zeliek - under 50 %: Shield Wall, the second one allowed 30 s on'),
(1606308,16063,533094,0,0,100,0,2000000000,2000000000,0,0,1606308,0,0,'Sir Zeliek - 30 s after the first Shield Wall: the second one may come (data 3)'),
(1606309,16063,533094,2,0,100,0,19,0,0,0,1606309,0,0,'Sir Zeliek - under 20 %: Shield Wall, if the first one is 30 s old (else never)'),
(1606310,16063,533094,7,0,100,0,0,0,0,0,1606310,0,0,'Sir Zeliek - reset: the second wall not yet allowed'),
(1606311,16063,533094,0,0,100,9,20000,20000,12000,12000,1606311,0,0,'Sir Zeliek - his Mark every 12 s (the first 20 s in), the threat of all halved'),
(1606312,16063,533094,36,0,100,1,28835,0,0,0,1606312,0,0,'Sir Zeliek - his Mark hit a target: Mark damage by its stacks'),
(1606313,16063,533756,0,0,100,1,1000,1000,1000,1000,1606313,0,0,'Sir Zeliek - across the Death Knight line: the four out of the fight'),
(1606314,16063,533766,0,0,100,1,1000,1000,1000,1000,1606314,0,0,'Sir Zeliek - his victim a player\'s pet: its threat gone, 100 on its owner, the owner attacked'),
(1606315,16063,533769,0,0,100,1,1000,1000,1000,1000,1606315,0,0,'Sir Zeliek - his victim beyond 200 yd, or across the Death Knight line while he is not: Summon Player'),
(1606316,16063,533094,0,0,100,1,1000,1000,1000,1000,1606316,0,0,'Sir Zeliek - an idle Horseman at his victim'),
(1606402,16064,533161,21,0,100,0,0,0,0,0,1606402,0,0,'Thane Korth\'azz - home, not done: failed (8 = 2), the dead Horsemen back, their door open, the spirits gone'),
(1606404,16064,533094,10,0,100,1,1,75,1000,1000,1606404,0,0,'Thane Korth\'azz - a player within 75 yd: the fight'),
(1606405,16064,533094,4,0,100,0,0,0,0,0,1606405,0,0,'Thane Korth\'azz - aggro: his line'),
(1606407,16064,533094,2,0,100,8,49,0,0,0,1606407,0,0,'Thane Korth\'azz - under 50 %: Shield Wall, the second one allowed 30 s on'),
(1606408,16064,533094,0,0,100,0,2000000000,2000000000,0,0,1606408,0,0,'Thane Korth\'azz - 30 s after the first Shield Wall: the second one may come (data 3)'),
(1606409,16064,533094,2,0,100,0,19,0,0,0,1606409,0,0,'Thane Korth\'azz - under 20 %: Shield Wall, if the first one is 30 s old (else never)'),
(1606410,16064,533094,7,0,100,0,0,0,0,0,1606410,0,0,'Thane Korth\'azz - reset: the second wall not yet allowed'),
(1606411,16064,533094,0,0,100,9,20000,20000,12000,12000,1606411,0,0,'Thane Korth\'azz - his Mark every 12 s (the first 20 s in), the threat of all halved'),
(1606412,16064,533094,36,0,100,1,28832,0,0,0,1606412,0,0,'Thane Korth\'azz - his Mark hit a target: Mark damage by its stacks'),
(1606413,16064,533756,0,0,100,1,1000,1000,1000,1000,1606413,0,0,'Thane Korth\'azz - across the Death Knight line: the four out of the fight'),
(1606414,16064,533766,0,0,100,1,1000,1000,1000,1000,1606414,0,0,'Thane Korth\'azz - his victim a player\'s pet: its threat gone, 100 on its owner, the owner attacked'),
(1606415,16064,533769,0,0,100,1,1000,1000,1000,1000,1606415,0,0,'Thane Korth\'azz - his victim beyond 200 yd, or across the Death Knight line while he is not: Summon Player'),
(1606416,16064,533094,0,0,100,1,1000,1000,1000,1000,1606416,0,0,'Thane Korth\'azz - an idle Horseman at his victim'),
(1606502,16065,533161,21,0,100,0,0,0,0,0,1606502,0,0,'Lady Blaumeux - home, not done: failed (8 = 2), the dead Horsemen back, their door open, the spirits gone'),
(1606504,16065,533094,10,0,100,1,1,75,1000,1000,1606504,0,0,'Lady Blaumeux - a player within 75 yd: the fight'),
(1606505,16065,533094,4,0,100,0,0,0,0,0,1606505,0,0,'Lady Blaumeux - aggro: his line'),
(1606507,16065,533094,2,0,100,8,49,0,0,0,1606507,0,0,'Lady Blaumeux - under 50 %: Shield Wall, the second one allowed 30 s on'),
(1606508,16065,533094,0,0,100,0,2000000000,2000000000,0,0,1606508,0,0,'Lady Blaumeux - 30 s after the first Shield Wall: the second one may come (data 3)'),
(1606509,16065,533094,2,0,100,0,19,0,0,0,1606509,0,0,'Lady Blaumeux - under 20 %: Shield Wall, if the first one is 30 s old (else never)'),
(1606510,16065,533094,7,0,100,0,0,0,0,0,1606510,0,0,'Lady Blaumeux - reset: the second wall not yet allowed'),
(1606511,16065,533094,0,0,100,9,20000,20000,12000,12000,1606511,0,0,'Lady Blaumeux - his Mark every 12 s (the first 20 s in), the threat of all halved'),
(1606512,16065,533094,36,0,100,1,28833,0,0,0,1606512,0,0,'Lady Blaumeux - his Mark hit a target: Mark damage by its stacks'),
(1606513,16065,533756,0,0,100,1,1000,1000,1000,1000,1606513,0,0,'Lady Blaumeux - across the Death Knight line: the four out of the fight'),
(1606514,16065,533766,0,0,100,1,1000,1000,1000,1000,1606514,0,0,'Lady Blaumeux - his victim a player\'s pet: its threat gone, 100 on its owner, the owner attacked'),
(1606515,16065,533769,0,0,100,1,1000,1000,1000,1000,1606515,0,0,'Lady Blaumeux - his victim beyond 200 yd, or across the Death Knight line while he is not: Summon Player'),
(1606516,16065,533094,0,0,100,1,1000,1000,1000,1000,1606516,0,0,'Lady Blaumeux - an idle Horseman at his victim'),
(1606517,16065,533094,0,0,100,9,15000,15000,12000,12000,1606517,0,0,'Lady Blaumeux - a void zone on a random player in sight, every 12 s (the first 15 s in)'),
(1613711,16137,0,8,0,100,1,27892,127,0,0,1613711,0,0,'Gothik anchor - hit by To Anchor 1 (27892): To Anchor 2 at the nearest high left one'),
(1613712,16137,0,8,0,100,1,27893,127,0,0,1613712,0,0,'Gothik anchor - hit by To Anchor 2 (27893): To Skull at a random low left one'),
(1613713,16137,0,8,0,100,1,27915,127,0,0,1613713,0,0,'Gothik anchor - hit by To Skull (27915): Gothik summons the Spectral trainee'),
(1613714,16137,0,8,0,100,1,27928,127,0,0,1613714,0,0,'Gothik anchor - hit by To Anchor 1 (27928): To Anchor 2 at the nearest high left one'),
(1613715,16137,0,8,0,100,1,27929,127,0,0,1613715,0,0,'Gothik anchor - hit by To Anchor 2 (27929): To Skull at a random low left one'),
(1613716,16137,0,8,0,100,1,27931,127,0,0,1613716,0,0,'Gothik anchor - hit by To Skull (27931): Gothik summons the Spectral death knight'),
(1613717,16137,0,8,0,100,1,27935,127,0,0,1613717,0,0,'Gothik anchor - hit by To Anchor 1 (27935): To Anchor 2 at the nearest high left one'),
(1613718,16137,0,8,0,100,1,27936,127,0,0,1613718,0,0,'Gothik anchor - hit by To Anchor 2 (27936): To Skull at a random low left one'),
(1613719,16137,0,8,0,100,1,27937,127,0,0,1613719,0,0,'Gothik anchor - hit by To Skull (27937): Gothik summons the Spectral rider'),
(1615611,16156,0,2,0,100,0,49,0,0,0,1615611,0,0,'Dark Touched Warrior - under half health: flees for help, once'),
(1616411,16164,0,11,0,100,1,0,0,0,0,1616411,0,0,'Shade of Naxxramas - stealth detection'),
(1616412,16164,0,0,0,100,0,5000,5000,0,0,1616412,0,0,'Shade of Naxxramas - 5 s into a fight: a Portal of Shadows for 60 s'),
(1616413,16164,0,0,0,100,9,6000,6000,10000,10000,1616413,0,0,'Shade of Naxxramas - Shadow Bolt Volley'),
(1616414,16164,0,7,0,100,0,0,0,0,0,1616414,0,0,'Shade of Naxxramas - reset: its portal gone'),
(1616415,16164,0,6,0,100,0,0,0,0,0,1616415,0,0,'Shade of Naxxramas - dead: its portal gone'),
(1616811,16168,10533010,11,0,100,1,0,0,0,0,1616811,0,0,'Stoneskin Gargoyle - standing still: stealth detection, stoneform'),
(1616812,16168,10533010,21,0,100,0,0,0,0,0,1616812,0,0,'Stoneskin Gargoyle - home, standing still: stoneform again'),
(1616813,16168,0,4,0,100,0,0,0,0,0,1616813,0,0,'Stoneskin Gargoyle - aggro: out of its stoneform'),
(1616814,16168,0,2,0,100,13,29,0,1000,1000,1616814,0,0,'Stoneskin Gargoyle - under 30 %: Stoneskin whenever it is gone, with its emote'),
(1616815,16168,533013,0,0,100,13,2800,6500,8000,8000,1616815,0,0,'Stoneskin Gargoyle - Acid Volley'),
(1621801,16218,0,1,0,100,1,1500,1500,1500,1500,1621801,0,0,'Tesla Coil - the link to its add checked every 1.5 s'),
(1621802,16218,0,0,0,100,1,1500,1500,1500,1500,1621802,0,0,'Tesla Coil - the link to its add checked every 1.5 s, in a fight'),
(1623601,16236,0,11,0,100,1,0,0,0,0,1623601,0,0,'Eye Stalk - spawned: rooted, blind for 3 s, down in 15-20 s'),
(1623605,16236,33003,0,0,100,1,1000,1000,1000,1000,1623605,0,0,'Eye Stalk - Heigan done: gone'),
(1623606,16236,33003,1,0,100,1,1000,1000,1000,1000,1623606,0,0,'Eye Stalk - Heigan done: gone'),
(1624311,16243,0,11,0,100,1,0,0,0,0,1624311,0,0,'Plague Slime - spawned: a colour'),
(1624312,16243,0,7,0,100,0,0,0,0,0,1624312,0,0,'Plague Slime - reset: a colour'),
(1624313,16243,0,0,0,100,1,0,0,9000,12000,1624313,0,0,'Plague Slime - in a fight: another colour every 9-12 s'),
(1624314,16243,0,4,0,100,0,0,0,0,0,1624314,0,0,'Plague Slime - aggro: help called within 10 yd'),
(1636011,16360,0,7,0,100,0,0,0,0,0,1636011,0,0,'Zombie Chow - reset: Infected Wound, fighting again'),
(1636012,16360,0,8,0,100,0,28374,127,0,0,1636012,0,0,'Zombie Chow - hit by Gluth\'s Decimate: no more fighting, after Gluth'),
(1637501,16375,0,4,0,100,0,0,0,0,0,1637501,0,0,'Sewage Slime - aggro: the others near it wake (28033)'),
(1640011,16400,0,11,0,100,1,0,0,0,0,1640011,0,0,'Toxic Tunnel - never fighting'),
(1640012,16400,0,1,0,100,1,0,0,5000,5000,1640012,0,0,'Toxic Tunnel - its gas kept up'),
(1640013,16400,0,0,0,100,1,0,0,5000,5000,1640013,0,0,'Toxic Tunnel - its gas kept up in a fight'),
(1640014,16400,0,4,0,100,0,0,0,0,0,1640014,0,0,'Toxic Tunnel - its gas hit someone: out of the fight 5 s on'),
(1642711,16427,0,11,0,100,1,0,0,0,0,1642711,0,0,'Icy Skeleton - spawned: its hit points (2000)'),
(1642713,16427,409407,4,0,100,0,0,0,0,0,1642713,0,0,'Icy Skeleton - pulled in the alcove: 300 threat on the one who pulled it'),
(1642811,16428,0,11,0,100,1,0,0,0,0,1642811,0,0,'Unstoppable Abomination - spawned: its hit points (90000)'),
(1642813,16428,409407,4,0,100,0,0,0,0,0,1642813,0,0,'Unstoppable Abomination - pulled in the alcove: 300 threat on the one who pulled it'),
(1642911,16429,0,11,0,100,1,0,0,0,0,1642911,0,0,'Soul Weaver - spawned: its hit points (70000)'),
(1642913,16429,409407,4,0,100,0,0,0,0,0,1642913,0,0,'Soul Weaver - pulled in the alcove: 300 threat on the one who pulled it'),
(1644613,16446,0,4,0,100,0,0,0,0,0,1644613,0,0,'Plagued Gargoyle - aggro: out of its stoneform'),
(1644614,16446,0,2,0,100,13,29,0,1000,1000,1644614,0,0,'Plagued Gargoyle - under 30 %: Stoneskin whenever it is gone, with its emote'),
(1644615,16446,533013,0,0,100,13,2800,6500,8000,8000,1644615,0,0,'Plagued Gargoyle - Acid Volley'),
(1644911,16449,0,11,0,100,1,0,0,0,0,1644911,0,0,'Spirit of Naxxramas - stealth detection'),
(1644912,16449,0,0,0,100,0,5000,5000,0,0,1644912,0,0,'Spirit of Naxxramas - 5 s into a fight: a Portal of Shadows for 60 s'),
(1644913,16449,0,0,0,100,9,6000,6000,10000,10000,1644913,0,0,'Spirit of Naxxramas - Shadow Bolt Volley'),
(1644914,16449,0,7,0,100,0,0,0,0,0,1644914,0,0,'Spirit of Naxxramas - reset: its portal gone'),
(1644915,16449,0,6,0,100,0,0,0,0,0,1644915,0,0,'Spirit of Naxxramas - dead: its portal gone'),
(1647413,16474,0,29,0,100,1,9,1,0,0,1647413,0,0,'Blizzard - there: a new place, the next in 8 s'),
(1648611,16486,0,11,0,100,1,0,0,0,0,1648611,0,0,'Web Wrap - spawned: the web aura on its summoner, flying to him, passive'),
(1648612,16486,0,6,0,100,0,0,0,0,0,1648612,0,0,'Web Wrap - dead: the player free of the web, if he lives'),
(1657301,16573,0,4,0,100,0,0,0,0,0,1657301,0,0,'Crypt Guard - fought: Anub\'Rekhan into the fight at the one who pulled it'),
(1657302,16573,0,2,0,100,8,49,0,0,0,1657302,0,0,'Crypt Guard - Enrage at half health, with its emote'),
(1677511,16775,0,38,0,100,137,0,0,12000,12000,1677511,0,0,'Spirit of Mograine - Mark of Mograine every 12 s (the first 1-12 s in), its threat halved'),
(1677512,16775,0,36,0,100,1,28834,0,0,0,1677512,0,0,'Spirit of Mograine - its Mark of Mograine hit a target: Mark damage by its stacks'),
(1677611,16776,0,38,0,100,137,0,0,12000,12000,1677611,0,0,'Spirit of Blaumeux - Mark of Blaumeux every 12 s (the first 1-12 s in), its threat halved'),
(1677612,16776,0,36,0,100,1,28833,0,0,0,1677612,0,0,'Spirit of Blaumeux - its Mark of Blaumeux hit a target: Mark damage by its stacks'),
(1677711,16777,0,38,0,100,137,0,0,12000,12000,1677711,0,0,'Spirit of Zeliek - Mark of Zeliek every 12 s (the first 1-12 s in), its threat halved'),
(1677712,16777,0,36,0,100,1,28835,0,0,0,1677712,0,0,'Spirit of Zeliek - its Mark of Zeliek hit a target: Mark damage by its stacks'),
(1677811,16778,0,38,0,100,137,0,0,12000,12000,1677811,0,0,'Spirit of Korth\'azz - Mark of Korth\'azz every 12 s (the first 1-12 s in), its threat halved'),
(1677812,16778,0,36,0,100,1,28832,0,0,0,1677812,0,0,'Spirit of Korth\'azz - its Mark of Korth\'azz hit a target: Mark damage by its stacks'),
(1678311,16783,0,11,0,100,1,0,0,0,0,1678311,0,0,'Plague Slime - spawned: a colour'),
(1678312,16783,0,7,0,100,0,0,0,0,0,1678312,0,0,'Plague Slime - reset: a colour'),
(1678313,16783,0,0,0,100,1,0,0,9000,12000,1678313,0,0,'Plague Slime - in a fight: another colour every 9-12 s'),
(1678314,16783,0,4,0,100,0,0,0,0,0,1678314,0,0,'Plague Slime - aggro: help called within 10 yd'),
(1678411,16784,0,11,0,100,1,0,0,0,0,1678411,0,0,'Plague Slime - spawned: a colour'),
(1678412,16784,0,7,0,100,0,0,0,0,0,1678412,0,0,'Plague Slime - reset: a colour'),
(1678413,16784,0,0,0,100,1,0,0,9000,12000,1678413,0,0,'Plague Slime - in a fight: another colour every 9-12 s'),
(1678414,16784,0,4,0,100,0,0,0,0,0,1678414,0,0,'Plague Slime - aggro: help called within 10 yd'),
(1678511,16785,0,11,0,100,1,0,0,0,0,1678511,0,0,'Plague Slime - spawned: a colour'),
(1678512,16785,0,7,0,100,0,0,0,0,0,1678512,0,0,'Plague Slime - reset: a colour'),
(1678513,16785,0,0,0,100,1,0,0,9000,12000,1678513,0,0,'Plague Slime - in a fight: another colour every 9-12 s'),
(1678514,16785,0,4,0,100,0,0,0,0,0,1678514,0,0,'Plague Slime - aggro: help called within 10 yd'),
(1680311,16803,0,11,0,100,1,0,0,0,0,1680311,0,0,'Understudy - spawned: ready, swinging'),
(1680312,16803,0,7,0,100,0,0,0,0,0,1680312,0,0,'Understudy - reset: ready, swinging'),
(1680313,16803,0,4,0,100,0,0,0,0,0,1680313,0,0,'Understudy - fought: no swings, the others within 30 yd called'),
(1680314,16803,0,1,0,100,1,5000,10000,5000,10000,1680314,0,0,'Understudy - a swing emote every 5-10 s, unless paused'),
(5330391,16441,0,0,0,100,129,18000,18000,18000,18000,5330381,0,0,'Guardian of Icecrown - Blood Tap every 18 s'),
(5330392,16441,0,8,0,100,1,9484,127,0,0,5339901,0,0,'Guardian of Icecrown - hit by Shackle Undead 9484: the shackled counted'),
(5330393,16441,0,8,0,100,1,9485,127,0,0,5339901,0,0,'Guardian of Icecrown - hit by Shackle Undead 9485: the shackled counted'),
(5330394,16441,0,8,0,100,1,10955,127,0,0,5339901,0,0,'Guardian of Icecrown - hit by Shackle Undead 10955: the shackled counted'),
(5330395,16441,0,21,0,100,0,0,0,0,0,5339902,0,0,'Guardian of Icecrown - home after an evade: gone'),
(5330396,16441,533943,10,0,100,1,1,20,1000,1000,5339903,0,0,'Guardian of Icecrown - a player within 20 yd in sight, at any height: the fight');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (1592801, 1592802, 1592803, 1592804, 1592805, 1592806, 1592807, 1592808, 1592809, 1592901, 1592902, 1592903, 1592904, 1592905, 1592906, 1592907, 1593001, 1593002, 1593003, 1593004, 1593005, 1593007, 1593111, 1593112, 1593113, 1593114, 1593116, 1593117, 1593118, 1593120, 1593121, 1593123, 1593190, 1593201, 1593203, 1593204, 1593601, 1593602, 1593603, 1593604, 1593611, 1593612, 1593613, 1593616, 1593617, 1593620, 1593621, 1593622, 1593623, 1593690, 1593691, 1595201, 1595202, 1595203, 1595204, 1595211, 1595212, 1595213, 1595214, 1595216, 1595217, 1595218, 1595311, 1595312, 1595313, 1595314, 1595315, 1595316, 1595318, 1595319, 1595321, 1595401, 1595402, 1595403, 1595411, 1595412, 1595413, 1595416, 1595417, 1595420, 1595422, 1595423, 1595424, 1595425, 1595426, 1595427, 1595428, 1595429, 1595490, 1595601, 1595602, 1595604, 1595605, 1595614, 1595615, 1595616, 1595690, 1598901, 1598902, 1598911, 1598912, 1598916, 1598921, 1598922, 1598926, 1599003, 1599007, 1599013, 1599015, 1599017, 1599018, 1599090, 1601101, 1601102, 1601103, 1601104, 1601111, 1601113, 1601114, 1601115, 1601116, 1601117, 1601118, 1601190, 1602801, 1602802, 1602803, 1602811, 1602812, 1602813, 1602814, 1602815, 1605611, 1605612, 1605613, 1605711, 1605712, 1606002, 1606012, 1606015, 1606018, 1606019, 1606020, 1606021, 1606022, 1606090, 1606101, 1606102, 1606103, 1606104, 1606112, 1606113, 1606114, 1606115, 1606117, 1606121, 1606122, 1606123, 1606124, 1606125, 1606126, 1606190, 1606202, 1606204, 1606205, 1606206, 1606207, 1606208, 1606209, 1606210, 1606211, 1606212, 1606213, 1606214, 1606215, 1606216, 1606217, 1606218, 1606302, 1606304, 1606305, 1606306, 1606307, 1606308, 1606309, 1606310, 1606311, 1606312, 1606313, 1606314, 1606315, 1606316, 1606317, 1606402, 1606404, 1606405, 1606406, 1606407, 1606408, 1606409, 1606410, 1606411, 1606412, 1606413, 1606414, 1606415, 1606416, 1606417, 1606502, 1606504, 1606505, 1606506, 1606507, 1606508, 1606509, 1606510, 1606511, 1606512, 1606513, 1606514, 1606515, 1606516, 1606517, 1613713, 1613716, 1613719, 1616411, 1616412, 1616413, 1616414, 1616415, 1616811, 1616812, 1616813, 1616814, 1616815, 1621801, 1621802, 1623602, 1623603, 1623604, 1623605, 1623606, 1624311, 1624312, 1624313, 1624314, 1636011, 1636012, 1637501, 1640011, 1640012, 1640013, 1640014, 1642711, 1642712, 1642713, 1642714, 1642811, 1642813, 1642911, 1642912, 1642913, 1642914, 1644613, 1644614, 1644615, 1644911, 1644912, 1644913, 1644914, 1644915, 1647413, 1647414, 1657301, 1657302, 1657303, 1657304, 1657305, 1677501, 1677511, 1677512, 1677601, 1677611, 1677612, 1677701, 1677711, 1677712, 1677801, 1677811, 1677812, 1678311, 1678312, 1678313, 1678314, 1678411, 1678412, 1678413, 1678414, 1678511, 1678512, 1678513, 1678514, 1680311, 1680312, 1680313, 1680314, 5330381, 5339901, 5339902, 5339903);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1592801,0,0,49,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Thaddius - the zone'),
(1592802,0,0,39,5330117,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'Thaddius - failed, the add phase anew'),
(1592803,0,0,37,12,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Thaddius - done (12 = 3)'),
(1592803,0,1,0,1,0,0,0,0,0,0,0,533394,0,0,0,0,0,0,0,0,'Thaddius - dead'),
(1592803,0,2,80,0,0,0,0,533004,0,14,0,0,0,0,0,0,0,0,0,48002,'Thaddius - his door open'),
(1592803,0,3,80,0,0,0,0,533024,0,14,0,0,0,0,0,0,0,0,0,0,'Thaddius - the wing ramp open'),
(1592803,0,4,80,0,0,0,0,533030,0,14,0,0,0,0,0,0,0,0,0,0,'Thaddius - the wing eye open'),
(1592803,0,5,80,0,0,0,0,533125,0,14,0,0,0,0,0,0,0,0,0,0,'Thaddius - the wing portal open'),
(1592803,0,6,4,9,16,2,0,533125,0,14,2,0,0,0,0,0,0,0,0,0,'Thaddius - the wing portal usable'),
(1592803,0,7,39,5330020,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'Thaddius - the hub portal, if the wings are cleared'),
(1592803,0,8,113,5338001,10000,10000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Thaddius - done: Kel\'Thuzad\'s taunt in 10 s'),
(1592804,0,0,15,28160,34,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Thaddius - Thadius Spawn'),
(1592804,0,1,4,46,33554432,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Thaddius - not selectable'),
(1592804,0,2,39,5330110,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'Thaddius - Stalagg, Feugen and the Tesla Coils'),
(1592805,0,0,0,1,0,0,0,0,0,0,0,533392,0,0,0,0,0,0,0,0,'Thaddius - a kill'),
(1592806,0,0,15,28089,1,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Thaddius - Polarity Shift'),
(1592806,0,1,113,5330338,3000,3000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Thaddius - the charges given in 3 s'),
(1592807,0,0,15,28167,0,0,0,0,0,4,24,0,0,0,0,0,0,0,0,0,'Thaddius - Chain Lightning'),
(1592808,0,0,15,27680,0,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Thaddius - Berserk'),
(1592809,0,0,114,3,0,0,0,0,0,1,16,0,0,0,0,0,0,0,0,531107,'Thaddius - his victim in reach: the count from nothing'),
(1592809,0,1,114,3,1,1,0,0,0,1,16,0,0,0,0,0,0,0,0,531069,'Thaddius - his victim out of reach: one more check'),
(1592809,0,2,15,28299,0,0,0,0,0,1,16,0,0,0,0,0,0,0,0,533651,'Thaddius - Ball Lightning, 1 s out of reach'),
(1592809,0,3,15,28299,0,0,0,0,0,1,16,0,0,0,0,0,0,0,0,533653,'Thaddius - Ball Lightning again, 1.5 s on'),
(1592809,0,4,114,3,10,0,0,0,0,1,16,0,0,0,0,0,0,0,0,531070,'Thaddius - cast: the count at 10'),
(1592809,0,5,114,3,10,0,0,0,0,1,16,0,0,0,0,0,0,0,0,533652,'Thaddius - cast again: the count at 10'),
(1592901,0,0,0,1,0,0,0,0,0,0,0,533386,0,0,0,0,0,0,0,0,'Stalagg - aggro'),
(1592901,0,1,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Stalagg - no pull yet (data 0)'),
(1592901,0,2,37,12,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Stalagg - in progress (12 = 1)'),
(1592901,0,3,49,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Stalagg - the zone'),
(1592901,0,4,68,5330113,2,15930,200,0,0,0,0,0,0,0,0,0,0,0,0,0,'Stalagg - the other add at the puller'),
(1592901,0,5,68,5335002,2,15928,200,0,0,0,0,0,0,0,0,0,0,0,0,0,'Stalagg - Thaddius into the fight with the zone'),
(1592901,0,6,80,1,0,0,0,533004,0,14,0,0,0,0,0,0,0,0,0,48002,'Stalagg - the Thaddius door shut'),
(1592902,0,0,68,5330117,2,15928,200,0,0,0,0,0,0,0,0,0,0,0,0,0,'Stalagg - Thaddius failed'),
(1592903,0,0,0,1,0,0,0,0,0,0,0,533388,0,0,0,0,0,0,0,0,'Stalagg - dead'),
(1592903,0,1,37,16,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Stalagg - one more add dead (16)'),
(1592903,0,2,68,5330119,2,15928,200,0,0,0,0,0,0,0,0,0,0,0,0,533163,'Stalagg - both adds dead: Thaddius released'),
(1592903,0,3,39,5330114,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'Stalagg - a new Stalagg 5 s on, unless the other died too'),
(1592904,0,0,15,28125,0,0,0,0,0,0,12,0,0,0,0,0,0,0,0,329152,'Stalagg - War Stomp'),
(1592905,0,0,15,28134,0,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Stalagg - Power Surge'),
(1592906,0,0,39,5330335,0,0,0,15930,400,10,24,100,0,0,0,0,0,0,0,119,'Stalagg and Feugen - Magnetic Pull'),
(1592907,0,0,0,1,0,0,0,0,0,0,0,533387,0,0,0,0,0,0,0,0,'Stalagg - a kill'),
(1593001,0,0,0,1,0,0,0,0,0,0,0,533389,0,0,0,0,0,0,0,0,'Feugen - aggro'),
(1593001,0,1,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Feugen - no pull yet (data 0)'),
(1593001,0,2,37,12,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Feugen - in progress (12 = 1)'),
(1593001,0,3,49,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Feugen - the zone'),
(1593001,0,4,68,5330113,2,15929,200,0,0,0,0,0,0,0,0,0,0,0,0,0,'Feugen - the other add at the puller'),
(1593001,0,5,68,5335002,2,15928,200,0,0,0,0,0,0,0,0,0,0,0,0,0,'Feugen - Thaddius into the fight with the zone'),
(1593001,0,6,80,1,0,0,0,533004,0,14,0,0,0,0,0,0,0,0,0,48002,'Feugen - the Thaddius door shut'),
(1593002,0,0,68,5330117,2,15928,200,0,0,0,0,0,0,0,0,0,0,0,0,0,'Feugen - Thaddius failed'),
(1593003,0,0,0,1,0,0,0,0,0,0,0,533391,0,0,0,0,0,0,0,0,'Feugen - dead'),
(1593003,0,1,37,16,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Feugen - one more add dead (16)'),
(1593003,0,2,68,5330119,2,15928,200,0,0,0,0,0,0,0,0,0,0,0,0,533163,'Feugen - both adds dead: Thaddius released'),
(1593003,0,3,39,5330115,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'Feugen - a new Feugen 5 s on, unless the other died too'),
(1593004,0,0,15,28125,0,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Feugen - War Stomp'),
(1593005,0,0,15,28135,0,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Feugen - Static Field'),
(1593007,0,0,0,1,0,0,0,0,0,0,0,533390,0,0,0,0,0,0,0,0,'Feugen - a kill'),
(1593111,0,0,37,10,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Grobbulus - in progress (10 = 1)'),
(1593111,0,1,80,1,0,0,0,533005,0,14,0,0,0,0,0,0,0,0,0,229243,'Grobbulus - Patchwerk\'s exit shut'),
(1593112,0,0,37,10,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Grobbulus - done (10 = 3)'),
(1593112,0,1,80,0,0,0,0,533005,0,14,0,0,0,0,0,0,0,0,0,229243,'Grobbulus - Patchwerk\'s exit open'),
(1593113,0,0,37,10,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Grobbulus - failed (10 = 2)'),
(1593113,0,1,80,0,0,0,0,533005,0,14,0,0,0,0,0,0,0,0,0,229243,'Grobbulus - Patchwerk\'s exit open'),
(1593114,0,0,15,28169,32,0,0,2,0,4,24,0,0,0,0,0,0,0,0,0,'Grobbulus - Mutating Injection'),
(1593114,0,1,115,1593114,3000,0,7000,0,0,0,4,0,0,0,0,0,0,0,0,533015,'Grobbulus - at 30 % or under: the next in 3-7 s'),
(1593116,0,0,15,28240,0,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Grobbulus - Poison Cloud'),
(1593117,0,0,15,28157,0,0,0,0,0,1,8,0,0,0,0,0,0,0,0,0,'Grobbulus - Slime Spray'),
(1593118,0,0,10,16290,10000,0,0,0,0,0,0,65536,5330016,-1,4,0,0,0,0,0,'Grobbulus - a Fallout Slime at the hit player'),
(1593120,0,0,15,28137,0,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Grobbulus - Slime Stream'),
(1593121,0,0,15,26662,0,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Grobbulus - Berserk'),
(1593123,0,0,115,1593120,1500,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Grobbulus - the Slime Stream in 1.5 s'),
(1593190,0,0,33,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Grobbulus - out of the fight'),
(1593201,0,0,37,11,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Gluth - in progress (11 = 1)'),
(1593203,0,0,37,11,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Gluth - done (11 = 3)'),
(1593203,0,1,68,5330032,2,16360,200,0,0,0,0,0,0,0,0,0,0,0,0,0,'Gluth - his Zombie Chows gone'),
(1593203,0,2,80,0,0,0,0,533003,0,14,0,0,0,0,0,0,0,0,0,0,'Gluth - his exit open'),
(1593203,0,3,4,9,2,2,0,533004,0,14,2,0,0,0,0,0,0,0,0,0,'Gluth - the Thaddius door unlocked'),
(1593204,0,0,26,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,85,'Gluth - at the player seen'),
(1593601,0,0,37,4,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Heigan the Unclean - in progress (4 = 1)'),
(1593601,0,1,49,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Heigan - the zone'),
(1593601,0,2,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Heigan - the fight'),
(1593601,0,3,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Heigan - round 1'),
(1593601,0,4,114,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Heigan - nobody ported'),
(1593601,0,5,114,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Heigan - the slay gate shut'),
(1593601,0,6,68,5330230,5,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Heigan - every player unmarked [heigan:130]'),
(1593601,0,7,0,1,0,0,0,0,0,0,0,533310,533311,533312,0,0,0,0,0,0,'Heigan - aggro: one of his three lines'),
(1593602,0,0,37,4,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Heigan the Unclean - home (4 = 2)'),
(1593602,0,1,80,0,0,0,0,533018,0,14,0,0,0,0,0,0,0,0,0,0,'Heigan - his entry open'),
(1593603,0,0,37,4,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Heigan the Unclean - done (4 = 3)'),
(1593603,0,1,80,0,0,0,0,533018,0,14,0,0,0,0,0,0,0,0,0,0,'Heigan - his entry open'),
(1593603,0,2,80,0,0,0,0,533047,0,14,0,0,0,0,0,0,0,0,0,0,'Heigan - his old exit open'),
(1593603,0,3,80,0,0,0,0,533035,0,14,0,0,0,0,0,0,0,0,0,0,'Heigan - Loatheb\'s door open'),
(1593603,0,4,0,1,0,0,0,0,0,0,0,533319,0,0,0,0,0,0,0,0,'Heigan - dead'),
(1593604,0,0,80,1,0,0,0,533018,0,14,0,0,0,0,0,0,0,0,0,0,'Heigan - his entry shut'),
(1593611,0,0,15,29998,0,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Heigan - Decrepit Fever'),
(1593612,0,0,39,5330245,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'Heigan - a round'),
(1593613,0,0,39,5330245,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'Heigan - a round'),
(1593613,0,1,39,5330246,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'Heigan - the dance fissures'),
(1593616,0,0,39,5330249,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'Heigan - the port'),
(1593617,0,0,39,5330249,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'Heigan - the port'),
(1593620,0,0,0,1,0,0,0,0,0,0,0,533314,533315,533316,533317,0,0,0,0,0,'Heigan - a taunt: one of four'),
(1593621,0,0,114,2,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Heigan - the slay gate open'),
(1593622,0,0,0,1,0,0,0,0,0,0,0,533313,0,0,0,0,0,0,0,0,'Heigan - a kill'),
(1593623,0,0,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Heigan - the fight'),
(1593623,0,1,43,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Heigan - chasing again'),
(1593623,0,2,42,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Heigan - melee again'),
(1593623,0,3,5,0,29350,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Heigan - the cloud channel stopped'),
(1593623,0,4,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Heigan - round 1'),
(1593623,0,5,114,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Heigan - nobody ported'),
(1593623,0,6,114,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Heigan - the slay gate shut'),
(1593690,0,0,33,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Heigan the Unclean - out of the fight'),
(1593691,0,0,33,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Heigan - out of the fight'),
(1595201,0,0,37,2,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Maexxna - in progress (2 = 1)'),
(1595201,0,1,80,1,0,0,0,533013,0,14,0,0,0,0,0,0,0,0,0,532001,'Maexxna - her inner web shut'),
(1595202,0,0,37,2,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Maexxna - home (2 = 2)'),
(1595202,0,1,80,0,0,0,0,533013,0,14,0,0,0,0,0,0,0,0,0,532001,'Maexxna - her inner web open'),
(1595202,0,2,68,5335001,2,17055,100,0,0,0,0,0,0,0,0,0,0,0,0,0,'Maexxna - every Spiderling within 100 yd gone'),
(1595203,0,0,37,2,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Maexxna - done (2 = 3)'),
(1595203,0,1,80,0,0,0,0,533013,0,14,0,0,0,0,0,0,0,0,0,532001,'Maexxna - her inner web open'),
(1595203,0,2,80,0,0,0,0,533023,0,14,0,0,0,0,0,0,0,0,0,0,'Maexxna - the wing ramp open'),
(1595203,0,3,80,0,0,0,0,533031,0,14,0,0,0,0,0,0,0,0,0,0,'Maexxna - the wing eye open'),
(1595203,0,4,80,0,0,0,0,533124,0,14,0,0,0,0,0,0,0,0,0,0,'Maexxna - the wing portal open'),
(1595203,0,5,4,9,16,2,0,533124,0,14,2,0,0,0,0,0,0,0,0,0,'Maexxna - the wing portal usable'),
(1595203,0,6,39,5330020,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'Maexxna - the hub portal, if the wings are cleared'),
(1595203,0,7,113,5338001,10000,10000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Maexxna - done: Kel\'Thuzad\'s taunt in 10 s'),
(1595204,0,0,26,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,85,'Maexxna - at the player seen'),
(1595211,0,0,15,29484,0,0,0,0,0,1,8,0,0,0,0,0,0,0,0,0,'Maexxna - Web Spray'),
(1595212,0,0,15,28741,0,0,0,0,0,1,8,0,0,0,0,0,0,0,0,0,'Maexxna - Poison Shock'),
(1595213,0,0,15,28776,0,0,0,0,0,1,8,0,0,0,0,0,0,0,0,0,'Maexxna - Necrotic Poison'),
(1595214,0,0,15,29434,0,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Maexxna - Summon Spiderlings'),
(1595216,0,0,107,0,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,0,'Maexxna - a random one of her threat list'),
(1595216,0,1,26,0,0,0,0,0,0,131,273,0,0,0,0,0,0,0,0,0,'Spiderling - at it'),
(1595216,0,2,75,100,0,0,0,0,0,131,273,0,0,0,0,0,0,0,0,0,'Spiderling - 100 threat on it'),
(1595217,0,0,68,5330202,5,0,0,0,0,0,4,533222,0,0,0,0,0,0,0,0,'Web Wrap - every player unmarked as the round is done'),
(1595217,0,1,114,0,255,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Web Wrap - the eight wall spots free'),
(1595217,0,10,140,0,1500,1,0,0,0,131,18,200,50,0,0,3507.84,-3832.71,319,0,533244,'Web Wrap 1 of 3 - launched to wall spot 7'),
(1595217,0,11,140,0,1500,1,0,0,0,131,18,200,50,0,0,3493.35,-3834.06,318.71,0,533247,'Web Wrap 1 of 3 - launched to wall spot 8'),
(1595217,0,12,113,5330204,2000,2000,0,0,0,131,18,0,0,0,0,0,0,0,0,229561,'Web Wrap 1 of 3 - the web on him in 2 s'),
(1595217,0,13,114,1,1,0,0,0,0,131,18,0,0,0,0,0,0,0,0,229561,'Web Wrap 1 of 3 - marked'),
(1595217,0,14,107,0,0,0,0,0,157,136,24,0,0,0,0,0,0,0,0,10533216,'Web Wrap 2 of 3 - a random threat-list player but the victim, alive, not a GM, in sight, not wrapped, not marked'),
(1595217,0,15,134,0,8,0,0,0,0,131,16,0,0,0,0,0,0,0,0,531071,'Web Wrap 2 of 3 - a free wall spot, its number in his data 0'),
(1595217,0,16,140,0,1500,1,0,0,0,131,18,200,50,0,0,3562.4,-3890.35,314.3,0,533226,'Web Wrap 2 of 3 - launched to wall spot 1'),
(1595217,0,17,140,0,1500,1,0,0,0,131,18,200,50,0,0,3560.78,-3878.1,316.18,0,533229,'Web Wrap 2 of 3 - launched to wall spot 2'),
(1595217,0,18,140,0,1500,1,0,0,0,131,18,200,50,0,0,3554.95,-3863.24,314.46,0,533232,'Web Wrap 2 of 3 - launched to wall spot 3'),
(1595217,0,19,140,0,1500,1,0,0,0,131,18,200,50,0,0,3549.02,-3855.07,311.58,0,533235,'Web Wrap 2 of 3 - launched to wall spot 4'),
(1595217,0,2,107,0,0,0,0,0,157,136,24,0,0,0,0,0,0,0,0,10533216,'Web Wrap 1 of 3 - a random threat-list player but the victim, alive, not a GM, in sight, not wrapped, not marked'),
(1595217,0,20,140,0,1500,1,0,0,0,131,18,200,50,0,0,3538.34,-3844.68,314.21,0,533238,'Web Wrap 2 of 3 - launched to wall spot 5'),
(1595217,0,21,140,0,1500,1,0,0,0,131,18,200,50,0,0,3526.43,-3838.73,317.1,0,533241,'Web Wrap 2 of 3 - launched to wall spot 6'),
(1595217,0,22,140,0,1500,1,0,0,0,131,18,200,50,0,0,3507.84,-3832.71,319,0,533244,'Web Wrap 2 of 3 - launched to wall spot 7'),
(1595217,0,23,140,0,1500,1,0,0,0,131,18,200,50,0,0,3493.35,-3834.06,318.71,0,533247,'Web Wrap 2 of 3 - launched to wall spot 8'),
(1595217,0,24,113,5330204,2000,2000,0,0,0,131,18,0,0,0,0,0,0,0,0,229561,'Web Wrap 2 of 3 - the web on him in 2 s'),
(1595217,0,25,114,1,1,0,0,0,0,131,18,0,0,0,0,0,0,0,0,229561,'Web Wrap 2 of 3 - marked'),
(1595217,0,26,107,0,0,0,0,0,157,136,24,0,0,0,0,0,0,0,0,10533216,'Web Wrap 3 of 3 - a random threat-list player but the victim, alive, not a GM, in sight, not wrapped, not marked'),
(1595217,0,27,134,0,8,0,0,0,0,131,16,0,0,0,0,0,0,0,0,531071,'Web Wrap 3 of 3 - a free wall spot, its number in his data 0'),
(1595217,0,28,140,0,1500,1,0,0,0,131,18,200,50,0,0,3562.4,-3890.35,314.3,0,533226,'Web Wrap 3 of 3 - launched to wall spot 1'),
(1595217,0,29,140,0,1500,1,0,0,0,131,18,200,50,0,0,3560.78,-3878.1,316.18,0,533229,'Web Wrap 3 of 3 - launched to wall spot 2'),
(1595217,0,3,134,0,8,0,0,0,0,131,16,0,0,0,0,0,0,0,0,531071,'Web Wrap 1 of 3 - a free wall spot, its number in his data 0'),
(1595217,0,30,140,0,1500,1,0,0,0,131,18,200,50,0,0,3554.95,-3863.24,314.46,0,533232,'Web Wrap 3 of 3 - launched to wall spot 3'),
(1595217,0,31,140,0,1500,1,0,0,0,131,18,200,50,0,0,3549.02,-3855.07,311.58,0,533235,'Web Wrap 3 of 3 - launched to wall spot 4'),
(1595217,0,32,140,0,1500,1,0,0,0,131,18,200,50,0,0,3538.34,-3844.68,314.21,0,533238,'Web Wrap 3 of 3 - launched to wall spot 5'),
(1595217,0,33,140,0,1500,1,0,0,0,131,18,200,50,0,0,3526.43,-3838.73,317.1,0,533241,'Web Wrap 3 of 3 - launched to wall spot 6'),
(1595217,0,34,140,0,1500,1,0,0,0,131,18,200,50,0,0,3507.84,-3832.71,319,0,533244,'Web Wrap 3 of 3 - launched to wall spot 7');
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1595217,0,35,140,0,1500,1,0,0,0,131,18,200,50,0,0,3493.35,-3834.06,318.71,0,533247,'Web Wrap 3 of 3 - launched to wall spot 8'),
(1595217,0,36,113,5330204,2000,2000,0,0,0,131,18,0,0,0,0,0,0,0,0,229561,'Web Wrap 3 of 3 - the web on him in 2 s'),
(1595217,0,37,114,1,1,0,0,0,0,131,18,0,0,0,0,0,0,0,0,229561,'Web Wrap 3 of 3 - marked'),
(1595217,0,4,140,0,1500,1,0,0,0,131,18,200,50,0,0,3562.4,-3890.35,314.3,0,533226,'Web Wrap 1 of 3 - launched to wall spot 1'),
(1595217,0,5,140,0,1500,1,0,0,0,131,18,200,50,0,0,3560.78,-3878.1,316.18,0,533229,'Web Wrap 1 of 3 - launched to wall spot 2'),
(1595217,0,6,140,0,1500,1,0,0,0,131,18,200,50,0,0,3554.95,-3863.24,314.46,0,533232,'Web Wrap 1 of 3 - launched to wall spot 3'),
(1595217,0,7,140,0,1500,1,0,0,0,131,18,200,50,0,0,3549.02,-3855.07,311.58,0,533235,'Web Wrap 1 of 3 - launched to wall spot 4'),
(1595217,0,8,140,0,1500,1,0,0,0,131,18,200,50,0,0,3538.34,-3844.68,314.21,0,533238,'Web Wrap 1 of 3 - launched to wall spot 5'),
(1595217,0,9,140,0,1500,1,0,0,0,131,18,200,50,0,0,3526.43,-3838.73,317.1,0,533241,'Web Wrap 1 of 3 - launched to wall spot 6'),
(1595218,0,0,68,5330205,4,0,200,0,0,0,4,85,0,0,0,0,0,0,0,0,'Maexxna - Web Spray on each player of her threat list'),
(1595311,0,0,68,5330017,2,16505,100,0,0,0,0,0,0,0,0,0,0,0,0,0,'Faerlina - her followers gone'),
(1595311,0,1,68,5330017,2,16506,100,0,0,0,0,0,0,0,0,0,0,0,0,0,'Faerlina - her worshippers gone'),
(1595311,0,2,10,16505,20000,0,0,0,0,0,0,0,0,-1,6,3359.75,-3621.77,261.18,4.54,0,'Faerlina - a Naxxramas Follower'),
(1595311,0,3,10,16505,20000,0,0,0,0,0,0,0,0,-1,6,3346.29,-3619.32,261.18,4.61,0,'Faerlina - a Naxxramas Follower'),
(1595311,0,4,10,16506,20000,0,0,0,0,0,0,0,0,-1,6,3350.61,-3619.74,261.18,4.65,0,'Faerlina - a Naxxramas Worshipper'),
(1595311,0,5,10,16506,20000,0,0,0,0,0,0,0,0,-1,6,3341.36,-3619.35,261.18,4.68,0,'Faerlina - a Naxxramas Worshipper'),
(1595311,0,6,10,16506,20000,0,0,0,0,0,0,0,0,-1,6,3356.69,-3621.17,261.18,4.38,0,'Faerlina - a Naxxramas Worshipper'),
(1595311,0,7,10,16506,20000,0,0,0,0,0,0,0,0,-1,6,3364.08,-3622.85,261.18,4.35,0,'Faerlina - a Naxxramas Worshipper'),
(1595312,0,0,37,1,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Faerlina - failed (1 = 2)'),
(1595312,0,1,80,0,0,0,0,533033,0,14,0,0,0,0,0,0,0,0,0,0,'Faerlina - her web open'),
(1595313,0,0,68,5330017,2,16505,100,0,0,0,0,0,0,0,0,0,0,0,0,0,'Faerlina - her followers gone'),
(1595313,0,1,68,5330017,2,16506,100,0,0,0,0,0,0,0,0,0,0,0,0,0,'Faerlina - her worshippers gone'),
(1595313,0,2,10,16505,20000,0,0,0,0,0,0,0,0,-1,6,3359.75,-3621.77,261.18,4.54,0,'Faerlina - a Naxxramas Follower'),
(1595313,0,3,10,16505,20000,0,0,0,0,0,0,0,0,-1,6,3346.29,-3619.32,261.18,4.61,0,'Faerlina - a Naxxramas Follower'),
(1595313,0,4,10,16506,20000,0,0,0,0,0,0,0,0,-1,6,3350.61,-3619.74,261.18,4.65,0,'Faerlina - a Naxxramas Worshipper'),
(1595313,0,5,10,16506,20000,0,0,0,0,0,0,0,0,-1,6,3341.36,-3619.35,261.18,4.68,0,'Faerlina - a Naxxramas Worshipper'),
(1595313,0,6,10,16506,20000,0,0,0,0,0,0,0,0,-1,6,3356.69,-3621.17,261.18,4.38,0,'Faerlina - a Naxxramas Worshipper'),
(1595313,0,7,10,16506,20000,0,0,0,0,0,0,0,0,-1,6,3364.08,-3622.85,261.18,4.35,0,'Faerlina - a Naxxramas Worshipper'),
(1595314,0,0,0,1,0,0,0,0,0,0,0,533101,0,0,0,0,0,0,0,0,'Faerlina - "Slay them in the master\'s name!"'),
(1595314,0,1,37,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Faerlina - in progress (1 = 1)'),
(1595314,0,2,68,5330018,2,16505,100,0,0,0,0,0,0,0,0,0,0,0,0,0,'Faerlina - her followers at her puller'),
(1595314,0,3,68,5330018,2,16506,100,0,0,0,0,0,0,0,0,0,0,0,0,0,'Faerlina - her worshippers at her puller'),
(1595314,0,4,80,1,0,0,0,533033,0,14,0,0,0,0,0,0,0,0,0,0,'Faerlina - her web shut'),
(1595315,0,0,0,1,0,0,0,0,0,0,0,533102,533103,0,0,0,0,0,0,0,'Faerlina - a kill'),
(1595316,0,0,0,1,0,0,0,0,0,0,0,533104,0,0,0,0,0,0,0,0,'Faerlina - "The master... will avenge me!"'),
(1595316,0,1,37,1,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Faerlina - done (1 = 3)'),
(1595316,0,2,80,0,0,0,0,533033,0,14,0,0,0,0,0,0,0,0,0,0,'Faerlina - her web open'),
(1595316,0,3,4,9,18,2,0,533202,0,14,2,0,0,0,0,0,0,0,0,0,'Faerlina - her door unlocked'),
(1595316,0,4,80,0,0,0,0,533020,0,14,0,0,0,0,0,0,0,0,0,0,'Faerlina - Maexxna\'s outer web open'),
(1595318,0,0,15,28794,0,0,0,0,0,4,24,0,0,0,0,0,0,0,0,0,'Faerlina - Rain of Fire'),
(1595319,0,0,15,28798,0,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Faerlina - Enrage'),
(1595319,0,1,0,1,0,0,0,0,0,0,0,533105,533106,533107,0,0,0,0,0,0,'Faerlina - her enrage'),
(1595321,0,0,68,5330019,2,16505,150,0,0,0,0,0,0,0,0,0,0,0,0,0,'Faerlina - her followers out of the fight'),
(1595321,0,1,68,5330019,2,16506,150,0,0,0,0,0,0,0,0,0,0,0,0,0,'Faerlina - her worshippers out of the fight'),
(1595321,0,2,33,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Faerlina - out of the fight'),
(1595401,0,0,37,3,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Noth the Plaguebringer - in progress (3 = 1)'),
(1595401,0,1,49,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Noth - the zone'),
(1595401,0,2,80,1,0,0,0,533016,0,14,0,0,0,0,0,0,0,0,0,0,'Noth - his entry shut'),
(1595401,0,3,80,1,0,0,0,533018,0,14,0,0,0,0,0,0,0,0,0,0,'Noth - Heigan\'s entry shut'),
(1595401,0,4,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Noth - on the ground'),
(1595401,0,5,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Noth - no balcony yet'),
(1595401,0,6,114,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Noth - the slay gate shut'),
(1595401,0,7,0,1,0,0,0,0,0,0,0,533300,533301,533302,0,0,0,0,0,0,'Noth - aggro: one of his three lines'),
(1595402,0,0,37,3,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Noth the Plaguebringer - home (3 = 2)'),
(1595402,0,1,80,0,0,0,0,533016,0,14,0,0,0,0,0,0,0,0,0,0,'Noth - his entry open'),
(1595402,0,2,80,1,0,0,0,533018,0,14,0,0,0,0,0,0,0,0,0,0,'Noth - Heigan\'s entry shut'),
(1595402,0,3,68,5330206,2,16981,150,0,0,0,0,0,0,0,0,0,0,0,0,0,'Noth - the Plagued Guardians gone'),
(1595402,0,4,68,5330206,2,16982,150,0,0,0,0,0,0,0,0,0,0,0,0,0,'Noth - the Plagued Constructs gone'),
(1595402,0,5,68,5330206,2,16983,150,0,0,0,0,0,0,0,0,0,0,0,0,0,'Noth - the Plagued Champions gone'),
(1595402,0,6,68,5330206,2,16984,150,0,0,0,0,0,0,0,0,0,0,0,0,0,'Noth - the Plagued Warriors gone'),
(1595403,0,0,37,3,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Noth the Plaguebringer - done (3 = 3)'),
(1595403,0,1,80,0,0,0,0,533016,0,14,0,0,0,0,0,0,0,0,0,0,'Noth - his entry open'),
(1595403,0,2,80,0,0,0,0,533017,0,14,0,0,0,0,0,0,0,0,0,0,'Noth - his exit open'),
(1595403,0,3,80,0,0,0,0,533018,0,14,0,0,0,0,0,0,0,0,0,0,'Noth - Heigan\'s entry open'),
(1595403,0,4,0,1,0,0,0,0,0,0,0,533306,0,0,0,0,0,0,0,0,'Noth - dead'),
(1595411,0,0,15,29213,0,0,0,0,0,1,8,0,0,0,0,0,0,0,0,0,'Noth - Curse of the Plaguebringer'),
(1595412,0,0,15,29212,6,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Noth - Cripple'),
(1595412,0,1,39,5330226,5330227,5330228,5330229,0,0,0,1024,0,0,0,0,0,0,0,0,0,'Noth - Blink to one of four spots'),
(1595412,0,2,29,8,0,0,0,0,0,0,0,0,0,0,0,-100,0,0,0,0,'Noth - all threat gone'),
(1595412,0,3,26,0,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,0,'Noth - at a random target'),
(1595413,0,0,0,1,0,0,0,0,0,0,0,533303,0,0,0,0,0,0,0,0,'Noth - the line as his adds come'),
(1595413,0,1,15,29247,2,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Noth - Plagued Warrior spell 29247'),
(1595413,0,2,15,29248,2,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Noth - Plagued Warrior spell 29248'),
(1595413,0,3,15,29249,2,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Noth - Plagued Warrior spell 29249'),
(1595416,0,0,39,5330225,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'Noth - the second wave'),
(1595417,0,0,15,29231,2,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Noth - teleport back'),
(1595417,0,1,115,1595418,2000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Noth - vulnerability off in 2 s'),
(1595417,0,2,115,1595415,3600000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Noth - no first wave'),
(1595417,0,3,115,1595416,3600000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Noth - no second wave'),
(1595420,0,0,114,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Noth - the slay gate open'),
(1595422,0,0,49,1,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,'Plagued Guardian - the zone'),
(1595423,0,0,49,1,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,'Plagued Construct - the zone'),
(1595424,0,0,49,1,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,'Plagued Champion - the zone'),
(1595425,0,0,49,1,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,'Plagued Warrior - the zone'),
(1595426,0,0,18,3000,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,'Plagued Guardian - gone'),
(1595427,0,0,18,3000,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,'Plagued Construct - gone'),
(1595428,0,0,18,3000,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,'Plagued Champion - gone'),
(1595429,0,0,18,3000,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,'Plagued Warrior - gone'),
(1595490,0,0,33,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Noth the Plaguebringer - out of the fight'),
(1595601,0,0,39,5330023,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'Anub\'Rekhan - his two Crypt Guards'),
(1595602,0,0,37,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Anub\'Rekhan - in progress (0 = 1)'),
(1595602,0,1,49,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Anub\'Rekhan - the zone'),
(1595602,0,2,68,5330021,2,16573,200,0,0,0,0,0,0,0,0,0,0,0,0,0,'Anub\'Rekhan - his Crypt Guards into the zone'),
(1595602,0,3,0,0,0,0,0,0,0,0,0,13000,13002,13003,0,0,0,0,0,0,'Anub\'Rekhan - one of three aggro lines'),
(1595602,0,4,80,1,0,0,0,533008,0,14,0,0,0,0,0,0,0,0,0,0,'Anub\'Rekhan - his door shut'),
(1595604,0,0,37,0,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Anub\'Rekhan - done (0 = 3)'),
(1595604,0,1,80,0,0,0,0,533008,0,14,0,0,0,0,0,0,0,0,0,0,'Anub\'Rekhan - his door open'),
(1595604,0,2,4,9,2,2,0,533012,0,14,2,0,0,0,0,0,0,0,0,0,'Anub\'Rekhan - his gate unlocked'),
(1595605,0,0,26,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,85,'Anub\'Rekhan - at the player seen'),
(1595614,0,0,44,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Anub\'Rekhan - phase 2, Locust Swarm is on him'),
(1595615,0,0,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Anub\'Rekhan - phase 0, Locust Swarm is gone'),
(1595616,0,0,0,0,0,0,0,0,0,0,0,13005,0,0,0,0,0,0,0,0,'Anub\'Rekhan - the slay line'),
(1595690,0,0,33,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Anub\'Rekhan - out of the fight'),
(1598901,0,0,37,13,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Sapphiron - in progress (13 = 1)'),
(1598902,0,0,37,13,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Sapphiron - home (13 = 0)'),
(1598911,0,0,15,28542,0,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Sapphiron - Life Drain'),
(1598912,0,0,68,5330230,5,0,0,0,0,0,4,533222,0,0,0,0,0,0,0,0,'Sapphiron - every player unmarked for the new Blizzard'),
(1598912,0,1,10,16474,30000,0,0,512,0,4,16,983040,0,-1,3,5,0,0.3,0,0,'Sapphiron - Blizzard beside a random player'),
(1598916,0,0,15,28524,0,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Sapphiron - Frost Breath'),
(1598916,0,1,115,1598917,7000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Sapphiron - the landing in 7 s'),
(1598921,0,0,15,28529,34,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Sapphiron - Frost Aura'),
(1598922,0,0,15,26662,0,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Sapphiron - Berserk'),
(1598922,0,1,0,2,0,0,0,0,0,0,0,533420,0,0,0,0,0,0,0,0,'Sapphiron - enrages'),
(1598926,0,0,103,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Sapphiron - unseen while he sleeps'),
(1599003,0,0,37,14,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Kel\'Thuzad - done (14 = 3)'),
(1599003,0,1,80,0,0,0,0,533026,0,14,0,0,0,0,0,0,0,0,0,48008,'Kel\'Thuzad - his door open'),
(1599003,0,2,0,1,0,0,0,0,0,0,0,533427,0,0,0,0,0,0,0,0,'Kel\'Thuzad - dead'),
(1599003,0,3,68,5330370,2,16441,300,0,0,0,0,0,0,0,0,0,0,0,0,0,'Kel\'Thuzad - the Guardians out of the fight'),
(1599003,0,4,68,5330356,0,180322,100,0,0,0,4,0,0,0,0,0,0,0,0,0,'Kel\'Thuzad - the gameobjects of 180322 within 100 yd gone'),
(1599007,0,0,15,28478,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,'Kel\'Thuzad - Frostbolt'),
(1599013,0,0,15,28498,2,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Kel\'Thuzad - Berserk'),
(1599015,0,0,39,5330377,5330378,5330379,5330380,0,0,0,1024,0,0,0,0,0,0,0,0,0,'Kel\'Thuzad - a window portal at random'),
(1599015,0,1,114,3,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Kel\'Thuzad - one more Guardian'),
(1599017,0,0,0,1,0,0,0,0,0,0,0,533425,533426,0,0,0,0,0,0,0,'Kel\'Thuzad - a kill'),
(1599018,0,0,68,5330381,2,16441,130,0,0,0,0,0,0,0,0,0,0,0,0,0,'Kel\'Thuzad - Blood Tap on the Guardians'),
(1599090,0,0,33,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Kel\'Thuzad - out of the fight'),
(1601101,0,0,37,5,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Loatheb - in progress (5 = 1)'),
(1601101,0,1,80,1,0,0,0,533035,0,14,0,0,0,0,0,0,0,0,0,33003,'Loatheb - his door shut'),
(1601101,0,2,114,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Loatheb - no doom yet'),
(1601102,0,0,37,5,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Loatheb - home (5 = 2)'),
(1601102,0,1,80,0,0,0,0,533035,0,14,0,0,0,0,0,0,0,0,0,33003,'Loatheb - his door open'),
(1601103,0,0,37,5,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Loatheb - done (5 = 3)'),
(1601103,0,1,80,0,0,0,0,533035,0,14,0,0,0,0,0,0,0,0,0,33003,'Loatheb - his door open'),
(1601103,0,2,80,0,0,0,0,533022,0,14,0,0,0,0,0,0,0,0,0,0,'Loatheb - the wing ramp open'),
(1601103,0,3,80,0,0,0,0,533029,0,14,0,0,0,0,0,0,0,0,0,0,'Loatheb - the wing eye open'),
(1601103,0,4,80,0,0,0,0,533126,0,14,0,0,0,0,0,0,0,0,0,0,'Loatheb - the wing portal open'),
(1601103,0,5,4,9,16,2,0,533126,0,14,2,0,0,0,0,0,0,0,0,0,'Loatheb - the wing portal usable'),
(1601103,0,6,39,5330020,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'Loatheb - the hub portal, if the wings are cleared'),
(1601103,0,7,113,5338001,10000,10000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Loatheb - done: Kel\'Thuzad\'s taunt in 10 s'),
(1601104,0,0,26,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,85,'Loatheb - at the player seen'),
(1601111,0,0,114,0,1048575,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Loatheb - the twenty stalk spots free'),
(1601111,0,1,39,5330275,5330276,0,0,0,0,0,1024,0,0,0,0,0,0,0,0,0,'Loatheb - the spore spot'),
(1601111,0,2,113,5330272,0,10000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Loatheb - stalk 1 in 0-10 s'),
(1601111,0,3,113,5330272,0,10000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Loatheb - stalk 2 in 0-10 s'),
(1601111,0,4,113,5330272,0,10000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Loatheb - stalk 3 in 0-10 s'),
(1601111,0,5,113,5330272,0,10000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Loatheb - stalk 4 in 0-10 s'),
(1601111,0,6,113,5330272,0,10000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Loatheb - stalk 5 in 0-10 s'),
(1601111,0,7,113,5330272,0,10000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Loatheb - stalk 6 in 0-10 s'),
(1601113,0,0,10,16286,5000,0,0,0,0,0,4,0,0,-1,4,2951,-4016,274,0,533344,'Loatheb - a spore at spot 0'),
(1601113,0,1,10,16286,5000,0,0,0,0,0,4,0,0,-1,4,2870,-3978,274,0,533393,'Loatheb - a spore at spot 1'),
(1601114,0,0,15,29201,0,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Loatheb - Corrupted Mind'),
(1601115,0,0,15,29865,0,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Loatheb - Poison Aura'),
(1601116,0,0,15,30281,0,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Loatheb - Remove Curse'),
(1601117,0,0,15,29204,0,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Loatheb - Inevitable Doom'),
(1601117,0,1,114,3,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Loatheb - one more doom'),
(1601117,0,2,115,1601117,15000,0,0,0,0,0,4,0,0,0,0,0,0,0,0,533410,'Loatheb - the next in 15 s'),
(1601118,0,0,107,0,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,0,'Loatheb - a random one of his threat list'),
(1601118,0,1,26,0,0,0,0,0,0,131,273,0,0,0,0,0,0,0,0,0,'Spore - at it'),
(1601190,0,0,33,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Loatheb - out of the fight'),
(1602801,0,0,37,9,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Patchwerk - in progress (9 = 1)'),
(1602801,0,1,0,1,0,0,0,0,0,0,0,533380,533381,0,0,0,0,0,0,0,'Patchwerk - aggro: one of his two lines'),
(1602801,0,2,114,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Patchwerk - no missed strikes'),
(1602802,0,0,37,9,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Patchwerk - home (9 = 2)'),
(1602803,0,0,37,9,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Patchwerk - done (9 = 3)'),
(1602803,0,1,80,0,0,0,0,533005,0,14,0,0,0,0,0,0,0,0,0,0,'Patchwerk - his exit open'),
(1602803,0,2,0,1,0,0,0,0,0,0,0,533383,0,0,0,0,0,0,0,0,'Patchwerk - dead'),
(1602811,0,0,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Patchwerk - no strike landed yet'),
(1602811,0,1,114,0,1,0,0,0,262533,136,16,0,0,0,0,0,0,0,0,533622,'Patchwerk - a counted player has the most health: the strike lands (data 0)'),
(1602811,0,10,68,5330327,262148,0,200,0,0,0,4,533632,0,0,0,0,0,0,0,409407,'Patchwerk - +500 threat on each counted player of his threat list'),
(1602811,0,2,120,0,0,0,0,0,262533,136,16,0,0,0,0,0,0,0,0,533622,'Patchwerk - looks at the target (SetTargetGuid)'),
(1602811,0,3,15,28308,0,0,0,0,262533,136,16,0,0,0,0,0,0,0,0,533622,'Patchwerk - Hateful Strike on the counted player'),
(1602811,0,4,120,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,329152,'Patchwerk - looks at the tank (SetTargetGuid)');
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1602811,0,5,15,28308,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,533628,'Patchwerk - Hateful Strike on the tank, who is in reach'),
(1602811,0,6,114,0,1,0,0,0,0,1,0,0,0,0,0,0,0,0,0,533628,'Patchwerk - the strike lands on the tank (data 0)'),
(1602811,0,7,114,1,1,1,0,0,0,0,4,0,0,0,0,0,0,0,0,329152,'Patchwerk - no strike landed: one more miss'),
(1602811,0,8,15,20477,2,0,0,0,0,1,0,0,0,0,0,0,0,0,0,533630,'Patchwerk - three misses: Summon Player on the tank'),
(1602811,0,9,114,1,0,0,0,0,0,0,4,0,0,0,0,0,0,0,0,409407,'Patchwerk - a strike landed: no misses'),
(1602812,0,0,15,28131,0,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Patchwerk - Enrage'),
(1602812,0,1,0,2,0,0,0,0,0,0,0,533385,0,0,0,0,0,0,0,0,'Patchwerk - Enrage: his emote'),
(1602813,0,0,15,27680,0,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Patchwerk - Berserk'),
(1602813,0,1,0,2,0,0,0,0,0,0,0,533384,0,0,0,0,0,0,0,0,'Patchwerk - Berserk: his emote'),
(1602814,0,0,15,32309,0,0,0,0,0,1,8,0,0,0,0,0,0,0,0,0,'Patchwerk - Slimebolt from 7:30, every 5 s'),
(1602815,0,0,0,1,0,0,0,0,0,0,0,533382,0,0,0,0,0,0,0,0,'Patchwerk - a kill'),
(1605611,0,0,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Diseased Maggot - gone'),
(1605612,0,0,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Diseased Maggot - gone'),
(1605613,0,0,15,30079,34,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Diseased Maggot - Retching Plague'),
(1605711,0,0,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Rotting Maggot - gone'),
(1605712,0,0,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Rotting Maggot - gone'),
(1606002,0,0,37,7,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Gothik the Harvester - home (7 = 2)'),
(1606002,0,1,80,0,0,0,0,533006,0,14,0,0,0,0,0,0,0,0,0,0,'Gothik - his entry open'),
(1606002,0,2,80,0,0,0,0,533011,0,14,0,0,0,0,0,0,0,0,0,0,'Gothik - his combat gate open'),
(1606012,0,0,29,1,0,0,0,0,0,1,16,0,0,0,0,-100,0,0,0,533443,'Gothik - the victim on the other side of the gate: its threat gone'),
(1606015,0,0,15,28679,0,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Gothik - Harvest Soul'),
(1606018,0,0,68,5330320,2,16124,1000,0,0,0,0,0,0,0,0,0,0,0,0,0,'Gothik - the Unrelenting Trainees gone'),
(1606018,0,1,68,5330320,2,16125,1000,0,0,0,0,0,0,0,0,0,0,0,0,0,'Gothik - the Unrelenting Death Knights gone'),
(1606018,0,10,114,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Gothik - data 2 zero'),
(1606018,0,11,114,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Gothik - data 3 zero'),
(1606018,0,12,37,17,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Gothik - the gates shut (17 = 0)'),
(1606018,0,13,14,29230,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Gothik - no longer immune'),
(1606018,0,14,43,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Gothik - chasing'),
(1606018,0,15,42,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Gothik - melee'),
(1606018,0,16,6,533,14,0,0,0,0,0,0,0,0,0,0,2642.2,-3388.39,285.6,0,0,'Gothik - home at once'),
(1606018,0,2,68,5330320,2,16126,1000,0,0,0,0,0,0,0,0,0,0,0,0,0,'Gothik - the Unrelenting Riders gone'),
(1606018,0,3,68,5330320,2,16127,1000,0,0,0,0,0,0,0,0,0,0,0,0,0,'Gothik - the Spectral Trainees gone'),
(1606018,0,4,68,5330320,2,16148,1000,0,0,0,0,0,0,0,0,0,0,0,0,0,'Gothik - the Spectral Death Knights gone'),
(1606018,0,5,68,5330320,2,16149,1000,0,0,0,0,0,0,0,0,0,0,0,0,0,'Gothik - the Spectral Horses gone'),
(1606018,0,6,68,5330320,2,16150,1000,0,0,0,0,0,0,0,0,0,0,0,0,0,'Gothik - the Spectral Riders gone'),
(1606018,0,7,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Gothik - the speech'),
(1606018,0,8,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Gothik - data 0 zero'),
(1606018,0,9,114,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Gothik - data 1 zero'),
(1606019,0,0,0,1,0,0,0,0,0,0,0,533344,0,0,0,0,0,0,0,0,'Gothik - a kill'),
(1606020,0,0,10,16137,15000,0,0,0,0,0,0,65536,5330321,-1,3,0,0,0,0,0,'Gothik - the trigger of the trainee'),
(1606021,0,0,10,16137,15000,0,0,0,0,0,0,65536,5330323,-1,3,0,0,0,0,0,'Gothik - the trigger of the death knight'),
(1606022,0,0,10,16137,15000,0,0,0,0,0,0,65536,5330325,-1,3,0,0,0,0,0,'Gothik - the trigger of the rider'),
(1606090,0,0,33,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Gothik the Harvester - out of the fight'),
(1606101,0,0,37,6,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Instructor Razuvious - in progress (6 = 1)'),
(1606101,0,1,80,1,0,0,0,533006,0,14,0,0,0,0,0,0,0,0,0,0,'Razuvious - Gothik\'s entry shut'),
(1606101,0,2,0,1,0,0,0,0,0,0,0,533330,533331,533332,0,0,0,0,0,0,'Razuvious - aggro: one of three lines'),
(1606101,0,3,50,0,0,0,0,0,0,0,0,0,0,0,0,30,0,0,0,0,'Razuvious - the understudies within 30 yd'),
(1606101,0,4,115,1606121,2000000000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Razuvious - the role play off (1606121)'),
(1606101,0,5,115,1606122,2000000000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Razuvious - the role play off (1606122)'),
(1606101,0,6,115,1606123,2000000000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Razuvious - the role play off (1606123)'),
(1606101,0,7,115,1606124,2000000000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Razuvious - the role play off (1606124)'),
(1606101,0,8,115,1606125,2000000000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Razuvious - the role play off (1606125)'),
(1606101,0,9,115,1606126,2000000000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Razuvious - the role play off (1606126)'),
(1606102,0,0,37,6,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Instructor Razuvious - home (6 = 2)'),
(1606102,0,1,80,1,0,0,0,533006,0,14,0,0,0,0,0,0,0,0,0,0,'Razuvious - Gothik\'s entry shut'),
(1606102,0,2,39,5330281,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'Razuvious - the understudies anew'),
(1606103,0,0,37,6,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Instructor Razuvious - done (6 = 3)'),
(1606103,0,1,80,0,0,0,0,533006,0,14,0,0,0,0,0,0,0,0,0,0,'Razuvious - Gothik\'s entry open'),
(1606103,0,2,0,1,0,0,0,0,0,0,0,533339,0,0,0,0,0,0,0,0,'Razuvious - dead'),
(1606103,0,3,15,29125,2,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Razuvious - Hopeless on himself'),
(1606104,0,0,26,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,85,'Instructor Razuvious - at the player seen'),
(1606112,0,0,15,26613,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,'Razuvious - Unbalancing Strike on his victim, every 30 s'),
(1606113,0,0,15,29107,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,'Razuvious - Disrupting Shout'),
(1606113,0,1,0,3,0,0,0,0,0,0,0,533320,0,0,0,0,0,0,0,0,'Razuvious - Disrupting Shout: his emote'),
(1606114,0,0,0,1,0,0,0,0,0,0,0,533335,533336,533337,533338,0,0,0,0,0,'Razuvious - the command: one of four lines'),
(1606115,0,0,0,1,0,0,0,0,0,0,0,533333,533334,0,0,0,0,0,0,0,'Razuvious - a kill: one of two lines'),
(1606117,0,0,68,5330282,2,16803,100,0,0,0,4,533393,0,0,0,0,0,0,0,0,'Razuvious - turns to his buddy'),
(1606117,0,1,115,1606121,1000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Razuvious - the role play step 1 in 1000 ms'),
(1606117,0,2,115,1606122,1750,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Razuvious - the role play step 2 in 1750 ms'),
(1606117,0,3,115,1606123,3500,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Razuvious - the role play step 3 in 3500 ms'),
(1606117,0,4,115,1606124,8000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Razuvious - the role play step 4 in 8000 ms'),
(1606117,0,5,115,1606125,12000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Razuvious - the role play step 5 in 12000 ms'),
(1606117,0,6,115,1606126,12500,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Razuvious - the role play step 6 in 12500 ms'),
(1606121,0,0,1,5,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Razuvious - an exclamation'),
(1606122,0,0,68,5330283,2,16803,100,0,0,0,4,533393,0,0,0,0,0,0,0,0,'Understudy - turns to Razuvious'),
(1606123,0,0,68,5330284,2,16803,100,0,0,0,4,533393,0,0,0,0,0,0,0,0,'Understudy - talks'),
(1606124,0,0,68,5330285,2,16803,100,0,0,0,4,533393,0,0,0,0,0,0,0,0,'Understudy - salutes'),
(1606125,0,0,68,5330286,2,16803,100,0,0,0,4,533393,0,0,0,0,0,0,0,0,'Understudy - faces the combat dummy'),
(1606126,0,0,68,5330287,2,16803,100,0,0,0,4,533393,0,0,0,0,0,0,0,0,'Understudy - ready'),
(1606190,0,0,33,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Razuvious - out of the fight'),
(1606202,0,0,37,8,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Highlord Mograine - failed (8 = 2)'),
(1606202,0,1,37,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Highlord Mograine - no Horseman dead (15 = 0)'),
(1606202,0,2,71,0,0,0,0,88754,0,11,2,0,0,0,0,0,0,0,0,0,'Highlord Mograine - Sir Zeliek back, if dead'),
(1606202,0,3,71,0,0,0,0,88752,0,11,2,0,0,0,0,0,0,0,0,0,'Highlord Mograine - Thane Korth\'azz back, if dead'),
(1606202,0,4,71,0,0,0,0,88753,0,11,2,0,0,0,0,0,0,0,0,0,'Highlord Mograine - Lady Blaumeux back, if dead'),
(1606202,0,5,80,0,0,0,0,533002,0,14,0,0,0,0,0,0,0,0,0,230050,'Highlord Mograine - their door open'),
(1606202,0,6,39,5330102,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'Highlord Mograine - home: every spirit gone'),
(1606204,0,0,26,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,85,'Highlord Mograine - at the player seen'),
(1606205,0,0,15,28881,2,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Highlord Mograine - Righteous Fire on himself'),
(1606205,0,1,39,5330038,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'Highlord Mograine - what comes later'),
(1606206,0,0,0,0,0,0,0,0,0,0,0,533367,533368,0,0,0,0,0,0,0,'Highlord Mograine - a kill: one of two lines'),
(1606207,0,0,15,29061,0,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Highlord Mograine - Shield Wall'),
(1606207,0,1,115,1606208,30000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Highlord Mograine - the second wall allowed in 30 s'),
(1606208,0,0,114,3,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Highlord Mograine - the second wall allowed (data 3)'),
(1606209,0,0,15,29061,0,0,0,0,0,0,4,0,0,0,0,0,0,0,0,533295,'Highlord Mograine - Shield Wall'),
(1606210,0,0,114,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Highlord Mograine - the second wall not allowed (data 3)'),
(1606210,0,1,114,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Highlord Mograine - no say ready (data 2)'),
(1606211,0,0,15,28834,0,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Highlord Mograine - his Mark'),
(1606211,0,1,29,8,0,0,0,0,0,0,0,0,0,0,0,-50,0,0,0,0,'Highlord Mograine - the threat on all halved'),
(1606212,0,0,15,28836,2,2,250,0,0,0,0,0,0,0,0,0,0,0,0,533748,'Highlord Mograine - 2 Marks: Mark damage of 250'),
(1606212,0,1,15,28836,2,2,1000,0,0,0,0,0,0,0,0,0,0,0,0,533749,'Highlord Mograine - 3 Marks: Mark damage of 1000'),
(1606212,0,2,15,28836,2,2,3000,0,0,0,0,0,0,0,0,0,0,0,0,533750,'Highlord Mograine - 4 Marks: Mark damage of 3000'),
(1606212,0,3,15,28836,2,4,1000,0,0,0,0,28834,0,0,0,0,0,0,0,533751,'Highlord Mograine - 5 Marks or more: Mark damage of 1000 for each'),
(1606213,0,0,68,5330385,2,16062,500,0,0,0,0,116,0,0,0,0,0,0,0,0,'The Horsemen - Highlord Mograine out of the fight'),
(1606213,0,1,68,5330385,2,16063,500,0,0,0,0,116,0,0,0,0,0,0,0,0,'The Horsemen - Sir Zeliek out of the fight'),
(1606213,0,2,68,5330385,2,16064,500,0,0,0,0,116,0,0,0,0,0,0,0,0,'The Horsemen - Thane Korth\'azz out of the fight'),
(1606213,0,3,68,5330385,2,16065,500,0,0,0,0,116,0,0,0,0,0,0,0,0,'The Horsemen - Lady Blaumeux out of the fight'),
(1606214,0,0,29,1,0,0,0,0,0,9,272,0,0,0,0,-100,0,0,0,533222,'Highlord Mograine - the pet\'s threat gone'),
(1606214,0,1,75,100,0,0,0,0,0,9,272,0,0,0,0,0,0,0,0,533222,'Highlord Mograine - 100 threat on the owner'),
(1606214,0,2,26,0,0,0,0,0,0,9,272,0,0,0,0,0,0,0,0,533222,'Highlord Mograine - at the owner'),
(1606215,0,0,15,25104,2,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,'Highlord Mograine - Summon Player on his victim'),
(1606216,0,0,68,5330036,2,16063,500,0,0,0,0,1100,0,0,0,0,0,0,0,0,'Highlord Mograine - Sir Zeliek at his victim, if alive and idle'),
(1606216,0,1,68,5330036,2,16064,500,0,0,0,0,1100,0,0,0,0,0,0,0,0,'Highlord Mograine - Thane Korth\'azz at his victim, if alive and idle'),
(1606216,0,2,68,5330036,2,16065,500,0,0,0,0,1100,0,0,0,0,0,0,0,0,'Highlord Mograine - Lady Blaumeux at his victim, if alive and idle'),
(1606217,0,0,114,2,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Highlord Mograine - the say ready (data 2)'),
(1606218,0,0,0,0,0,0,0,0,0,0,4,533369,0,0,0,0,0,0,0,533393,'Highlord Mograine - Righteous Fire hit'),
(1606218,0,1,115,1606217,12000,0,0,0,0,0,4,0,0,0,0,0,0,0,0,533393,'Highlord Mograine - the say ready again in 12 s'),
(1606218,0,2,114,2,0,0,0,0,0,0,4,0,0,0,0,0,0,0,0,533393,'Highlord Mograine - the say spent (data 2)'),
(1606302,0,0,37,8,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Sir Zeliek - failed (8 = 2)'),
(1606302,0,1,37,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Sir Zeliek - no Horseman dead (15 = 0)'),
(1606302,0,2,71,0,0,0,0,88755,0,11,2,0,0,0,0,0,0,0,0,0,'Sir Zeliek - Highlord Mograine back, if dead'),
(1606302,0,3,71,0,0,0,0,88752,0,11,2,0,0,0,0,0,0,0,0,0,'Sir Zeliek - Thane Korth\'azz back, if dead'),
(1606302,0,4,71,0,0,0,0,88753,0,11,2,0,0,0,0,0,0,0,0,0,'Sir Zeliek - Lady Blaumeux back, if dead'),
(1606302,0,5,80,0,0,0,0,533002,0,14,0,0,0,0,0,0,0,0,0,230050,'Sir Zeliek - their door open'),
(1606302,0,6,39,5330102,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'Sir Zeliek - home: every spirit gone'),
(1606304,0,0,26,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,85,'Sir Zeliek - at the player seen'),
(1606305,0,0,39,5330039,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'Sir Zeliek - what comes later'),
(1606306,0,0,0,0,0,0,0,0,0,0,0,533377,0,0,0,0,0,0,0,0,'Sir Zeliek - a kill'),
(1606307,0,0,15,29061,0,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Sir Zeliek - Shield Wall'),
(1606307,0,1,115,1606308,30000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Sir Zeliek - the second wall allowed in 30 s'),
(1606308,0,0,114,3,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Sir Zeliek - the second wall allowed (data 3)'),
(1606309,0,0,15,29061,0,0,0,0,0,0,4,0,0,0,0,0,0,0,0,533295,'Sir Zeliek - Shield Wall'),
(1606310,0,0,114,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Sir Zeliek - the second wall not allowed (data 3)'),
(1606311,0,0,15,28835,0,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Sir Zeliek - his Mark'),
(1606311,0,1,29,8,0,0,0,0,0,0,0,0,0,0,0,-50,0,0,0,0,'Sir Zeliek - the threat on all halved'),
(1606312,0,0,15,28836,2,2,250,0,0,0,0,0,0,0,0,0,0,0,0,533781,'Sir Zeliek - 2 Marks: Mark damage of 250'),
(1606312,0,1,15,28836,2,2,1000,0,0,0,0,0,0,0,0,0,0,0,0,533782,'Sir Zeliek - 3 Marks: Mark damage of 1000'),
(1606312,0,2,15,28836,2,2,3000,0,0,0,0,0,0,0,0,0,0,0,0,533783,'Sir Zeliek - 4 Marks: Mark damage of 3000'),
(1606312,0,3,15,28836,2,4,1000,0,0,0,0,28835,0,0,0,0,0,0,0,533784,'Sir Zeliek - 5 Marks or more: Mark damage of 1000 for each'),
(1606313,0,0,68,5330385,2,16062,500,0,0,0,0,116,0,0,0,0,0,0,0,0,'The Horsemen - Highlord Mograine out of the fight'),
(1606313,0,1,68,5330385,2,16063,500,0,0,0,0,116,0,0,0,0,0,0,0,0,'The Horsemen - Sir Zeliek out of the fight'),
(1606313,0,2,68,5330385,2,16064,500,0,0,0,0,116,0,0,0,0,0,0,0,0,'The Horsemen - Thane Korth\'azz out of the fight'),
(1606313,0,3,68,5330385,2,16065,500,0,0,0,0,116,0,0,0,0,0,0,0,0,'The Horsemen - Lady Blaumeux out of the fight'),
(1606314,0,0,29,1,0,0,0,0,0,9,272,0,0,0,0,-100,0,0,0,533222,'Sir Zeliek - the pet\'s threat gone'),
(1606314,0,1,75,100,0,0,0,0,0,9,272,0,0,0,0,0,0,0,0,533222,'Sir Zeliek - 100 threat on the owner'),
(1606314,0,2,26,0,0,0,0,0,0,9,272,0,0,0,0,0,0,0,0,533222,'Sir Zeliek - at the owner'),
(1606315,0,0,15,25104,2,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,'Sir Zeliek - Summon Player on his victim'),
(1606316,0,0,68,5330036,2,16062,500,0,0,0,0,1100,0,0,0,0,0,0,0,0,'Sir Zeliek - Highlord Mograine at his victim, if alive and idle'),
(1606316,0,1,68,5330036,2,16064,500,0,0,0,0,1100,0,0,0,0,0,0,0,0,'Sir Zeliek - Thane Korth\'azz at his victim, if alive and idle'),
(1606316,0,2,68,5330036,2,16065,500,0,0,0,0,1100,0,0,0,0,0,0,0,0,'Sir Zeliek - Lady Blaumeux at his victim, if alive and idle'),
(1606317,0,0,15,28883,0,0,0,1,0,4,24,0,0,0,0,0,0,0,0,0,'Sir Zeliek - Holy Wrath'),
(1606317,0,1,0,0,0,0,0,0,0,0,0,533376,0,0,0,0,0,0,0,0,'Sir Zeliek - Holy Wrath'),
(1606402,0,0,37,8,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Thane Korth\'azz - failed (8 = 2)'),
(1606402,0,1,37,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Thane Korth\'azz - no Horseman dead (15 = 0)'),
(1606402,0,2,71,0,0,0,0,88755,0,11,2,0,0,0,0,0,0,0,0,0,'Thane Korth\'azz - Highlord Mograine back, if dead'),
(1606402,0,3,71,0,0,0,0,88754,0,11,2,0,0,0,0,0,0,0,0,0,'Thane Korth\'azz - Sir Zeliek back, if dead'),
(1606402,0,4,71,0,0,0,0,88753,0,11,2,0,0,0,0,0,0,0,0,0,'Thane Korth\'azz - Lady Blaumeux back, if dead'),
(1606402,0,5,80,0,0,0,0,533002,0,14,0,0,0,0,0,0,0,0,0,230050,'Thane Korth\'azz - their door open'),
(1606402,0,6,39,5330102,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'Thane Korth\'azz - home: every spirit gone'),
(1606404,0,0,26,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,85,'Thane Korth\'azz - at the player seen'),
(1606405,0,0,39,5330040,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'Thane Korth\'azz - what comes later'),
(1606406,0,0,0,0,0,0,0,0,0,0,0,533373,0,0,0,0,0,0,0,0,'Thane Korth\'azz - a kill'),
(1606407,0,0,15,29061,0,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Thane Korth\'azz - Shield Wall'),
(1606407,0,1,115,1606408,30000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Thane Korth\'azz - the second wall allowed in 30 s'),
(1606408,0,0,114,3,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Thane Korth\'azz - the second wall allowed (data 3)'),
(1606409,0,0,15,29061,0,0,0,0,0,0,4,0,0,0,0,0,0,0,0,533295,'Thane Korth\'azz - Shield Wall'),
(1606410,0,0,114,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Thane Korth\'azz - the second wall not allowed (data 3)'),
(1606411,0,0,15,28832,0,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Thane Korth\'azz - his Mark'),
(1606411,0,1,29,8,0,0,0,0,0,0,0,0,0,0,0,-50,0,0,0,0,'Thane Korth\'azz - the threat on all halved'),
(1606412,0,0,15,28836,2,2,250,0,0,0,0,0,0,0,0,0,0,0,0,533813,'Thane Korth\'azz - 2 Marks: Mark damage of 250'),
(1606412,0,1,15,28836,2,2,1000,0,0,0,0,0,0,0,0,0,0,0,0,533814,'Thane Korth\'azz - 3 Marks: Mark damage of 1000'),
(1606412,0,2,15,28836,2,2,3000,0,0,0,0,0,0,0,0,0,0,0,0,533815,'Thane Korth\'azz - 4 Marks: Mark damage of 3000'),
(1606412,0,3,15,28836,2,4,1000,0,0,0,0,28832,0,0,0,0,0,0,0,533816,'Thane Korth\'azz - 5 Marks or more: Mark damage of 1000 for each'),
(1606413,0,0,68,5330385,2,16062,500,0,0,0,0,116,0,0,0,0,0,0,0,0,'The Horsemen - Highlord Mograine out of the fight'),
(1606413,0,1,68,5330385,2,16063,500,0,0,0,0,116,0,0,0,0,0,0,0,0,'The Horsemen - Sir Zeliek out of the fight'),
(1606413,0,2,68,5330385,2,16064,500,0,0,0,0,116,0,0,0,0,0,0,0,0,'The Horsemen - Thane Korth\'azz out of the fight'),
(1606413,0,3,68,5330385,2,16065,500,0,0,0,0,116,0,0,0,0,0,0,0,0,'The Horsemen - Lady Blaumeux out of the fight'),
(1606414,0,0,29,1,0,0,0,0,0,9,272,0,0,0,0,-100,0,0,0,533222,'Thane Korth\'azz - the pet\'s threat gone'),
(1606414,0,1,75,100,0,0,0,0,0,9,272,0,0,0,0,0,0,0,0,533222,'Thane Korth\'azz - 100 threat on the owner'),
(1606414,0,2,26,0,0,0,0,0,0,9,272,0,0,0,0,0,0,0,0,533222,'Thane Korth\'azz - at the owner'),
(1606415,0,0,15,25104,2,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,'Thane Korth\'azz - Summon Player on his victim'),
(1606416,0,0,68,5330036,2,16062,500,0,0,0,0,1100,0,0,0,0,0,0,0,0,'Thane Korth\'azz - Highlord Mograine at his victim, if alive and idle'),
(1606416,0,1,68,5330036,2,16063,500,0,0,0,0,1100,0,0,0,0,0,0,0,0,'Thane Korth\'azz - Sir Zeliek at his victim, if alive and idle'),
(1606416,0,2,68,5330036,2,16065,500,0,0,0,0,1100,0,0,0,0,0,0,0,0,'Thane Korth\'azz - Lady Blaumeux at his victim, if alive and idle'),
(1606417,0,0,15,28884,0,0,0,3,0,4,24,0,0,0,0,0,0,0,0,0,'Thane Korth\'azz - Meteor'),
(1606417,0,1,0,0,0,0,0,0,0,0,0,533372,0,0,0,0,0,0,0,0,'Thane Korth\'azz - the meteor'),
(1606502,0,0,37,8,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Lady Blaumeux - failed (8 = 2)'),
(1606502,0,1,37,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Lady Blaumeux - no Horseman dead (15 = 0)'),
(1606502,0,2,71,0,0,0,0,88755,0,11,2,0,0,0,0,0,0,0,0,0,'Lady Blaumeux - Highlord Mograine back, if dead'),
(1606502,0,3,71,0,0,0,0,88754,0,11,2,0,0,0,0,0,0,0,0,0,'Lady Blaumeux - Sir Zeliek back, if dead'),
(1606502,0,4,71,0,0,0,0,88752,0,11,2,0,0,0,0,0,0,0,0,0,'Lady Blaumeux - Thane Korth\'azz back, if dead'),
(1606502,0,5,80,0,0,0,0,533002,0,14,0,0,0,0,0,0,0,0,0,230050,'Lady Blaumeux - their door open'),
(1606502,0,6,39,5330102,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'Lady Blaumeux - home: every spirit gone'),
(1606504,0,0,26,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,85,'Lady Blaumeux - at the player seen'),
(1606505,0,0,0,0,0,0,0,0,0,0,0,533360,0,0,0,0,0,0,0,0,'Lady Blaumeux - aggro'),
(1606506,0,0,0,0,0,0,0,0,0,0,0,533362,0,0,0,0,0,0,0,0,'Lady Blaumeux - a kill'),
(1606507,0,0,15,29061,0,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Lady Blaumeux - Shield Wall'),
(1606507,0,1,115,1606508,30000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Lady Blaumeux - the second wall allowed in 30 s'),
(1606508,0,0,114,3,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Lady Blaumeux - the second wall allowed (data 3)'),
(1606509,0,0,15,29061,0,0,0,0,0,0,4,0,0,0,0,0,0,0,0,533295,'Lady Blaumeux - Shield Wall');
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1606510,0,0,114,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Lady Blaumeux - the second wall not allowed (data 3)'),
(1606511,0,0,15,28833,0,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Lady Blaumeux - his Mark'),
(1606511,0,1,29,8,0,0,0,0,0,0,0,0,0,0,0,-50,0,0,0,0,'Lady Blaumeux - the threat on all halved'),
(1606512,0,0,15,28836,2,2,250,0,0,0,0,0,0,0,0,0,0,0,0,533845,'Lady Blaumeux - 2 Marks: Mark damage of 250'),
(1606512,0,1,15,28836,2,2,1000,0,0,0,0,0,0,0,0,0,0,0,0,533846,'Lady Blaumeux - 3 Marks: Mark damage of 1000'),
(1606512,0,2,15,28836,2,2,3000,0,0,0,0,0,0,0,0,0,0,0,0,533847,'Lady Blaumeux - 4 Marks: Mark damage of 3000'),
(1606512,0,3,15,28836,2,4,1000,0,0,0,0,28833,0,0,0,0,0,0,0,533848,'Lady Blaumeux - 5 Marks or more: Mark damage of 1000 for each'),
(1606513,0,0,68,5330385,2,16062,500,0,0,0,0,116,0,0,0,0,0,0,0,0,'The Horsemen - Highlord Mograine out of the fight'),
(1606513,0,1,68,5330385,2,16063,500,0,0,0,0,116,0,0,0,0,0,0,0,0,'The Horsemen - Sir Zeliek out of the fight'),
(1606513,0,2,68,5330385,2,16064,500,0,0,0,0,116,0,0,0,0,0,0,0,0,'The Horsemen - Thane Korth\'azz out of the fight'),
(1606513,0,3,68,5330385,2,16065,500,0,0,0,0,116,0,0,0,0,0,0,0,0,'The Horsemen - Lady Blaumeux out of the fight'),
(1606514,0,0,29,1,0,0,0,0,0,9,272,0,0,0,0,-100,0,0,0,533222,'Lady Blaumeux - the pet\'s threat gone'),
(1606514,0,1,75,100,0,0,0,0,0,9,272,0,0,0,0,0,0,0,0,533222,'Lady Blaumeux - 100 threat on the owner'),
(1606514,0,2,26,0,0,0,0,0,0,9,272,0,0,0,0,0,0,0,0,533222,'Lady Blaumeux - at the owner'),
(1606515,0,0,15,25104,2,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,'Lady Blaumeux - Summon Player on his victim'),
(1606516,0,0,68,5330036,2,16062,500,0,0,0,0,1100,0,0,0,0,0,0,0,0,'Lady Blaumeux - Highlord Mograine at his victim, if alive and idle'),
(1606516,0,1,68,5330036,2,16063,500,0,0,0,0,1100,0,0,0,0,0,0,0,0,'Lady Blaumeux - Sir Zeliek at his victim, if alive and idle'),
(1606516,0,2,68,5330036,2,16064,500,0,0,0,0,1100,0,0,0,0,0,0,0,0,'Lady Blaumeux - Thane Korth\'azz at his victim, if alive and idle'),
(1606517,0,0,107,0,0,0,0,3,0,4,24,0,0,0,0,0,0,0,0,0,'Lady Blaumeux - a random player in sight'),
(1606517,0,1,114,0,1,3,0,0,0,131,16,0,0,0,0,0,0,0,0,0,'Lady Blaumeux - his x into data 0'),
(1606517,0,2,114,1,2,3,0,0,0,131,16,0,0,0,0,0,0,0,0,0,'Lady Blaumeux - his y into data 1'),
(1606517,0,3,114,2,3,3,0,0,0,131,16,0,0,0,0,0,0,0,0,0,'Lady Blaumeux - his z into data 2'),
(1606517,0,4,114,2,20,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Lady Blaumeux - 0.2 yd up (data 2)'),
(1606517,0,5,114,2,24135,0,0,0,0,0,4,0,0,0,0,0,0,0,0,533876,'Lady Blaumeux - never below z 241.35 (data 2)'),
(1606517,0,6,10,15904,2000,0,0,0,0,0,0,917504,0,-1,3,0,0,0,0,0,'Lady Blaumeux - the fake void zone, 2 s'),
(1606517,0,7,0,0,0,0,0,0,0,0,0,533361,0,0,0,0,0,0,0,0,'Lady Blaumeux - the void zone'),
(1606517,0,8,39,5330041,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'Lady Blaumeux - what comes later'),
(1613713,0,0,68,5330322,2,16060,400,0,0,0,4,0,0,0,0,0,0,0,0,0,'Gothik anchor - Gothik summons at the anchor'),
(1613716,0,0,68,5330324,2,16060,400,0,0,0,4,0,0,0,0,0,0,0,0,0,'Gothik anchor - Gothik summons at the anchor'),
(1613719,0,0,68,5330326,2,16060,400,0,0,0,4,0,0,0,0,0,0,0,0,0,'Gothik anchor - Gothik summons at the anchor'),
(1616411,0,0,15,18950,2,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Shade of Naxxramas - Detect Invisibility'),
(1616412,0,0,10,16420,60000,0,0,0,0,0,0,262144,0,-1,3,0,0,0,0,0,'Shade of Naxxramas - a Portal of Shadows'),
(1616413,0,0,15,28599,0,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Shade of Naxxramas - Shadow Bolt Volley'),
(1616414,0,0,18,0,0,0,0,16420,30,10,18,0,0,0,0,0,0,0,0,0,'Shade of Naxxramas - its portal gone'),
(1616415,0,0,18,0,0,0,0,16420,30,10,18,0,0,0,0,0,0,0,0,0,'Shade of Naxxramas - its portal gone'),
(1616811,0,0,15,18950,2,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Stoneskin Gargoyle - Detect Invisibility'),
(1616811,0,1,15,29153,2,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Stoneskin Gargoyle - Stoneform'),
(1616812,0,0,15,29153,2,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Stoneskin Gargoyle - Stoneform'),
(1616813,0,0,14,29153,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Stoneskin Gargoyle - Stoneform off'),
(1616814,0,0,15,28995,32,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Stoneskin Gargoyle - Stoneskin'),
(1616814,0,1,0,2,0,0,0,0,0,0,0,10755,0,0,0,0,0,0,0,0,'Stoneskin Gargoyle - "emits a strange noise"'),
(1616815,0,0,15,29325,0,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Stoneskin Gargoyle - Acid Volley'),
(1621801,0,0,39,5330330,0,0,0,15929,400,10,16,100,0,0,0,0,0,0,0,531082,'Tesla Coil - Stalagg\'s link checked'),
(1621801,0,1,39,5330333,0,0,0,15930,400,10,16,100,0,0,0,0,0,0,0,531083,'Tesla Coil - Feugen\'s link checked'),
(1621802,0,0,39,5330330,0,0,0,15929,400,10,16,100,0,0,0,0,0,0,0,531082,'Tesla Coil - Stalagg\'s link checked'),
(1621802,0,1,39,5330333,0,0,0,15930,400,10,16,100,0,0,0,0,0,0,0,531083,'Tesla Coil - Feugen\'s link checked'),
(1623602,0,0,26,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,85,'Eye Stalk - at the player seen'),
(1623603,0,0,15,29407,0,0,0,0,0,1,8,0,0,0,0,0,0,0,0,309659,'Eye Stalk - Mind Flay'),
(1623604,0,0,42,1,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,309659,'Eye Stalk - melee'),
(1623604,0,1,42,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,533416,'Eye Stalk - no melee'),
(1623605,0,0,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Eye Stalk - gone'),
(1623606,0,0,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Eye Stalk - gone'),
(1624311,0,0,39,5330013,5330014,0,0,0,0,0,0,50,50,0,0,0,0,0,0,0,'Plague Slime - a colour'),
(1624312,0,0,39,5330013,5330014,0,0,0,0,0,0,50,50,0,0,0,0,0,0,0,'Plague Slime - a colour'),
(1624313,0,0,39,5330013,5330014,0,0,0,0,0,0,50,50,0,0,0,0,0,0,0,'Plague Slime - another colour'),
(1624314,0,0,50,0,0,0,0,0,0,0,0,0,0,0,0,10,0,0,0,0,'Plague Slime - help within 10 yd'),
(1636011,0,0,15,29307,2,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Zombie Chow - Infected Wound'),
(1636011,0,1,43,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Zombie Chow - chasing again'),
(1636011,0,2,42,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Zombie Chow - melee again'),
(1636012,0,0,43,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Zombie Chow - no chase'),
(1636012,0,1,42,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Zombie Chow - no melee'),
(1636012,0,2,20,15,0,0,0,15932,200,10,0,0,0,0,0,5,0,0,0,0,'Zombie Chow - following Gluth'),
(1636012,0,3,15,28375,2,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Zombie Chow - Decimate, on itself'),
(1636012,0,4,94,5,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Zombie Chow - Decimate leaves it at 5 % of its health'),
(1637501,0,0,68,5330407,258,16375,100,0,0,0,0,117,0,0,0,0,0,0,0,0,'Sewage Slime - every other one within 100 yd not in combat casts 28033 on itself'),
(1640011,0,0,59,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Toxic Tunnel - passive'),
(1640012,0,0,15,28370,34,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Toxic Tunnel - Toxic Gas, if it is gone'),
(1640013,0,0,15,28370,34,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Toxic Tunnel - Toxic Gas, if it is gone'),
(1640014,0,0,39,5330015,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'Toxic Tunnel - what comes later'),
(1642711,0,0,94,2000,6,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Icy Skeleton - 2000 hit points'),
(1642712,0,0,15,28458,34,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Icy Skeleton - aura 28458'),
(1642713,0,0,75,300,0,0,0,0,0,1,16,0,0,0,0,0,0,0,0,0,'Icy Skeleton - 300 threat on its puller'),
(1642714,0,0,26,0,0,0,0,0,71,136,16,0,0,0,0,0,0,0,0,531107,'Icy Skeleton - at the nearest of its list in melee reach'),
(1642811,0,0,94,90000,6,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Unstoppable Abomination - 90000 hit points'),
(1642813,0,0,75,300,0,0,0,0,0,1,16,0,0,0,0,0,0,0,0,0,'Unstoppable Abomination - 300 threat on its puller'),
(1642911,0,0,94,70000,6,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Soul Weaver - 70000 hit points'),
(1642912,0,0,15,28460,34,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Soul Weaver - aura 28460'),
(1642913,0,0,75,300,0,0,0,0,0,1,16,0,0,0,0,0,0,0,0,0,'Soul Weaver - 300 threat on its puller'),
(1642914,0,0,26,0,0,0,0,0,71,136,16,0,0,0,0,0,0,0,0,533993,'Soul Weaver - at the nearest of its list in melee reach'),
(1644613,0,0,14,29153,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Plagued Gargoyle - Stoneform off'),
(1644614,0,0,15,28995,32,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Plagued Gargoyle - Stoneskin'),
(1644614,0,1,0,2,0,0,0,0,0,0,0,10755,0,0,0,0,0,0,0,0,'Plagued Gargoyle - "emits a strange noise"'),
(1644615,0,0,15,29325,0,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Plagued Gargoyle - Acid Volley'),
(1644911,0,0,15,18950,2,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Spirit of Naxxramas - Detect Invisibility'),
(1644912,0,0,10,16420,60000,0,0,0,0,0,0,262144,0,-1,3,0,0,0,0,0,'Spirit of Naxxramas - a Portal of Shadows'),
(1644913,0,0,15,28599,0,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Spirit of Naxxramas - Shadow Bolt Volley'),
(1644914,0,0,18,0,0,0,0,16420,30,10,18,0,0,0,0,0,0,0,0,0,'Spirit of Naxxramas - its portal gone'),
(1644915,0,0,18,0,0,0,0,16420,30,10,18,0,0,0,0,0,0,0,0,0,'Spirit of Naxxramas - its portal gone'),
(1647413,0,0,39,5330358,0,0,0,0,0,132,16,100,0,0,0,0,0,0,0,0,'Blizzard - a place to walk to'),
(1647413,0,1,115,1647412,8000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Blizzard - the next place in 8 s'),
(1647414,0,0,15,28534,34,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Blizzard - the aura'),
(1657301,0,0,68,5330001,2,15956,200,0,0,0,0,0,0,0,0,0,0,0,0,0,'Crypt Guard - Anub\'Rekhan at its attacker'),
(1657302,0,0,15,28747,0,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Crypt Guard - Enrage'),
(1657302,0,1,0,2,0,0,0,0,0,0,0,7798,0,0,0,0,0,0,0,0,'Crypt Guard - its enrage emote'),
(1657303,0,0,15,28991,0,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Crypt Guard - Web'),
(1657303,0,1,29,8,0,0,0,0,0,0,0,0,0,0,0,-100,0,0,0,0,'Crypt Guard - every threat wiped'),
(1657304,0,0,15,26350,0,0,0,0,0,1,8,0,0,0,0,0,0,0,0,0,'Crypt Guard - Cleave'),
(1657305,0,0,15,28969,0,0,0,0,0,1,8,0,0,0,0,0,0,0,0,0,'Crypt Guard - Acid Spit'),
(1677501,0,1,42,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Spirit of Mograine - no melee'),
(1677501,0,2,74,17507,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Spirit of Mograine - rooted'),
(1677501,0,3,115,1677511,1000,0,12000,0,0,0,0,0,0,0,0,0,0,0,0,0,'Spirit of Mograine - the first Mark of Mograine in 1-12 s'),
(1677511,0,0,15,28834,0,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Spirit of Mograine - Mark of Mograine'),
(1677511,0,1,29,8,0,0,0,0,0,0,0,0,0,0,0,-50,0,0,0,0,'Spirit of Mograine - the threat on it halved'),
(1677512,0,0,15,28836,2,2,250,0,0,0,0,0,0,0,0,0,0,0,0,533748,'Spirit of Mograine - 2 Marks: Mark damage of 250'),
(1677512,0,1,15,28836,2,2,1000,0,0,0,0,0,0,0,0,0,0,0,0,533749,'Spirit of Mograine - 3 Marks: Mark damage of 1000'),
(1677512,0,2,15,28836,2,2,3000,0,0,0,0,0,0,0,0,0,0,0,0,533750,'Spirit of Mograine - 4 Marks: Mark damage of 3000'),
(1677512,0,3,15,28836,2,4,1000,0,0,0,0,28834,0,0,0,0,0,0,0,533751,'Spirit of Mograine - 5 Marks or more: Mark damage of 1000 for each'),
(1677601,0,1,42,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Spirit of Blaumeux - no melee'),
(1677601,0,2,74,17507,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Spirit of Blaumeux - rooted'),
(1677601,0,3,115,1677611,1000,0,12000,0,0,0,0,0,0,0,0,0,0,0,0,0,'Spirit of Blaumeux - the first Mark of Blaumeux in 1-12 s'),
(1677611,0,0,15,28833,0,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Spirit of Blaumeux - Mark of Blaumeux'),
(1677611,0,1,29,8,0,0,0,0,0,0,0,0,0,0,0,-50,0,0,0,0,'Spirit of Blaumeux - the threat on it halved'),
(1677612,0,0,15,28836,2,2,250,0,0,0,0,0,0,0,0,0,0,0,0,533845,'Spirit of Blaumeux - 2 Marks: Mark damage of 250'),
(1677612,0,1,15,28836,2,2,1000,0,0,0,0,0,0,0,0,0,0,0,0,533846,'Spirit of Blaumeux - 3 Marks: Mark damage of 1000'),
(1677612,0,2,15,28836,2,2,3000,0,0,0,0,0,0,0,0,0,0,0,0,533847,'Spirit of Blaumeux - 4 Marks: Mark damage of 3000'),
(1677612,0,3,15,28836,2,4,1000,0,0,0,0,28833,0,0,0,0,0,0,0,533848,'Spirit of Blaumeux - 5 Marks or more: Mark damage of 1000 for each'),
(1677701,0,1,42,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Spirit of Zeliek - no melee'),
(1677701,0,2,74,17507,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Spirit of Zeliek - rooted'),
(1677701,0,3,115,1677711,1000,0,12000,0,0,0,0,0,0,0,0,0,0,0,0,0,'Spirit of Zeliek - the first Mark of Zeliek in 1-12 s'),
(1677711,0,0,15,28835,0,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Spirit of Zeliek - Mark of Zeliek'),
(1677711,0,1,29,8,0,0,0,0,0,0,0,0,0,0,0,-50,0,0,0,0,'Spirit of Zeliek - the threat on it halved'),
(1677712,0,0,15,28836,2,2,250,0,0,0,0,0,0,0,0,0,0,0,0,533781,'Spirit of Zeliek - 2 Marks: Mark damage of 250'),
(1677712,0,1,15,28836,2,2,1000,0,0,0,0,0,0,0,0,0,0,0,0,533782,'Spirit of Zeliek - 3 Marks: Mark damage of 1000'),
(1677712,0,2,15,28836,2,2,3000,0,0,0,0,0,0,0,0,0,0,0,0,533783,'Spirit of Zeliek - 4 Marks: Mark damage of 3000'),
(1677712,0,3,15,28836,2,4,1000,0,0,0,0,28835,0,0,0,0,0,0,0,533784,'Spirit of Zeliek - 5 Marks or more: Mark damage of 1000 for each'),
(1677801,0,1,42,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Spirit of Korth\'azz - no melee'),
(1677801,0,2,74,17507,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Spirit of Korth\'azz - rooted'),
(1677801,0,3,115,1677811,1000,0,12000,0,0,0,0,0,0,0,0,0,0,0,0,0,'Spirit of Korth\'azz - the first Mark of Korth\'azz in 1-12 s'),
(1677811,0,0,15,28832,0,0,0,0,0,0,12,0,0,0,0,0,0,0,0,0,'Spirit of Korth\'azz - Mark of Korth\'azz'),
(1677811,0,1,29,8,0,0,0,0,0,0,0,0,0,0,0,-50,0,0,0,0,'Spirit of Korth\'azz - the threat on it halved'),
(1677812,0,0,15,28836,2,2,250,0,0,0,0,0,0,0,0,0,0,0,0,533813,'Spirit of Korth\'azz - 2 Marks: Mark damage of 250'),
(1677812,0,1,15,28836,2,2,1000,0,0,0,0,0,0,0,0,0,0,0,0,533814,'Spirit of Korth\'azz - 3 Marks: Mark damage of 1000'),
(1677812,0,2,15,28836,2,2,3000,0,0,0,0,0,0,0,0,0,0,0,0,533815,'Spirit of Korth\'azz - 4 Marks: Mark damage of 3000'),
(1677812,0,3,15,28836,2,4,1000,0,0,0,0,28832,0,0,0,0,0,0,0,533816,'Spirit of Korth\'azz - 5 Marks or more: Mark damage of 1000 for each'),
(1678311,0,0,39,5330013,5330014,0,0,0,0,0,0,50,50,0,0,0,0,0,0,0,'Plague Slime - a colour'),
(1678312,0,0,39,5330013,5330014,0,0,0,0,0,0,50,50,0,0,0,0,0,0,0,'Plague Slime - a colour'),
(1678313,0,0,39,5330013,5330014,0,0,0,0,0,0,50,50,0,0,0,0,0,0,0,'Plague Slime - another colour'),
(1678314,0,0,50,0,0,0,0,0,0,0,0,0,0,0,0,10,0,0,0,0,'Plague Slime - help within 10 yd'),
(1678411,0,0,39,5330013,5330014,0,0,0,0,0,0,50,50,0,0,0,0,0,0,0,'Plague Slime - a colour'),
(1678412,0,0,39,5330013,5330014,0,0,0,0,0,0,50,50,0,0,0,0,0,0,0,'Plague Slime - a colour'),
(1678413,0,0,39,5330013,5330014,0,0,0,0,0,0,50,50,0,0,0,0,0,0,0,'Plague Slime - another colour'),
(1678414,0,0,50,0,0,0,0,0,0,0,0,0,0,0,0,10,0,0,0,0,'Plague Slime - help within 10 yd'),
(1678511,0,0,39,5330013,5330014,0,0,0,0,0,0,50,50,0,0,0,0,0,0,0,'Plague Slime - a colour'),
(1678512,0,0,39,5330013,5330014,0,0,0,0,0,0,50,50,0,0,0,0,0,0,0,'Plague Slime - a colour'),
(1678513,0,0,39,5330013,5330014,0,0,0,0,0,0,50,50,0,0,0,0,0,0,0,'Plague Slime - another colour'),
(1678514,0,0,50,0,0,0,0,0,0,0,0,0,0,0,0,10,0,0,0,0,'Plague Slime - help within 10 yd'),
(1680311,0,0,2,148,333,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Understudy - ready'),
(1680311,0,1,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Understudy - swings (data 0)'),
(1680312,0,0,2,148,333,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Understudy - ready'),
(1680312,0,1,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Understudy - swings (data 0)'),
(1680313,0,0,114,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Understudy - no swings (data 0)'),
(1680313,0,1,50,0,0,0,0,0,0,0,0,0,0,0,0,30,0,0,0,0,'Understudy - help within 30 yd'),
(1680314,0,0,1,36,0,0,0,0,0,0,4,0,0,0,0,0,0,0,0,229525,'Understudy - swings'),
(5330381,0,0,74,28470,0,0,0,0,0,0,20,0,0,0,0,0,0,0,0,0,'Guardian of Icecrown - Blood Tap'),
(5339901,0,0,114,0,0,0,0,0,0,0,20,0,0,0,0,0,0,0,0,0,'Guardian of Icecrown - none counted yet'),
(5339901,0,1,68,5330382,2,16441,130,0,0,0,20,533736,0,0,0,0,0,0,0,0,'Guardian of Icecrown - each shackled one within 130 yd counted on this one'),
(5339901,0,2,39,5330384,0,0,0,0,0,0,20,100,0,0,0,0,0,0,0,0,'Guardian of Icecrown - more than three: all dispelled'),
(5339902,0,0,18,0,0,0,0,0,0,0,20,0,0,0,0,0,0,0,0,0,'Guardian of Icecrown - gone'),
(5339903,0,0,26,0,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Guardian of Icecrown - at the player seen');
UPDATE `creature_template` SET `ai_name` = 'EventAI' WHERE `entry` = 15928;
UPDATE `creature_template` SET `ai_name` = 'EventAI' WHERE `entry` = 15929;
UPDATE `creature_template` SET `ai_name` = 'EventAI' WHERE `entry` = 15930;
UPDATE `creature_template` SET `ai_name` = 'EventAI' WHERE `entry` = 15931;
UPDATE `creature_template` SET `ai_name` = 'EventAI' WHERE `entry` = 15932;
UPDATE `creature_template` SET `ai_name` = 'EventAI' WHERE `entry` = 15936;
UPDATE `creature_template` SET `ai_name` = 'EventAI' WHERE `entry` = 15952;
UPDATE `creature_template` SET `ai_name` = 'EventAI', `detection_range` = 30 WHERE `entry` = 15953;
UPDATE `creature_template` SET `ai_name` = 'EventAI' WHERE `entry` = 15954;
UPDATE `creature_template` SET `ai_name` = 'EventAI' WHERE `entry` = 15956;
UPDATE `creature_template` SET `ai_name` = 'EventAI' WHERE `entry` = 15989;
UPDATE `creature_template` SET `ai_name` = 'EventAI' WHERE `entry` = 15990;
UPDATE `creature_template` SET `ai_name` = 'EventAI' WHERE `entry` = 16011;
UPDATE `creature_template` SET `ai_name` = 'EventAI' WHERE `entry` = 16028;
UPDATE `creature_template` SET `ai_name` = 'EventAI', `call_for_help_range` = 0, `detection_range` = 1.5, `leash_range` = 40 WHERE `entry` = 16056;
UPDATE `creature_template` SET `ai_name` = 'EventAI', `call_for_help_range` = 0, `detection_range` = 1.5, `leash_range` = 40 WHERE `entry` = 16057;
UPDATE `creature_template` SET `ai_name` = 'EventAI' WHERE `entry` = 16060;
UPDATE `creature_template` SET `ai_name` = 'EventAI' WHERE `entry` = 16061;
UPDATE `creature_template` SET `ai_name` = 'EventAI' WHERE `entry` = 16062;
UPDATE `creature_template` SET `ai_name` = 'EventAI' WHERE `entry` = 16063;
UPDATE `creature_template` SET `ai_name` = 'EventAI' WHERE `entry` = 16064;
UPDATE `creature_template` SET `ai_name` = 'EventAI' WHERE `entry` = 16065;
UPDATE `creature_template` SET `ai_name` = 'EventAI' WHERE `entry` = 16129;
UPDATE `creature_template` SET `ai_name` = 'EventAI' WHERE `entry` = 16137;
UPDATE `creature_template` SET `ai_name` = 'EventAI' WHERE `entry` = 16156;
UPDATE `creature_template` SET `ai_name` = 'EventAI' WHERE `entry` = 16164;
UPDATE `creature_template` SET `ai_name` = 'EventAI' WHERE `entry` = 16168;
UPDATE `creature_template` SET `ai_name` = 'EventAI' WHERE `entry` = 16218;
UPDATE `creature_template` SET `ai_name` = 'EventAI' WHERE `entry` = 16236;
UPDATE `creature_template` SET `ai_name` = 'EventAI' WHERE `entry` = 16243;
UPDATE `creature_template` SET `ai_name` = 'EventAI' WHERE `entry` = 16400;
UPDATE `creature_template` SET `ai_name` = 'EventAI', `call_for_help_range` = 0, `detection_range` = 30 WHERE `entry` = 16427;
UPDATE `creature_template` SET `ai_name` = 'EventAI', `call_for_help_range` = 0, `detection_range` = 30 WHERE `entry` = 16428;
UPDATE `creature_template` SET `ai_name` = 'EventAI', `call_for_help_range` = 0, `detection_range` = 30 WHERE `entry` = 16429;
UPDATE `creature_template` SET `ai_name` = 'EventAI' WHERE `entry` = 16446;
UPDATE `creature_template` SET `ai_name` = 'EventAI' WHERE `entry` = 16449;
UPDATE `creature_template` SET `ai_name` = 'EventAI' WHERE `entry` = 16474;
UPDATE `creature_template` SET `ai_name` = 'EventAI' WHERE `entry` = 16486;
UPDATE `creature_template` SET `ai_name` = 'EventAI' WHERE `entry` = 16573;
UPDATE `creature_template` SET `ai_name` = 'EventAI' WHERE `entry` = 16783;
UPDATE `creature_template` SET `ai_name` = 'EventAI' WHERE `entry` = 16784;
UPDATE `creature_template` SET `ai_name` = 'EventAI' WHERE `entry` = 16785;
UPDATE `creature_template` SET `ai_name` = 'EventAI' WHERE `entry` = 16803;
UPDATE `creature_template` SET `ai_name` = 'EventAI' WHERE `entry` = 533004;
REPLACE INTO `mcm_drop_legacy_script` (`script_name`,`comment`) VALUES
('mob_guardian_icecrownAI','upstream Blood Tap every 15 s; TW 18 s, rows 5330381/5330384');
DELETE FROM `creature_ai_events` WHERE `id`='1615601';
DELETE FROM `creature_ai_events` WHERE `id`='1616401';
DELETE FROM `creature_ai_events` WHERE `id`='1616801';
DELETE FROM `creature_ai_events` WHERE `id`='1616802';
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1644112','16441','0','8','0','100','1','9484','127','0','0','1644112','0','0','Guardian of Icecrown - hit by Shackle Undead (9484): the shackled counted');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1644113','16441','0','8','0','100','1','9485','127','0','0','1644113','0','0','Guardian of Icecrown - hit by Shackle Undead (9485): the shackled counted');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1644114','16441','0','8','0','100','1','10955','127','0','0','1644114','0','0','Guardian of Icecrown - hit by Shackle Undead (10955): the shackled counted');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1644116','16441','0','21','0','100','0','0','0','0','0','1644116','0','0','Guardian of Icecrown - home: gone');
DELETE FROM `creature_ai_events` WHERE `id`='1644601';
DELETE FROM `creature_ai_events` WHERE `id`='1644602';
DELETE FROM `creature_ai_events` WHERE `id`='1647401';
UPDATE `creature_ai_events` SET `event_flags`='8' WHERE `id`='1602812';
DELETE FROM `creature_ai_scripts` WHERE `id`='1615601';
DELETE FROM `creature_ai_scripts` WHERE `id`='1616401';
DELETE FROM `creature_ai_scripts` WHERE `id`='1616801';
DELETE FROM `creature_ai_scripts` WHERE `id`='1616802';
DELETE FROM `creature_ai_scripts` WHERE `id`='1644111';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1644111','0','0','74','28470','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Guardian of Icecrown - Blood Tap');
DELETE FROM `creature_ai_scripts` WHERE `id`='1644112';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1644112','0','0','114','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Guardian of Icecrown - none counted yet'),
('1644112','0','1','68','5330382','2','16441','130','0','0','0','4','533736','0','0','0','0','0','0','0','0','Guardian of Icecrown - each shackled one within 130 yd counted on this one'),
('1644112','0','2','39','5330384','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','0','Guardian of Icecrown - more than three: all dispelled');
DELETE FROM `creature_ai_scripts` WHERE `id`='1644113';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1644113','0','0','114','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Guardian of Icecrown - none counted yet'),
('1644113','0','1','68','5330382','2','16441','130','0','0','0','4','533736','0','0','0','0','0','0','0','0','Guardian of Icecrown - each shackled one within 130 yd counted on this one'),
('1644113','0','2','39','5330384','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','0','Guardian of Icecrown - more than three: all dispelled');
DELETE FROM `creature_ai_scripts` WHERE `id`='1644114';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1644114','0','0','114','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Guardian of Icecrown - none counted yet'),
('1644114','0','1','68','5330382','2','16441','130','0','0','0','4','533736','0','0','0','0','0','0','0','0','Guardian of Icecrown - each shackled one within 130 yd counted on this one'),
('1644114','0','2','39','5330384','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','0','Guardian of Icecrown - more than three: all dispelled');
DELETE FROM `creature_ai_scripts` WHERE `id`='1644115';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1644115','0','0','68','5330381','2','16441','130','0','0','0','0','0','0','0','0','0','0','0','0','0','Guardian of Icecrown - Blood Tap on the Guardians');
DELETE FROM `creature_ai_scripts` WHERE `id`='1644116';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1644116','0','0','18','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Guardian of Icecrown - gone');
DELETE FROM `creature_ai_scripts` WHERE `id`='1644601';
DELETE FROM `creature_ai_scripts` WHERE `id`='1644602';
DELETE FROM `creature_ai_scripts` WHERE `id`='1647401';
DELETE FROM `creature_ai_scripts` WHERE `id`='1602812';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1602812','0','0','15','28131','0','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','Patchwerk - Enrage'),
('1602812','0','1','0','2','0','0','0','0','0','0','0','533385','0','0','0','0','0','0','0','0','Patchwerk - Enrage: his emote');
DELETE FROM `creature_ai_scripts` WHERE `id`='1677501';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1677501','0','0','43','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Spirit of Mograine - Disable Combat Movement'),
('1677501','0','0','49','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Spirit of Mograine - Combat Pulse'),
('1677501','0','1','42','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Spirit of Mograine - no melee (trt A30)'),
('1677501','0','2','74','17507','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Spirit of Mograine - rooted (trt A30)'),
('1677501','0','3','115','1677511','1000','0','12000','0','0','0','0','0','0','0','0','0','0','0','0','0','Spirit of Mograine - the first Mark of Mograine in 1-12 s (trt A30)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1677601';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1677601','0','0','43','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Spirit of Blaumeux - Disable Combat Movement'),
('1677601','0','0','49','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Spirit of Blaumeux - Combat Pulse'),
('1677601','0','1','42','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Spirit of Blaumeux - no melee (trt A30)'),
('1677601','0','2','74','17507','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Spirit of Blaumeux - rooted (trt A30)'),
('1677601','0','3','115','1677611','1000','0','12000','0','0','0','0','0','0','0','0','0','0','0','0','0','Spirit of Blaumeux - the first Mark of Blaumeux in 1-12 s (trt A30)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1677701';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1677701','0','0','43','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Spirit of Zeliek - Disable Combat Movement'),
('1677701','0','0','49','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Spirit of Zeliek - Combat Pulse'),
('1677701','0','1','42','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Spirit of Zeliek - no melee (trt A30)'),
('1677701','0','2','74','17507','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Spirit of Zeliek - rooted (trt A30)'),
('1677701','0','3','115','1677711','1000','0','12000','0','0','0','0','0','0','0','0','0','0','0','0','0','Spirit of Zeliek - the first Mark of Zeliek in 1-12 s (trt A30)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1677801';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1677801','0','0','43','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Spirit of Korth azz - Disable Combat Movement'),
('1677801','0','0','49','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Spirit of Korth azz - Combat Pulse'),
('1677801','0','1','42','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Spirit of Korth\'azz - no melee (trt A30)'),
('1677801','0','2','74','17507','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Spirit of Korth\'azz - rooted (trt A30)'),
('1677801','0','3','115','1677811','1000','0','12000','0','0','0','0','0','0','0','0','0','0','0','0','0','Spirit of Korth\'azz - the first Mark of Korth\'azz in 1-12 s (trt A30)');
UPDATE `creature_onkill_reputation` SET `RewOnKillRepValue1`='0' WHERE `creature_id`='15929' AND `patch`='0';
UPDATE `creature_onkill_reputation` SET `RewOnKillRepValue1`='0' WHERE `creature_id`='15930' AND `patch`='0';
UPDATE `creature_template` SET `gossip_menu_id`='1636500' WHERE `entry`='16365' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='16441' AND `patch`='0';
UPDATE `creature_template` SET `spell_list_id`='0' WHERE `entry`='16775' AND `patch`='0';
UPDATE `creature_template` SET `spell_list_id`='0' WHERE `entry`='16776' AND `patch`='0';
UPDATE `creature_template` SET `spell_list_id`='0' WHERE `entry`='16777' AND `patch`='0';
UPDATE `creature_template` SET `spell_list_id`='0' WHERE `entry`='16778' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='NullAI' WHERE `entry`='533003' AND `patch`='0';
UPDATE `creature_template` SET `unit_flags_residual`='2' WHERE `entry`='15989' AND `patch`='0';
DELETE FROM `gameobject_scripts` WHERE `id`='533008';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('533008','0','0','39','5330002','5330003','0','0','0','0','0','16','40','60','0','0','0','0','0','0','230000','Anub\'Rekhan\'s door - used: one of his five lines'),
('533008','0','1','4','9','16','1','0','0','0','0','18','0','0','0','0','0','0','0','0','230000','Anub\'Rekhan\'s door - not usable again');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('533002','0','230050','-1','0','2','0','0','The Horsemen door: unlocked once Gothik is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('533003','0','48002','0','0','0','0','0','Gluth\'s exit: open once he is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('533004','0','48002','-1','0','2','0','0','The Thaddius door: unlocked once Gluth is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('533005','0','229243','0','0','0','0','0','Patchwerk\'s exit: open once he is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('533006','0','230040','0','0','0','0','0','Gothik\'s entry: open once Razuvious is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('533007','0','230050','0','0','0','0','0','Gothik\'s exit: open once he is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('533012','0','532000','-1','0','2','0','0','Anub\'Rekhan\'s gate: unlocked once he is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('533017','0','532003','0','0','0','0','0','Noth\'s exit: open once he is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('533018','0','230063','0','0','0','0','0','Heigan\'s entry: open unless he is in progress');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('533020','0','532001','0','0','0','0','0','Maexxna\'s outer web: open once Faerlina is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('533021','0','469110','0','0','0','0','0','The Four Horsemen\'s wing ramp: open once he is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('533022','0','33004','0','0','0','0','0','Loatheb\'s wing ramp: open once he is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('533023','0','3704','0','0','0','0','0','Maexxna\'s wing ramp: open once he is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('533024','0','533112','0','0','0','0','0','Thaddius\'s wing ramp: open once he is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('533025','0','533128','1','0','0','0','0','The waterfall door: shut until Sapphiron is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('533026','0','533128','1','0','0','0','0','Kel\'Thuzad\'s door: shut until Sapphiron is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('533027','0','533134','0','0','0','0','0','The hub portal: open once the wings are cleared');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('533028','0','469110','0','0','0','0','0','The Four Horsemen\'s wing eye: open once he is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('533029','0','33004','0','0','0','0','0','Loatheb\'s wing eye: open once he is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('533030','0','533112','0','0','0','0','0','Thaddius\'s wing eye: open once he is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('533031','0','3704','0','0','0','0','0','Maexxna\'s wing eye: open once he is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('533035','0','230064','1','0','0','0','0','Loatheb\'s door: shut until Heigan is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('533038','0','48008','-1','0','0','1','0','Sapphiron\'s skeleton: gone once he is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('533045','0','533112','1','0','0','0','0','Feugen\'s coil: ready once Thaddius is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('533046','0','533112','1','0','0','0','0','Stalagg\'s coil: ready once Thaddius is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('533047','0','230064','1','0','0','0','0','Heigan\'s old exit: shut until he is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('533124','0','3704','0','0','16','0','0','Maexxna\'s wing portal: open and usable once he is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('533125','0','533112','0','0','16','0','0','Thaddius\'s wing portal: open and usable once he is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('533126','0','33004','0','0','16','0','0','Loatheb\'s wing portal: open and usable once he is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('533127','0','469110','0','0','16','0','0','The Four Horsemen\'s wing portal: open and usable once he is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('533202','0','532001','-1','0','18','0','0','Faerlina\'s door: unlocked once she is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('533202','1','349003','-1','16','0','0','0','Faerlina\'s door: not usable until she is done');
DELETE FROM `generic_scripts` WHERE `id`='5330347';
REPLACE INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5330347','0','0','3','0','0','0','2','0','0','0','16','0','0','0','0','3129.6298828125','-3157.652099609375','293.32000732421875','4.7389302253723145','0','Living Poison 1 - walks the tunnel');
REPLACE INTO `gossip_menu` (`entry`,`text_id`,`script_id`,`condition_id`) VALUES
('1636500','8507','1636500','0');
REPLACE INTO `gossip_menu` (`entry`,`text_id`,`script_id`,`condition_id`) VALUES
('1636501','68','0','0');
REPLACE INTO `gossip_menu` (`entry`,`text_id`,`script_id`,`condition_id`) VALUES
('1636502','68','0','0');
REPLACE INTO `gossip_menu` (`entry`,`text_id`,`script_id`,`condition_id`) VALUES
('1636503','68','0','0');
REPLACE INTO `gossip_menu` (`entry`,`text_id`,`script_id`,`condition_id`) VALUES
('1636504','8516','0','0');
REPLACE INTO `gossip_menu` (`entry`,`text_id`,`script_id`,`condition_id`) VALUES
('1636505','68','0','0');
REPLACE INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
('1636500','0','0','I am a master tailor, Omarion.','12251','1','1','1636501','0','0','0','0',NULL,'0','533032');
REPLACE INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
('1636500','1','0','I am a master tailor, Omarion.','12251','1','1','-1','0','0','0','0',NULL,'0','533033');
REPLACE INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
('1636500','2','0','I am a master blacksmith, Omarion.','12269','1','1','1636502','0','0','0','0',NULL,'0','533044');
REPLACE INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
('1636500','3','0','I am a master blacksmith, Omarion.','12269','1','1','-1','0','0','0','0',NULL,'0','533045');
REPLACE INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
('1636500','4','0','I am a master leatherworker, Omarion.','12257','1','1','1636503','0','0','0','0',NULL,'0','533054');
REPLACE INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
('1636500','5','0','I am a master leatherworker, Omarion.','12257','1','1','-1','0','0','0','0',NULL,'0','533055');
REPLACE INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
('1636500','6','0','Omarion, I am not a craftsman. Can you still help me?','12279','1','1','1636504','0','1636506','0','0',NULL,'0','548');
REPLACE INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
('1636500','7','0','Omarion, I am not a craftsman. Can you still help me?','12279','1','1','-1','0','0','0','0',NULL,'0','533022');
REPLACE INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
('1636501','0','0','Glacial Gloves','0','1','1','1636505','0','1636510','0','0',NULL,'0','0');
REPLACE INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
('1636501','1','0','Glacial Wrists','0','1','1','1636505','0','1636511','0','0',NULL,'0','0');
REPLACE INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
('1636501','2','0','Glacial Vest','0','1','1','1636505','0','1636512','0','0',NULL,'0','549');
REPLACE INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
('1636501','3','0','Glacial Cloak','0','1','1','1636505','0','1636513','0','0',NULL,'0','549');
REPLACE INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
('1636501','4','0','I need to go. Evil stirs. Die well, Omarion.','12270','1','1','-1','0','0','0','0',NULL,'0','0');
REPLACE INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
('1636502','0','0','Icebane Gauntlets','0','1','1','1636505','0','1636514','0','0',NULL,'0','0');
REPLACE INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
('1636502','1','0','Icebane Bracers','0','1','1','1636505','0','1636515','0','0',NULL,'0','0');
REPLACE INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
('1636502','2','0','Icebane Breastplate','0','1','1','1636505','0','1636516','0','0',NULL,'0','549');
REPLACE INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
('1636502','3','0','I need to go. Evil stirs. Die well, Omarion.','12270','1','1','-1','0','0','0','0',NULL,'0','0');
REPLACE INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
('1636503','0','0','Polar Gloves','0','1','1','1636505','0','1636517','0','0',NULL,'0','0');
REPLACE INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
('1636503','1','0','Icy Scale Gauntlets','0','1','1','1636505','0','1636518','0','0',NULL,'0','0');
REPLACE INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
('1636503','2','0','Polar Bracers','0','1','1','1636505','0','1636519','0','0',NULL,'0','0');
REPLACE INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
('1636503','3','0','Icy Scale Bracers','0','1','1','1636505','0','1636520','0','0',NULL,'0','0');
REPLACE INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
('1636503','4','0','Polar Tunic','0','1','1','1636505','0','1636521','0','0',NULL,'0','549');
REPLACE INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
('1636503','5','0','Icy Scale Breastplate','0','1','1','1636505','0','1636522','0','0',NULL,'0','549');
REPLACE INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
('1636503','6','0','I need to go. Evil stirs. Die well, Omarion.','12270','1','1','-1','0','0','0','0',NULL,'0','0');
REPLACE INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
('1636504','0','0','I need to go. Evil stirs. Die well, Omarion.','12270','1','1','-1','0','0','0','0',NULL,'0','0');
REPLACE INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
('1636505','0','0','I need to go. Evil stirs. Die well, Omarion.','12270','1','1','-1','0','0','0','0',NULL,'0','0');
DELETE FROM `gossip_scripts` WHERE `id`='1636500';
REPLACE INTO `gossip_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1636500','0','0','1','11','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Omarion - he laughs');
DELETE FROM `gossip_scripts` WHERE `id`='1636506';
REPLACE INTO `gossip_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1636506','0','0','17','22719','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','533069','Omarion - his handbook, if the player has none');
DELETE FROM `gossip_scripts` WHERE `id`='1636510';
REPLACE INTO `gossip_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1636510','0','0','15','28212','0','0','0','0','0','0','5','0','0','0','0','0','0','0','0','10533035','Omarion - the player learns Glacial Gloves');
DELETE FROM `gossip_scripts` WHERE `id`='1636511';
REPLACE INTO `gossip_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1636511','0','0','15','28215','0','0','0','0','0','0','5','0','0','0','0','0','0','0','0','10533037','Omarion - the player learns Glacial Wrists');
DELETE FROM `gossip_scripts` WHERE `id`='1636512';
REPLACE INTO `gossip_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1636512','0','0','15','28213','0','0','0','0','0','0','5','0','0','0','0','0','0','0','0','10533039','Omarion - the player learns Glacial Vest');
DELETE FROM `gossip_scripts` WHERE `id`='1636513';
REPLACE INTO `gossip_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1636513','0','0','15','28214','0','0','0','0','0','0','5','0','0','0','0','0','0','0','0','10533041','Omarion - the player learns Glacial Cloak');
DELETE FROM `gossip_scripts` WHERE `id`='1636514';
REPLACE INTO `gossip_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1636514','0','0','15','28248','0','0','0','0','0','0','5','0','0','0','0','0','0','0','0','10533047','Omarion - the player learns Icebane Gauntlets');
DELETE FROM `gossip_scripts` WHERE `id`='1636515';
REPLACE INTO `gossip_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1636515','0','0','15','28249','0','0','0','0','0','0','5','0','0','0','0','0','0','0','0','10533049','Omarion - the player learns Icebane Bracers');
DELETE FROM `gossip_scripts` WHERE `id`='1636516';
REPLACE INTO `gossip_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1636516','0','0','15','28245','0','0','0','0','0','0','5','0','0','0','0','0','0','0','0','10533051','Omarion - the player learns Icebane Breastplate');
DELETE FROM `gossip_scripts` WHERE `id`='1636517';
REPLACE INTO `gossip_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1636517','0','0','15','28229','0','0','0','0','0','0','5','0','0','0','0','0','0','0','0','10533057','Omarion - the player learns Polar Gloves');
DELETE FROM `gossip_scripts` WHERE `id`='1636518';
REPLACE INTO `gossip_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1636518','0','0','15','28232','0','0','0','0','0','0','5','0','0','0','0','0','0','0','0','10533059','Omarion - the player learns Icy Scale Gauntlets');
DELETE FROM `gossip_scripts` WHERE `id`='1636519';
REPLACE INTO `gossip_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1636519','0','0','15','28230','0','0','0','0','0','0','5','0','0','0','0','0','0','0','0','10533061','Omarion - the player learns Polar Bracers');
DELETE FROM `gossip_scripts` WHERE `id`='1636520';
REPLACE INTO `gossip_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1636520','0','0','15','28233','0','0','0','0','0','0','5','0','0','0','0','0','0','0','0','10533063','Omarion - the player learns Icy Scale Bracers');
DELETE FROM `gossip_scripts` WHERE `id`='1636521';
REPLACE INTO `gossip_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1636521','0','0','15','28228','0','0','0','0','0','0','5','0','0','0','0','0','0','0','0','10533065','Omarion - the player learns Polar Tunic');
DELETE FROM `gossip_scripts` WHERE `id`='1636522';
REPLACE INTO `gossip_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1636522','0','0','15','28231','0','0','0','0','0','0','5','0','0','0','0','0','0','0','0','10533067','Omarion - the player learns Icy Scale Breastplate');
REPLACE INTO `spell_effect_mod` (`Id`,`EffectIndex`,`Effect`,`EffectDieSides`,`EffectBaseDice`,`EffectDicePerLevel`,`EffectRealPointsPerLevel`,`EffectBasePoints`,`EffectAmplitude`,`EffectPointsPerComboPoint`,`EffectChainTarget`,`EffectMultipleValue`,`EffectMechanic`,`EffectImplicitTargetA`,`EffectImplicitTargetB`,`EffectRadiusIndex`,`EffectApplyAuraName`,`EffectItemType`,`EffectMiscValue`,`EffectTriggerSpell`,`Comment`) VALUES
('28337','0','77','-1','-1','-1','-1','-1','-1','-1','-1','-1','-1','-1','-1','-1','-1','-1','-1','-1','Magnetic Pull: a script effect, B295 D27 (naxxramas.py)');
REPLACE INTO `spell_effect_mod` (`Id`,`EffectIndex`,`Effect`,`EffectDieSides`,`EffectBaseDice`,`EffectDicePerLevel`,`EffectRealPointsPerLevel`,`EffectBasePoints`,`EffectAmplitude`,`EffectPointsPerComboPoint`,`EffectChainTarget`,`EffectMultipleValue`,`EffectMechanic`,`EffectImplicitTargetA`,`EffectImplicitTargetB`,`EffectRadiusIndex`,`EffectApplyAuraName`,`EffectItemType`,`EffectMiscValue`,`EffectTriggerSpell`,`Comment`) VALUES
('28434','0','77','-1','-1','-1','-1','-1','-1','-1','-1','-1','-1','-1','-1','-1','-1','-1','-1','-1','Spider Web: a script effect, B295 D7 (naxxramas.py)');
DELETE FROM `spell_scripts` WHERE `id`='28337';
REPLACE INTO `spell_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('28337','0','0','140','1','300','0','0','0','0','0','1','0','1000','0','0','0','0','0','0','0','Magnetic Pull - the hit unit launched to the caster: speed 30, vertical speed distance / 30 * 10');
DELETE FROM `spell_scripts` WHERE `id`='28434';
REPLACE INTO `spell_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('28434','0','0','140','0','1500','0','0','0','0','0','1','120','50','0','0','0','0','0','0','0','Spider Web - the hit unit launched to the caster in 1.5 s');
REPLACE INTO `spell_target_mod` (`spell_id`,`eff_index`,`radius`,`radius_aura`,`radius_from`,`radius_to`,`targets_min`,`targets_max`,`zero_condition`) VALUES
('27812','0','0','0','0','0','0','0','533667');
REPLACE INTO `spell_target_mod` (`spell_id`,`eff_index`,`radius`,`radius_aura`,`radius_from`,`radius_to`,`targets_min`,`targets_max`,`zero_condition`) VALUES
('28062','0','0','0','0','0','0','0','533657');
REPLACE INTO `spell_target_mod` (`spell_id`,`eff_index`,`radius`,`radius_aura`,`radius_from`,`radius_to`,`targets_min`,`targets_max`,`zero_condition`) VALUES
('28085','0','0','0','0','0','0','0','533661');
REPLACE INTO `spell_target_mod` (`spell_id`,`eff_index`,`radius`,`radius_aura`,`radius_from`,`radius_to`,`targets_min`,`targets_max`,`zero_condition`) VALUES
('28241','0','0','28158','2','20','0','0','0');
REPLACE INTO `spell_target_mod` (`spell_id`,`eff_index`,`radius`,`radius_aura`,`radius_from`,`radius_to`,`targets_min`,`targets_max`,`zero_condition`) VALUES
('28542','0','0','0','0','0','7','10','0');
REPLACE INTO `spell_target_mod` (`spell_id`,`eff_index`,`radius`,`radius_aura`,`radius_from`,`radius_to`,`targets_min`,`targets_max`,`zero_condition`) VALUES
('28796','0','0','0','0','0','10','10','0');
REPLACE INTO `spell_target_mod` (`spell_id`,`eff_index`,`radius`,`radius_aura`,`radius_from`,`radius_to`,`targets_min`,`targets_max`,`zero_condition`) VALUES
('28796','1','0','0','0','0','10','10','0');
REPLACE INTO `spell_target_mod` (`spell_id`,`eff_index`,`radius`,`radius_aura`,`radius_from`,`radius_to`,`targets_min`,`targets_max`,`zero_condition`) VALUES
('29310','0','28','0','0','0','0','0','0');
UPDATE `creature_template` SET `script_name`='' WHERE `ai_name`='EventAI' AND `entry` IN (15928, 15929, 15930, 15931, 15932, 15936, 15952, 15953, 15954, 15956, 15989, 15990, 16011, 16028, 16056, 16057, 16060, 16061, 16062, 16063, 16064, 16065, 16137, 16156, 16164, 16168, 16218, 16236, 16243, 16360, 16400, 16427, 16428, 16429, 16441, 16446, 16449, 16474, 16486, 16573, 16775, 16776, 16777, 16778, 16783, 16784, 16785, 16803)
  AND `script_name` IN ('boss_anubrekhan', 'boss_faerlina', 'boss_feugen', 'boss_gluth', 'boss_gothik', 'boss_grobbulus', 'boss_heigan', 'boss_highlord_mograine', 'boss_kelthuzad', 'boss_lady_blaumeux', 'boss_loatheb', 'boss_maexxna', 'boss_noth', 'boss_patchwerk', 'boss_razuvious', 'boss_sapphiron', 'boss_sir_zeliek', 'boss_stalagg', 'boss_thaddius', 'boss_thane_korthazz', 'dark_touched_warriorAI', 'deathknight_understudy_ai', 'mob_cryptguards', 'mob_diseased_maggot', 'mob_eye_stalk', 'mob_guardian_icecrownAI', 'mob_rotting_maggot', 'mob_webwrap', 'mob_zombie_chow', 'naxxramas_gargoyle_ai', 'naxxramas_plague_slime_ai', 'npc_sapphiron_blizzard', 'npc_tesla_coil', 'soldier_frozen_wastes_ai', 'soul_weaver_ai', 'spell_anchor', 'spirit_of_naxxramas_ai', 'toxic_tunnel_ai', 'unstoppable_abomination_ai');
UPDATE `spell_template` SET `script_name`='' WHERE `entry` IN (23424, 28059, 28084, 28206, 29153)
  AND `script_name` IN ('spell_gargoyle_stoneform', 'spell_grobbulus_mutagen_explosion', 'spell_thaddius_negative_charge_aura', 'spell_thaddius_positive_charge_aura');
UPDATE `creature_template` SET `ai_name` = 'NullAI' WHERE `ai_name` = '0' AND `entry` IN (533002, 533003);
