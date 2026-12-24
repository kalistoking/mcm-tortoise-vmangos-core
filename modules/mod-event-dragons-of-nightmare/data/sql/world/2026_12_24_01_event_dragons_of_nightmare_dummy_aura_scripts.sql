-- Binds the dummy aura scripts of mod-event-dragons-of-nightmare. Applied with the module's C++ on and off.
UPDATE `spell_template` SET `script_name` = 'spell_emeriss_aura' WHERE `entry` IN (24906);
UPDATE `spell_template` SET `script_name` = 'spell_mark_of_nature' WHERE `entry` IN (25042);
