-- Wind stone gossip (menus 6540, 6542, 6543): the cast and the "over where the module runs the stone" step were counted in
-- seconds, the start of the watch in milliseconds (data_flags 512). A map update runs the millisecond steps first, so the
-- watch started before the step that ends the script where the C++ go_wind_stone is loaded, and it ran there beside it.
-- All three steps are now in milliseconds, so they run in their order. Safe to run twice; runs after the files before this one.
UPDATE `gossip_scripts` SET `data_flags` = `data_flags` | 512 WHERE `id` IN (5501516,5501519,5501522,5501525,5501528,5501533,5501536,5501539,5501542,5501545,5501548,5501551,5501554,5501557,5501560) AND `delay` = 0;
