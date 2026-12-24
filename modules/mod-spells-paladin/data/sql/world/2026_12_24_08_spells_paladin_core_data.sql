-- 0x80000 judgement; 0x400000 coefficient by the speed of the main hand; 0x2 effects wait for the spell batch
INSERT IGNORE INTO `spell_trait` (`spell_id`, `flag`, `comment`)
SELECT `entry`, 0x80000, 'old Judgement of Command' FROM `spell_template` t
WHERE `build` = (SELECT MAX(`build`) FROM `spell_template` u WHERE u.`entry` = t.`entry` AND u.`build` <= 5875)
  AND `spellFamilyName` = 10 AND `spellIconId` = 561 AND `spellVisual1` = 5652;
INSERT IGNORE INTO `spell_trait` (`spell_id`, `flag`, `comment`)
SELECT `entry`, 0x400000, 'Seal of Righteousness' FROM `spell_template` t
WHERE `build` = (SELECT MAX(`build`) FROM `spell_template` u WHERE u.`entry` = t.`entry` AND u.`build` <= 5875)
  AND `spellFamilyName` = 10 AND `spellIconId` = 25 AND (`spellFamilyFlags` & 0x08000000) <> 0;
INSERT IGNORE INTO `spell_trait` (`spell_id`, `flag`, `comment`)
SELECT `entry`, 0x2, 'Flash of Light: another spell does the heal' FROM `spell_template` t
WHERE `build` = (SELECT MAX(`build`) FROM `spell_template` u WHERE u.`entry` = t.`entry` AND u.`build` <= 5875)
  AND `spellFamilyName` = 10 AND `spellIconId` = 242;
