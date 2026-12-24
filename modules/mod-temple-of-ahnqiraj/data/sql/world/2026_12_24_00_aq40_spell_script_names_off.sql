-- The volley (26052) and the drain mana spells (26457, 26559) need no script: spell_template.customFlags holds what
-- their scripts did. A world that had them bound by name gets the names cleared. Idempotent.
UPDATE `spell_template` SET `script_name` = '' WHERE `script_name` IN ('spell_huhuran_poison_bolt_volley', 'spell_aq40_drain_mana');
