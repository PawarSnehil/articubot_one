# Robot description and planner benchmark

The existing package is based on the Robot Package Template. The supplied launch file expands description/robot.urdf.xacro, includes robot_core.xacro and inertial_macro.xacro and starts robot_state_publisher. Base, chassis, wheels and caster are described in Xacro. The original package files, maintainer and attribution are preserved. The new experiment lives in bench/navigation.py.

On a configured Linux ROS 2 workstation with colcon, xacro, robot_state_publisher and launch_ros, put this directory under a workspace's src folder. Run from the workspace root after sourcing ROS.

```sh
colcon build --packages-select articubot_one --symlink-install
source install/setup.bash
ros2 launch articubot_one rsp.launch.py use_sim_time:=false
```

This launches the robot description only. The package was built and launched on Ubuntu 24.04 under WSL with ROS 2 Jazzy. The companion robotics-lab/ros_check.sh exercised robot_description and both wheel transforms with simulated telemetry. The test used BUILD_TESTING=OFF and a workspace copy of Xacro 2.2.0.

## Gazebo Harmonic and Nav2

The new route test uses worlds/bench.sdf, config/nav_lab.yaml and the bench scripts. The SDF is a separate simulation model using the project chassis, wheel and caster dimensions. Its differential drive receives velocity commands from the Nav2 controller. The bridge sends the simulation clock and Gazebo pose odometry back to ROS. The client broadcasts odom to base_link and publishes a known occupancy grid at 5 cm resolution. Both Nav2 costmaps inflate the same fixed obstacle. NavFn plans once with A* and Regulated Pure Pursuit follows the path. A separate process starts a fresh world for each goal.

From this package in the existing Ubuntu-24.04 WSL distribution, run

```bash
for route in run north south; do
  bash bench/launch_lab.sh "$route" || exit 1
done
```

The existing user overlay is in ~/.local/share/snehil-sim. To recreate it on the same Ubuntu base with ROS Jazzy and signed APT sources, run bash bench/prepare_ros.sh then bash bench/overlay.sh. The scripts use a private index and extract dependencies locally. No system package installation is needed. The launch script uses local ROS discovery, a separate domain and a private Gazebo partition. Run only on an isolated simulation machine. Logs are in ~/.local/share/snehil-sim/logs.

| Goal in metres | Plan | Travel | Final error | Minimum margin | Simulated time |
| --- | ---: | ---: | ---: | ---: | ---: |
| 3, 0 | 4.65 m | 4.56 m | 8.6 cm | 0.53 m | 17.19 s |
| 3, 0.75 | 4.04 m | 3.97 m | 8.1 cm | 0.55 m | 15.31 s |
| 3, −0.75 | 4.17 m | 4.04 m | 6.1 cm | 0.61 m | 15.44 s |

These are individual runs. The original centre pilot (gazebo_results.json) stopped 16.2 cm away using a 15 cm controller tolerance. After tightening the tolerance to 7.5 cm, all three runs met the separate 15 cm settled-error test. The final reports are gazebo_run.json, gazebo_north.json and gazebo_south.json. Each records the plan, timestamps and full trajectory through 0.65 s of settling. Margin is sampled centre-to-box distance minus a 34 cm circular footprint. It cannot rule out contacts between samples. Ground-truth pose and a static map bypass SLAM, localization drift and perception. There is no behavior-tree recovery or dynamic avoidance test in this scene.

## Grid tests

From bench, python navigation.py runs 120 grid simulations. Breadth-first search replans with sensor range three cells. Map registration shifts one cell with probability 0, 0.15 or 0.35. A near-field guard stops attempted static-wall entries. A moving obstacle occupying the current cell counts as a collision. Map error is the symmetric difference between estimated and true wall sets divided by grid size. Unexplored walls count as misses. Length is in cells. No metric SLAM accuracy is implied. Two collisions remain visible in navigation.json.
