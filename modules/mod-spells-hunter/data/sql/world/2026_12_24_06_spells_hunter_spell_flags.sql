-- Spell behaviour the core reads from spell_template.customFlags.
-- Immolation Trap
UPDATE `spell_template` SET `customFlags` = `customFlags` | 0x8000000 WHERE `entry` IN (13797, 14298, 14299, 14300, 14301);
