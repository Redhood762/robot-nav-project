"""Check the running default ROS simulation, including its published trajectory."""
import json
import math
from pathlib import Path
import time

import rclpy
from nav_msgs.msg import Odometry, Path as RosPath
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile
from std_msgs.msg import String
from visualization_msgs.msg import Marker


def main():
    route_file = Path(__file__).resolve().parents[1] / "ros/laundrybot_ws/test_route.json"
    waypoints = json.loads(route_file.read_text())["waypoints"]
    plan = waypoints + waypoints[-2::-1]
    rclpy.init()
    node = Node("check_virtual_route")
    history = {}
    marker_actions = set()
    latched = QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL)
    node.create_subscription(RosPath, "/laundrybot/route", lambda m: history.update(route=m), latched)
    node.create_subscription(RosPath, "/laundrybot/trail", lambda m: history.update(trail=m), latched)
    node.create_subscription(String, "/laundrybot/state", lambda m: history.update(state=m.data), latched)
    node.create_subscription(Marker, "/laundrybot/crossing", lambda m: marker_actions.add(m.action), 10)
    node.create_subscription(Odometry, "/odometry/filtered", lambda m: history.update(filtered=m), 10)
    deadline = time.monotonic() + 180
    try:
        while time.monotonic() < deadline:
            rclpy.spin_once(node, timeout_sec=0.25)
            if history.get("state") == "FINISHED" and "trail" in history:
                break
        assert history.get("state") == "FINISHED", "No terminal state received"
        assert {Marker.ADD, Marker.DELETE} <= marker_actions, "Scripted obstacle did not appear and clear"
        estimate = history.get("filtered")
        assert estimate is not None, "No EKF estimate received"
        assert (estimate.header.frame_id, estimate.child_frame_id) == ("odom", "base_link")
        publishers = node.get_publishers_info_by_topic("/odometry/filtered")
        assert any(p.node_name == "ekf_filter_node" for p in publishers), "Missing EKF publisher"
        nav_topics = dict(node.get_subscriber_names_and_types_by_node("laundrybot_navigation", "/"))
        assert "/odometry/filtered" in nav_topics and "/odom" not in nav_topics, nav_topics
        planned_positions = [(p.pose.position.x, p.pose.position.y) for p in history["route"].poses]
        assert planned_positions == [(wp["x"], wp["y"]) for wp in plan]
        trail = iter(history["trail"].poses)
        for wp in plan:
            assert any(math.hypot(p.pose.position.x - wp["x"], p.pose.position.y - wp["y"]) <= 0.19
                       for p in trail), f"Driven path missed {wp}"
        print("Verified EKF output and navigation input, outbound and return ROS paths, crossing, driven path and FINISHED.")
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
