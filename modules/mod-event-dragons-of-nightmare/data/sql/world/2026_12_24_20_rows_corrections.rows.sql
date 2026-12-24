-- This module's summon rows: summon position type 1 as in Tortoise.
UPDATE `creature_ai_scripts` SET `dataint` = (`dataint` & ~16711680) | 65536
WHERE `command` = 10 AND ((`dataint` >> 16) & 255) = 5
AND ((`id` = 5503520 AND `datalong` = 15261));
