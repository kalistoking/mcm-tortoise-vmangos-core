-- Aspect of the Cheetah and of the Pack have no script: the daze triggers on any hit, damaging or not.
UPDATE `spell_template` SET `script_name` = '' WHERE `script_name` = 'spell_hunter_aspect_dazed';
