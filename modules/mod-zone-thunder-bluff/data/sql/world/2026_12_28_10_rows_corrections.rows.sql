-- Cairne (3057) casts from his events; a spell list on top of them casts everything twice.
UPDATE `creature_template` SET `spell_list_id` = 0
WHERE `entry` = 3057 AND `ai_name` = 'EventAI' AND `spell_list_id` = 3057001
AND (SELECT COUNT(DISTINCT `id`) FROM `creature_ai_events` WHERE `creature_id` = 3057 AND `id` IN (305701, 305702, 305703, 305704)) = 4;
