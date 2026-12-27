-- Rows of this module that differ from its C++. Idempotent.
-- The Sand Vortex casts its second Sand Storm (10092) 1000 ms after the first (25160), as the C++ does. A delay in whole seconds counts
-- the game clock's seconds and could end within the first one's cast: the second was refused and never came. 0x200: the delay is in ms.
UPDATE `generic_scripts` SET `delay`=1000, `data_flags`=`data_flags` | 0x200 WHERE `id`=1542810 AND `command`=15 AND `datalong`=10092;
-- Ayamiss counts her spell timers on every update, as the C++ does (0x80). On the 500 ms tick the next Poison Stinger was often due as
-- soon as the last one's 2 s cast ended, and it went before the Stinger Spray again and again.
UPDATE `creature_ai_events` SET `event_flags`=`event_flags` | 0x80 WHERE `id` IN (1536930, 1536939, 1536940, 1536941, 1536942, 1536943) AND `creature_id`=15369 AND `event_type`=0;
