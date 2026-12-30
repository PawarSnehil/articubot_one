#!/usr/bin/env bash
source /opt/ros/jazzy/setup.bash
root="$HOME/.local/share/snehil-sim/root"
prefix="$root/opt/ros/jazzy"
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST ROS_DOMAIN_ID=108 GZ_PARTITION=snehil_local_nav GZ_IP=127.0.0.1
export AMENT_PREFIX_PATH="$prefix:$AMENT_PREFIX_PATH"
export PYTHONPATH="$prefix/lib/python3.12/site-packages:$PYTHONPATH"
export LD_LIBRARY_PATH="$prefix/lib:$root/usr/lib/x86_64-linux-gnu:$root/usr/lib:$LD_LIBRARY_PATH"
export PATH="$prefix/bin:$root/usr/bin:$PATH"
for i in "$prefix"/opt/*; do
    export LD_LIBRARY_PATH="$i/lib:$LD_LIBRARY_PATH"
    export GZ_CONFIG_PATH="$i/share/gz:$GZ_CONFIG_PATH"
    export PATH="$i/bin:$PATH"
done
export GZ_SIM_SYSTEM_PLUGIN_PATH="$prefix/opt/gz_sim_vendor/lib/gz-sim-8/plugins"
export GZ_PHYSICS_ENGINE_PATH="$prefix/opt/gz_physics_vendor/lib/gz-physics-7/engine-plugins"
export GZ_SIM_PHYSICS_ENGINE_PATH="$GZ_PHYSICS_ENGINE_PATH"
export SDF_PATH="$prefix/opt/sdformat_vendor/share/sdformat14"
export PYTHONDONTWRITEBYTECODE=1
