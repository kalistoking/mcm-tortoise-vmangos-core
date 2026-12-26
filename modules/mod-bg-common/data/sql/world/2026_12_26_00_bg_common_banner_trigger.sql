-- The trigger spells of Arathi Basin's neutral banners (gameobjects 180087-180091): a finished
-- "Opening" casts the banner's trigger spell, and its script hands the click to the battleground.
UPDATE `spell_template` SET `script_name`='spell_battleground_banner_trigger' WHERE `entry` IN (23932, 23935, 23936, 23937, 23938) AND `script_name`='';
