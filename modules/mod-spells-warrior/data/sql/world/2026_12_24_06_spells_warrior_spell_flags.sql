-- Spell behaviour the core reads from spell_template.customFlags.
-- Last Stand
UPDATE `spell_template` SET `customFlags` = `customFlags` | 0x100000 WHERE `entry` IN (12976);
