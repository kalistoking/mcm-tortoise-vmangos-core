-- The C++ of this module makes every Lava Annihilator and Firelord spawn either of the two at random, at creation and at
-- each respawn. Without it the second entry of the spawn does the same: the core picks one of the two with equal chance.
UPDATE `creature` SET `id2` = IF(`id` = 11665, 11668, 11665) WHERE `map` = 409 AND `id` IN (11665, 11668) AND `id2` = 0;
