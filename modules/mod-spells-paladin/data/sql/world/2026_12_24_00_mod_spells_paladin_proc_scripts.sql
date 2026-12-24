-- Binds the spells to the proc scripts of this module.
-- Reckoning
UPDATE `spell_template` SET `script_name` = 'spell_paladin_reckoning_talent' WHERE `entry` IN (20177, 20179, 20180, 20181, 20182, 45823, 45824, 45825, 45826, 45837);
-- copies of Judgement of Light and Wisdom
UPDATE `spell_template` SET `script_name` = 'spell_paladin_judgement_copy' WHERE `entry` IN (25751, 25752, 25757);
