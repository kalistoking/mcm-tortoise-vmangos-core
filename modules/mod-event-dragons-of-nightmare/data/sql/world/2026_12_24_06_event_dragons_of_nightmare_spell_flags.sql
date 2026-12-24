-- Spell behaviour the core reads from spell_template.customFlags.
-- Mark of Nature
UPDATE `spell_template` SET `customFlags` = `customFlags` | 0x8000000 WHERE `entry` IN (25041);
