-- Summon Skeleton casts through the AI's cast path, as the script does: the plain script cast refuses a guardian summon while the first skeletons still live.
UPDATE `creature_ai_scripts` SET `datalong2`=16384 WHERE `id`=1018101 AND `command`=15 AND `datalong`=20464;
