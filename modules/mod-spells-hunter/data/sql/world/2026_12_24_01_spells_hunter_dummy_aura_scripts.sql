-- Binds the dummy aura scripts of mod-spells-hunter. Applied with the module's C++ on and off.
UPDATE `spell_template` SET `script_name` = 'spell_hunter_tame_quest' WHERE `entry` IN (19548, 19674, 19687, 19688, 19689, 19692, 19693, 19694, 19696, 19697, 19699, 19700);
