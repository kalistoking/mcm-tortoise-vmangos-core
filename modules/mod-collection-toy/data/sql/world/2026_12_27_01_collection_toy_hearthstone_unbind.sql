-- Hearthstone (8690) cast from the spellbook keeps its own 30 minute cooldown, as in Tortoise: no script.
UPDATE `spell_template` SET `script_name` = '' WHERE `script_name` = 'spell_turtle_hearthstone_cooldown' AND `entry` = 8690;
