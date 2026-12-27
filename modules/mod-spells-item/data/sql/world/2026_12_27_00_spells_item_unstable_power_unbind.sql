-- Unstable Power (24659) has no script: the charm aura (24658) alone uses up its charges, the core checks the school.
UPDATE `spell_template` SET `script_name` = '' WHERE `script_name` = 'spell_item_zandalarian_unstable_power';
