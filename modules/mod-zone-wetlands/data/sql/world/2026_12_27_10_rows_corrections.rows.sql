-- The escape escort of map event 1150020: the starter is first looked for 1 s after the start and then every 5 s, as in the
-- C++ (ScriptedEscortAI.cpp, m_uiPlayerCheckTimer). The rows asked for the first look at 5 s: the bits 18-27 of `datalong4`
-- hold that second, 0 means the first one. Safe to run twice.
UPDATE `generic_scripts` SET `datalong4` = 0 WHERE `id` = 1150010 AND `command` = 61 AND `datalong` = 1150020 AND `datalong4` = 1310720;
