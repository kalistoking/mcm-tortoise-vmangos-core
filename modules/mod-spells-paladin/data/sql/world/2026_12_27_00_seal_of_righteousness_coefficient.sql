-- Seal of Righteousness: the aura script adds the spell power by weapon and speed to the damage it casts.
-- The damage spells keep the coefficient of spell_template; 0x400000 would add the spell power a second time.
DELETE FROM `spell_trait` WHERE `flag` = 0x400000 AND `spell_id` IN (
20154, 20287, 20288, 20289, 20290, 20291, 20292, 20293, 21084, 25713, 25715, 25727, 25728, 25729, 25730, 25731, 25732, 25733, 25734, 25735, 25736, 25737, 25738, 25739, 25740, 25741, 25742);
