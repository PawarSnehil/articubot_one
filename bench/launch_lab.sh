#!/usr/bin/env bash
set -eo pipefail
ulimit -c 0
cd "$(dirname "$0")"
source ros_env.sh
export PYTHONPATH=$(find "$prefix/opt" -name python -type d |paste -sd:):$PYTHONPATH
export ROS_LOG_DIR="$HOME/.local/share/snehil-sim/logs"
mkdir -p "$ROS_LOG_DIR"
work=$(mktemp -d "$ROS_LOG_DIR/test-XXXXXX")
echo "Logs at $work"
export GZ_PARTITION="lab_$$_local"
export ROS_DOMAIN_ID=$((100+$$%20))
export OPENBLAS_NUM_THREADS=1
pids=()
start() {
    file="$1"
    shift
    "$@" >"$work/$file.log" 2>&1 &
    pids+=("$!")
}
stop() {
    kill -TERM "${pids[@]}" 2>/dev/null || true
    sleep .4
    for pid in "${pids[@]}"; do
        if kill -0 "$pid" 2>/dev/null; then kill -KILL "$pid" 2>/dev/null || true; fi
    done
    wait || true
}
trap stop EXIT
python3 -c 'import json,yaml;print(yaml.safe_dump(json.loads(json.dumps(yaml.safe_load(open("../config/nav_lab.yaml"))))))' >"$work/config.yaml"
start gz python3 -u gazebo.py
start bridge "$prefix/lib/ros_gz_bridge/parameter_bridge" '/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock' '/odom@nav_msgs/msg/Odometry[gz.msgs.Odometry' '/cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist'
start planner "$prefix/lib/nav2_planner/planner_server" --ros-args --params-file "$work/config.yaml"
start controller "$prefix/lib/nav2_controller/controller_server" --ros-args --params-file "$work/config.yaml"
if [ "${1:-}" = probe ]; then
 sleep 6
 ros2 topic list --no-daemon
 timeout 4 ros2 topic echo --once /odom nav_msgs/msg/Odometry |head -12 || true
else
 python3 -u navigate.py "${1:-run}" && exit 0
fi
for f in "$work"/*.log; do echo "$f";tail -10 "$f"; done
[ "${1:-}" = probe ]
