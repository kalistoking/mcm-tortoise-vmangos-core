-- Molten Core trash keeps its own template at every spawn, as in Tortoise: the rows gave the Lava Annihilator and
-- Firelord spawns back the alternative entry that the world update 20261223210700 had removed.
UPDATE `creature` SET `id2` = 0 WHERE `map` = 409 AND `id` IN (11665, 11668) AND `id2` IN (11665, 11668);
