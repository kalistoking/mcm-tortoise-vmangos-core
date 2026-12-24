-- Binds the display, form and stealth scripts of mod-spells-rogue. Applied with the module's C++ on and off.
UPDATE `spell_template` SET `script_name` = 'spell_rogue_stealth_cancel' WHERE `entry` IN (1784, 1785, 1786, 1787);
