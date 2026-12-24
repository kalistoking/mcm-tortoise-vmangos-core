-- Aspect of the Hawk stack with the auras that otherwise exclude each other (customFlags 0x10000).
UPDATE `spell_template` SET `customFlags` = `customFlags` | 0x10000 WHERE `entry` IN (13165, 14318, 14319, 14320, 14321, 14322, 25296, 45650, 51496, 51497, 51498, 51499, 51500, 51501);
