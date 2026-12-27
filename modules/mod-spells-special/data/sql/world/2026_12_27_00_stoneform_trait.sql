-- Stoneform may be cast while stunned, confused or fleeing (0x4000000 SPELL_TRAIT_CAST_OUT_OF_CONTROL); no other spell with a mechanic immunity mask may
INSERT INTO `spell_extra_flag` (`spell_id`, `traits`, `comment`) VALUES
(20594, 0x4000000, 'Stoneform: cast out of control')
ON DUPLICATE KEY UPDATE `traits` = `traits` | VALUES(`traits`);
