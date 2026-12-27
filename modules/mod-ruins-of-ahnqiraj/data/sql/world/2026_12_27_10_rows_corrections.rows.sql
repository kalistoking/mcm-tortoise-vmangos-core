-- Rows of this module that differ from its C++. Idempotent.
-- The Sand Vortex casts its second Sand Storm (10092) 1000 ms after the first (25160), as the C++ does. A delay in whole seconds counts
-- the game clock's seconds and could end within the first one's cast: the second was refused and never came. 0x200: the delay is in ms.
UPDATE `generic_scripts` SET `delay`=1000, `data_flags`=`data_flags` | 0x200 WHERE `id`=1542810 AND `command`=15 AND `datalong`=10092;
