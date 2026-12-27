-- Daphne Stilwell: the escort ends at waypoint 17 of the C++'s path (-11475.6, 1548.68), where quest 1651 is credited and
-- she is back at her spawn. The rows had the position of waypoint 18, which the C++ never reaches, 11 yd further.
UPDATE `creature_movement_template` SET `position_x`=-11475.6, `position_y`=1548.68, `position_z`=50.1844 WHERE `entry`=6182 AND `point`=18;
