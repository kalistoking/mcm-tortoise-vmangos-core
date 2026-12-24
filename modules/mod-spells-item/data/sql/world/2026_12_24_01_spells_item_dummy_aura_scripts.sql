-- Binds the dummy aura scripts of mod-spells-item. Applied with the module's C++ on and off.
UPDATE `spell_template` SET `script_name` = 'spell_item_net_o_matic' WHERE `entry` IN (13139);
UPDATE `spell_template` SET `script_name` = 'spell_item_goblin_rocket_helmet' WHERE `entry` IN (22646);
UPDATE `spell_template` SET `script_name` = 'spell_item_gigaflux_reactivator' WHERE `entry` IN (11826);
UPDATE `spell_template` SET `script_name` = 'spell_item_possessed_eye' WHERE `entry` IN (6272, 11403);
