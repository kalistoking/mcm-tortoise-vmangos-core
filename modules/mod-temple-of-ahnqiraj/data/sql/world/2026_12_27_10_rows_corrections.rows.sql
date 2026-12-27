-- Qiraji Mindslayer and Slayer spawns keep their own template, and the Mindslayer has no mana bar, as in Tortoise: the
-- rows gave back what the world update 20261223210700 had removed.
UPDATE `creature` SET `id2` = 0 WHERE `map` = 531 AND `id` IN (15246, 15250) AND `id2` IN (15246, 15250);
UPDATE `creature` SET `mana_percent` = 0 WHERE `map` = 531 AND `id` = 15246 AND `mana_percent` = 100;
