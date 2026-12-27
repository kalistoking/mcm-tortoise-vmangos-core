-- Rin'ji's escort (quest 2742): his player is first looked for 1 s after the start and then every 5 s, as in the C++
-- (ScriptedEscortAI.cpp, m_uiPlayerCheckTimer). The rows asked for the first look at 5 s: the bits 18-27 of `datalong4`
-- hold that second, 0 means the first one. The escort flags 7 stay. Safe to run twice.
UPDATE `quest_start_scripts` SET `datalong4` = 7 WHERE `id` = 2742 AND `command` = 61 AND `datalong` = 5500301 AND `datalong4` = 1310727;
