-- 0x20: exclusive with the other aspects
INSERT IGNORE INTO `spell_trait` (`spell_id`, `flag`, `comment`)
SELECT `entry`, 0x20, 'hunter aspect' FROM `spell_template` t
WHERE `build` = (SELECT MAX(`build`) FROM `spell_template` u WHERE u.`entry` = t.`entry` AND u.`build` <= 5875)
  AND `spellFamilyName` = 9 AND `activeIconId` = 122;
