-- Crusader on both weapons: Holy Strength (20007) from the main hand and from the off hand stay side
-- by side, as in Tortoise (Unit::AddSpellAuraHolder skips the single-aura check for this spell).
-- 128 = SPELL_ATTR_EX3_DOT_STACKING_RULE; the spell's own AttributesEx3 is 0.
DELETE FROM `spell_mod` WHERE `Id` = 20007;
INSERT INTO `spell_mod` (`Id`, `AttributesEx3`, `Comment`) VALUES
(20007, 128, 'Holy Strength: one aura for each weapon that carries Crusader');
