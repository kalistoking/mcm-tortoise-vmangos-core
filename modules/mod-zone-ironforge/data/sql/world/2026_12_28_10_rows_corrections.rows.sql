-- King Magni's first Storm Bolt, on a random attacker but his victim: data_flags 8 becomes 24. With one attacker there is no
-- such target, the event tries again at every update and each try logged "FindScriptTargets: Failed to find target". 16 only
-- drops that line: the step still fails (8), so the retry stays, as the C++. Runs after the base values and again without
-- harm.
UPDATE `creature_ai_scripts` SET `data_flags` = 24 WHERE `id` = 5200002 AND `command` = 15 AND `datalong` = 20685 AND `target_type` = 5 AND `data_flags` = 8;
