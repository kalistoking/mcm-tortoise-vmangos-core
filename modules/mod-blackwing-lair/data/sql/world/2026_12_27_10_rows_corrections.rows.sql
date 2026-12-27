-- Chromaggus' red affliction (23155) stays on his list until a live player has lost it: the C++ asks for the aura
-- itself (boss_chromaggus.cpp, UpdateAI). The script of the aura's end also runs when the aura is only stacked again, and
-- took the mark off a player who still had it, so his death did not heal Chromaggus (23168).
DELETE FROM `conditions` WHERE `condition_entry` IN (469236,469238);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(469236,1,23155,0,0,0,1),
(469238,-1,43001,116,469236,0,0);
