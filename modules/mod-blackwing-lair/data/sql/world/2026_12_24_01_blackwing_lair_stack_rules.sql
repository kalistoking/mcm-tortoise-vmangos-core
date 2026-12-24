-- Aura pairs with their own stacking answer (first matching row by priority; result: enum SpellStackRuleResult).
REPLACE INTO `spell_stack_rule` (`priority`, `family_1`, `family_2`, `spell_1`, `icon_1`, `visual_1`, `mask_1`, `mask_1_exact`, `spell_2`, `icon_2`, `visual_2`, `mask_2`, `mask_2_exact`, `same_icon`, `disjoint_masks`, `periodic_damage`, `result`, `build_min`, `build_max`, `comment`) VALUES
(160, 0, 0, 23170, 0, -1, 0, 0, 23171, 0, -1, 0, 0, 0, 0, 0, 1, 0, 65535, 'Brood Affliction: Bronze'),
(170, 0, 0, 23171, 0, -1, 0, 0, 23170, 0, -1, 0, 0, 0, 0, 0, 1, 0, 65535, 'Brood Affliction: Bronze');
