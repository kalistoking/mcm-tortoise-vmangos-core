-- Spell behaviour the core reads from spell_template.customFlags.
-- Master Demonologist and Soul Link reach an enslaved demon
UPDATE `spell_template` SET `customFlags` = `customFlags` | 0x40000000 WHERE `entry` IN (18731, 18743, 18744, 18748, 18749, 18750, 18751, 18752);
-- Eye of Kilrogg
UPDATE `spell_template` SET `customFlags` = `customFlags` | 0x80000000 WHERE `entry` IN (126);
