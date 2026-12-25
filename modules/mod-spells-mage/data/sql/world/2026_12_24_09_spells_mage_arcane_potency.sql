-- Arcane Potency also raises the critical damage of Arcane Surge and Arcane Rupture.
-- The talent's own effectItemType1 is the family mask the server reads.
UPDATE `spell_template` SET `effectItemType1` = 12887003136 WHERE `entry` IN (45403, 45404) AND `effectItemType1` = 2101248;
