-- Daphne Stilwell's escort (quest 1651) is lost when the whole group of the starter is dead, away or off the quest
-- (condition 5400001), as Tortoise's escort does, not when the starter alone dies.
UPDATE `conditions` SET `value3` = 5400001
WHERE `condition_entry` = 5400003 AND `type` = -1 AND `value1` = 999 AND `value2` = 1000 AND `value3` = 230126 AND `value4` = 0 AND `flags` = 0;
