-- the spell critical debuff stack with the auras that otherwise exclude each other (customFlags 0x10000).
UPDATE `spell_template` SET `customFlags` = `customFlags` | 0x10000 WHERE `entry` IN (12579);
