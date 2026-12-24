-- This module's summon rows: summon position type 1 as in Tortoise.
UPDATE `generic_scripts` SET `dataint` = (`dataint` & ~16711680) | 65536
WHERE `command` = 10 AND ((`dataint` >> 16) & 255) = 5
AND ((`id` = 5502915 AND `datalong` = 50513) OR (`id` = 5502916 AND `datalong` = 5502905));
