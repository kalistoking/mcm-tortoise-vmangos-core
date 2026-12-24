-- Spell behaviour the core reads from spell_template.customFlags.
-- Eye of Yesmur, Dream Vision
UPDATE `spell_template` SET `customFlags` = `customFlags` | 0x80000000 WHERE `entry` IN (6272, 11403);
-- Lifegiving Gem
UPDATE `spell_template` SET `customFlags` = `customFlags` | 0x100000 WHERE `entry` IN (23782);
-- Gnomish Mind Control Cap, Reckless Charge
UPDATE `spell_template` SET `customFlags` = `customFlags` | 0x20000000 WHERE `entry` IN (13181, 13327);
-- Brittle Armor, Unstable Power, Restless Strength, Mercurial Shield
UPDATE `spell_template` SET `customFlags` = `customFlags` | 0x4000000 WHERE `entry` IN (24575, 24659, 24662, 26464);
