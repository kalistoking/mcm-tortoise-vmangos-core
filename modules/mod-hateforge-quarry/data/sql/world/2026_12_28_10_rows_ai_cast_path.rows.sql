-- Hateforge Quarry rows: the Fireblade's cast goes through the AI's cast path (CF_AI_CAST_PATH, 0x4000): the caster has no mana, so
-- the power check refuses it, as for the C++. Safe to run twice.
UPDATE `creature_ai_scripts` SET `datalong2` = `datalong2` | 16384 WHERE `id` = 6072501 AND `command` = 15 AND `datalong` = 56524;
