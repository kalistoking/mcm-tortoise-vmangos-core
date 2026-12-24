-- Rows of this module: what stands in for its C++ where the module's C++ switch is off (the installer applies
-- *.rows.sql only there). Idempotent.
UPDATE `creature_template` SET `ai_name` = 'EventAI' WHERE `ai_name` = '' AND `entry` IN (60742, 60743, 60745, 60746, 61212);
