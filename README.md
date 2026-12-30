# Articubot One · Navigation around a fixed obstacle

I placed a block between a differential-drive robot and a goal three metres away. The first run stopped 16.2 cm short, just outside the 15 cm test limit. After I tightened the controller tolerance, the robot reached all three goals in Gazebo.

![Articubot navigating around a fixed block toward the centre goal](bench/centre-route.jpg)

*Blender illustration of the centre run. The green line follows the recorded trajectory. The orange ring marks the destination.*

## Planned and measured paths

![Three measured trajectories around a rectangular obstacle, with final errors of 8.6, 8.1 and 6.1 centimetres](bench/routes.svg)

The dashed line shows the NavFn plan. The solid line follows the chassis in Gazebo. Each grid square measures half a metre. The smallest sampled clearance after accounting for the footprint was 53 cm.

## Check the tracks

Run `python3 bench/routes.py` from the repository root to check the final positions and redraw the chart from the three saved runs. Python 3.9 or newer is enough.

The robot had a known map and ground-truth odometry. The test covers planning and tracking around one fixed block. Localization drift and moving obstacles need separate tests.

[Reproduce the ROS 2 and Nav2 experiment](NAVIGATION.md) · [Controller settings](config/nav_lab.yaml) · [Simulation world](worlds/bench.sdf)

The package layout comes from the Robot Package Template. See the [original license](LICENSE.md).
