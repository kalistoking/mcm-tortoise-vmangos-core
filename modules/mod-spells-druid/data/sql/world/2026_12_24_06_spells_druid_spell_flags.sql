-- Spell behaviour the core reads from spell_template.customFlags.
-- Bear Form, Dire Bear Form
UPDATE `spell_template` SET `customFlags` = `customFlags` | 0x10000000 WHERE `entry` IN (1178, 9635);
