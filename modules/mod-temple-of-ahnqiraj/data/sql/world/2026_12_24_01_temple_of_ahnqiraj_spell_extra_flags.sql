-- What the core has to know about these spells and their data does not say (flags: enum SpellExtraFlags).
REPLACE INTO `spell_extra_flag` (`spell_id`, `flags`, `positive_effects`, `negative_effects`, `comment`) VALUES
(26143, 1, 0, 0, 'Mind Flay (Eye Tentacle)'),
(26478, 1, 0, 0, 'Ground Rupture (Giant Claw Tentacle)'),
(802, 0, 2, 0, 'Mutate Bug');
