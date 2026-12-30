#!/usr/bin/env bash
set -eo pipefail
base="$HOME/.local/share/snehil-sim"
mkdir -p "$base/lists/partial" "$base/debs/partial"
cd "$base"
cat /etc/apt/sources.list.d/ros2.list > ros.list
cfg=(-o Dir::Etc::sourcelist="$base/ros.list" -o Dir::Etc::sourceparts=- -o Dir::State::lists="$base/lists" -o Dir::Cache="$base" -o Acquire::Languages=none)
apt-get "${cfg[@]}" update
