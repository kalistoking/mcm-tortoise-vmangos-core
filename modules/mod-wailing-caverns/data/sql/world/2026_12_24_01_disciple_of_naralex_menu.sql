-- Wailing Caverns, script rows: once the four Fanglords are dead (instance data 4 = 4, condition 3678) the Disciple of
-- Naralex shows menu 202 with "Let the event begin!". The rows switch the menu in one step, run from the last lord's
-- death, and that step is skipped or lost if the Disciple is not there for it: the instance data then says the event is
-- offered while he still shows menu 201. His EventAI now keeps the menu in step with the instance data out of combat.
-- The C++ script ignores these rows. Idempotent; restart the world server after it.
DELETE FROM `creature_ai_scripts` WHERE `id` = 367823;
INSERT IGNORE INTO `creature_ai_scripts` (`id`, `delay`, `priority`, `command`, `datalong`, `comments`) VALUES
(367823, 0, 0, 84, 202, 'Disciple of Naralex - his menu 202: the event offered');

REPLACE INTO `creature_ai_events` (`id`, `creature_id`, `condition_id`, `event_type`, `event_inverse_phase_mask`, `event_chance`, `event_flags`, `event_param1`, `event_param2`, `event_param3`, `event_param4`, `action1_script`, `comment`) VALUES
(367823, 3678, 3678, 1, 0, 100, 1, 1000, 1000, 1000, 1000, 367823, 'Disciple of Naralex - the event offered: menu 202 (out of combat, every second)');
