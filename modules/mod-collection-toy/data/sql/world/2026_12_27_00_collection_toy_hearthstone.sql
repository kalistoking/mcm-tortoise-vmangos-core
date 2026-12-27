-- The Hearthstone spell the collection teaches: cast without the item it takes the item's cooldown.
UPDATE `spell_template` SET `script_name` = 'spell_turtle_hearthstone_cooldown' WHERE `script_name` = '' AND `entry` = 8690;
