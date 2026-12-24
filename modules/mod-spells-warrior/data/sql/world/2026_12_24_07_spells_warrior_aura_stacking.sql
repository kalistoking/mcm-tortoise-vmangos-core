-- Battle Shout stack with the auras that otherwise exclude each other (customFlags 0x10000).
UPDATE `spell_template` SET `customFlags` = `customFlags` | 0x10000 WHERE `entry` IN (5242, 6192, 6673, 11549, 11550, 11551, 25289, 27578, 45580);
