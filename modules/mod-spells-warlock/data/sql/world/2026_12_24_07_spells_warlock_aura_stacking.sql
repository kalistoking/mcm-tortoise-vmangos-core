-- Blood Pact stack with the auras that otherwise exclude each other (customFlags 0x10000).
UPDATE `spell_template` SET `customFlags` = `customFlags` | 0x10000 WHERE `entry` IN (6307, 7804, 7805, 11766, 11767);
