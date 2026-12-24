-- 0x200000 warlock armour; 0x20000 the imp casts it on its own out of combat too; 0x2000000 positive although it hurts the caster
INSERT IGNORE INTO `spell_trait` (`spell_id`, `flag`, `comment`)
SELECT `entry`, 0x200000, 'warlock armour' FROM `spell_template` t
WHERE `build` = (SELECT MAX(`build`) FROM `spell_template` u WHERE u.`entry` = t.`entry` AND u.`build` <= 5875)
  AND `spellIconId` = 89 AND `spellVisual1` = 130;
INSERT IGNORE INTO `spell_trait` (`spell_id`, `flag`, `comment`)
SELECT `entry`, 0x20000, 'Fire Shield autocast' FROM `spell_template` t
WHERE `build` = (SELECT MAX(`build`) FROM `spell_template` u WHERE u.`entry` = t.`entry` AND u.`build` <= 5875)
  AND `spellFamilyName` = 5 AND (`spellFamilyFlags` & 0x00800000) <> 0 AND `spellVisual1` = 289;
INSERT IGNORE INTO `spell_trait` (`spell_id`, `flag`, `comment`)
SELECT `entry`, 0x2000000, 'Hellfire' FROM `spell_template` t
WHERE `build` = (SELECT MAX(`build`) FROM `spell_template` u WHERE u.`entry` = t.`entry` AND u.`build` <= 5875)
  AND `spellFamilyName` = 5 AND (`spellFamilyFlags` & 0x40) <> 0 AND `spellIconId` = 937 AND `spellVisual1` = 5423;
