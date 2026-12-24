-- Binds the periodic trigger scripts of mod-naxxramas. Applied with the module's C++ on and off.
UPDATE `spell_template` SET `script_name` = 'spell_kelthuzad_frost_blast_tick' WHERE `entry` IN (27808);
UPDATE `spell_template` SET `script_name` = 'spell_kelthuzad_detonate_mana' WHERE `entry` IN (27819);
UPDATE `spell_template` SET `script_name` = 'spell_thaddius_tesla_chain' WHERE `entry` IN (28096, 28111);
UPDATE `spell_template` SET `script_name` = 'spell_sapphiron_icebolt_block' WHERE `entry` IN (28522);
