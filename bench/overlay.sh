#!/usr/bin/env bash
# Build a user-local overlay from packages verified with Ubuntu and ROS signing keys.
set -eo pipefail
base="$HOME/.local/share/snehil-sim"
cd "$base"
mkdir -p sources root
cp /etc/apt/sources.list.d/ubuntu.sources sources/
cp ros.list sources/
cfg=(-o Dir::Etc::sourcelist=/dev/null -o Dir::Etc::sourceparts="$base/sources" -o Dir::State::lists="$base/lists" -o Dir::Cache="$base" -o Dir::Cache::archives="$base/debs" -o Acquire::Languages=none -o Acquire::Retries=2)
if [ ! -e ready ]; then
 apt-get "${cfg[@]}" update > update.log
 touch ready
fi
packages=(ros-jazzy-ros-gz-bridge ros-jazzy-gz-sim-vendor ros-jazzy-gz-tools-vendor ros-jazzy-nav2-navfn-planner ros-jazzy-nav2-planner ros-jazzy-nav2-map-server ros-jazzy-nav2-controller ros-jazzy-nav2-regulated-pure-pursuit-controller)
apt-get "${cfg[@]}" --no-install-recommends --download-only -y --print-uris install "${packages[@]}" >plan
grep 'Need to get' plan || true
cd debs
awk '/^\x27http/ {split($2,a,"_"); print a[1]}' ../plan | xargs -n 12 -P 5 apt-get "${cfg[@]}" download > ../download.log
cd ..
for pkg in debs/*.deb; do dpkg-deb -x "$pkg" root; done
du -sh debs root
