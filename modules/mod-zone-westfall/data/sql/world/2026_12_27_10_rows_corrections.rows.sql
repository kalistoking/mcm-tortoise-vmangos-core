-- The Defias Raiders of Daphne Stilwell's escort (quest 1651) run to her, as the C++ makes them: its MoveChase before the
-- MovePoint sets them running (westfall.cpp, JustSummoned). Summon flag 1 (SF_SUMMONCREATURE_SET_RUN) does it in the rows;
-- without it they walk, and the waves overlap.
UPDATE `creature_ai_scripts` SET `dataint` = `dataint` | 1
WHERE `id` IN (5400031,5400032,5400033) AND `command` = 10 AND `datalong` = 6180;
