#!/usr/bin/env bash
set -eo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [[ "${1:-}" == "--help" ]]; then
    echo "Usage: bash simulate.sh [rviz:=false] [crossing:=false] [return_home:=false] [route_file:=/absolute/path/route.json]"
    echo "For the portable simulation: python3 demo/simulate.py --help"
    exit 0
fi
if [[ ! -f /opt/ros/jazzy/setup.bash ]]; then
    echo "ROS 2 Jazzy is required for RViz. Run python3 demo/simulate.py for the terminal simulation." >&2
    exit 1
fi
source /opt/ros/jazzy/setup.bash
if ! ros2 pkg prefix robot_localization >/dev/null 2>&1; then
    echo "Install the simulation EKF dependency: sudo apt install ros-jazzy-robot-localization" >&2
    exit 1
fi
cd "$root/ros/laundrybot_ws"
if ! command -v colcon >/dev/null; then
    echo "Install python3-colcon-common-extensions to build this workspace." >&2
    exit 1
fi
colcon build --symlink-install --packages-up-to laundrybot_simulation --cmake-args -DBUILD_TESTING=OFF
source install/setup.bash
exec ros2 launch laundrybot_simulation simulation.launch.py "$@"
