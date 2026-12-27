-- The C++ of this module makes every Qiraji Mindslayer and Slayer spawn either of the two at random, at creation and at
-- each respawn. Without it the second entry of the spawn does the same: the core picks one of the two with equal chance.
-- A Mindslayer spawn that becomes a Slayer has full mana; the Mindslayer's class has no mana bar.
UPDATE `creature` SET `id2` = IF(`id` = 15246, 15250, 15246) WHERE `map` = 531 AND `id` IN (15246, 15250) AND `id2` = 0;
UPDATE `creature` SET `mana_percent` = 100 WHERE `map` = 531 AND `id` = 15246 AND `mana_percent` = 0;
