-- Spell behaviour the core reads from spell_template.customFlags.
-- Mark of Frost
UPDATE `spell_template` SET `customFlags` = `customFlags` | 0x8000000 WHERE `entry` IN (23184);
