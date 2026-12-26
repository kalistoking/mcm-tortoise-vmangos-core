-- What both the module's C++ and its rows read: three of Squire Rowe's gossip texts (nothing to say, Windsor ready to be
-- signalled, the masquerade done). The C++ sends them by id: without these rows he only shows the default greeting.
-- Safe to run twice.
DELETE FROM `npc_text` WHERE `ID` IN (9063,9065,9066);
INSERT INTO `npc_text` (`ID`,`BroadcastTextID0`,`Probability0`,`BroadcastTextID1`,`Probability1`,`BroadcastTextID2`,`Probability2`,`BroadcastTextID3`,`Probability3`,`BroadcastTextID4`,`Probability4`,`BroadcastTextID5`,`Probability5`,`BroadcastTextID6`,`Probability6`,`BroadcastTextID7`,`Probability7`) VALUES
(9063,14385,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0),
(9065,14387,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0),
(9066,14390,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0);
