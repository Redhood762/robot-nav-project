from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    share = Path(get_package_share_directory("laundrybot_simulation"))
    nav = Path(get_package_share_directory("laundrybot_navigation"))
    model = (share / "model/laundrybot.urdf").read_text()
    return LaunchDescription([
        DeclareLaunchArgument("route_file", default_value=str(nav / "routes/test_route.json")),
        DeclareLaunchArgument("return_home", default_value="true", description="Retrace the outbound route home"),
        DeclareLaunchArgument("rviz", default_value="true"),
        DeclareLaunchArgument("crossing", default_value="true", description="Show a scripted three-second obstacle"),
        Node(package="laundrybot_simulation", executable="simulated_crossing", output="screen",
             parameters=[{"enabled": ParameterValue(LaunchConfiguration("crossing"), value_type=bool)}]),
        Node(package="laundrybot_localization", executable="dummy_encoder", output="screen"),
        Node(package="laundrybot_localization", executable="odometry_node", output="screen",
             parameters=[{"publish_tf": False}]),
        Node(package="robot_localization", executable="ekf_node", name="ekf_filter_node",
             output="screen", parameters=[str(share / "config/ekf_wheels.yaml")]),
        Node(package="laundrybot_navigation", executable="navigation_node", output="screen",
             remappings=[("/cmd_vel", "/laundrybot/planned_cmd_vel"), ("/odom", "/odometry/filtered")],
             parameters=[{
                 "route_file": ParameterValue(LaunchConfiguration("route_file"), value_type=str),
                 "return_home": ParameterValue(LaunchConfiguration("return_home"), value_type=bool),
             }]),
        Node(package="robot_state_publisher", executable="robot_state_publisher",
             parameters=[{"robot_description": ParameterValue(model, value_type=str)}]),
        Node(package="rviz2", executable="rviz2", name="rviz2", arguments=["-d", str(share / "config/simulation.rviz")],
             condition=IfCondition(LaunchConfiguration("rviz")), output="screen"),
    ])
