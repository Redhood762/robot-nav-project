import math
import traceback
import rclpy
from rclpy.node import Node

from geometry_msgs.msg import PoseStamped
from geometry_msgs.msg import PoseWithCovarianceStamped
from std_msgs.msg import Int32

from tf2_ros import Buffer, TransformListener
from tf2_geometry_msgs import do_transform_pose_stamped


class ArucoLocalization(Node):

    def __init__(self):
        super().__init__('aruco_localization')

        self.get_logger().info(
            "ArUco localization node started."
        )

        self.tf_buffer = Buffer()

        self.tf_listener = TransformListener(
            self.tf_buffer,
            self
        )

        self.pose_subscription = self.create_subscription(
            PoseStamped,
            '/aruco/pose',
            self.pose_callback,
            10
        )

        self.marker_id_subscription = self.create_subscription(
            Int32,
            '/aruco/marker_id',
            self.marker_id_callback,
            10
        )

        self.latest_marker_id = None

        self.robot_pose_publisher = self.create_publisher(
            PoseWithCovarianceStamped,
            '/aruco/robot_pose',
            10
        )

        self.marker_positions = {
            0: (0.0, 0.0, 0.0),
            1: (5.0, 0.0, 0.0),
            2: (5.0, 1.0, math.pi / 2.0),
            3: (5.0, 3.0, math.pi / 2.0),
            4: (4.0, 3.0, math.pi),
            5: (2.0, 3.0, math.pi),
            6: (2.0, 2.0, -math.pi / 2.0),
        }


    def marker_id_callback(self, msg):

        self.latest_marker_id = msg.data

        self.get_logger().info(
            f"Detected marker ID: {self.latest_marker_id}"
        )


    def pose_callback(self, msg):

        if self.latest_marker_id is None:

            self.get_logger().warning(
                "Received ArUco pose but no marker ID is available."
            )

            return

        marker_id = self.latest_marker_id

        if marker_id not in self.marker_positions:

            self.get_logger().warning(
                f"Unknown ArUco marker ID: {marker_id}"
            )

            return

        try:

            transform = self.tf_buffer.lookup_transform(
                'base_link',
                msg.header.frame_id,
                rclpy.time.Time()
            )

            marker_in_base = do_transform_pose_stamped(msg, transform)

        except Exception as e:

            self.get_logger().error(f"Could not transform ArUco pose: {e}")

            self.get_logger().error(traceback.format_exc())

            return

        marker_x = marker_in_base.pose.position.x
        marker_y = marker_in_base.pose.position.y

        q = marker_in_base.pose.orientation

        marker_theta = math.atan2(
            2.0 * (
                q.w * q.z +
                q.x * q.y
            ),
            1.0 - 2.0 * (
                q.y * q.y +
                q.z * q.z
            )
        )

        map_x, map_y, map_theta = (
            self.marker_positions[marker_id]
        )

        robot_theta = (
            map_theta - marker_theta
        )

        robot_theta = math.atan2(
            math.sin(robot_theta),
            math.cos(robot_theta)
        )

        cos_theta = math.cos(robot_theta)
        sin_theta = math.sin(robot_theta)

        rotated_marker_x = (
            cos_theta * marker_x
            - sin_theta * marker_y
        )

        rotated_marker_y = (
            sin_theta * marker_x
            + cos_theta * marker_y
        )

        robot_x = (
            map_x - rotated_marker_x
        )

        robot_y = (
            map_y - rotated_marker_y
        )

        robot_pose = PoseWithCovarianceStamped()

        robot_pose.header.stamp = (
            self.get_clock().now().to_msg()
        )

        robot_pose.header.frame_id = 'map'

        robot_pose.pose.covariance = [
            0.04, 0.0,  0.0,  0.0, 0.0, 0.0,
            0.0,  0.04, 0.0,  0.0, 0.0, 0.0,
            0.0,  0.0,  1.0,  0.0, 0.0, 0.0,
            0.0,  0.0,  0.0,  1.0, 0.0, 0.0,
            0.0,  0.0,  0.0,  0.0, 1.0, 0.0,
            0.0,  0.0,  0.0,  0.0, 0.0, 0.02
        ]

        robot_pose.pose.pose.position.x = robot_x
        robot_pose.pose.pose.position.y = robot_y
        robot_pose.pose.pose.position.z = 0.0

        robot_pose.pose.pose.orientation.x = 0.0
        robot_pose.pose.pose.orientation.y = 0.0

        robot_pose.pose.pose.orientation.z = math.sin(
            robot_theta / 2.0
        )

        robot_pose.pose.pose.orientation.w = math.cos(
            robot_theta / 2.0
        )

        self.robot_pose_publisher.publish(
            robot_pose
        )

        self.get_logger().info(
            f"Marker {marker_id} -> "
            f"Robot x={robot_x:.3f}, "
            f"y={robot_y:.3f}, "
            f"theta={math.degrees(robot_theta):.1f}°"
        )


def main(args=None):

    rclpy.init(args=args)

    node = ArucoLocalization()

    try:
        rclpy.spin(node)

    except KeyboardInterrupt:
        pass

    node.destroy_node()

    rclpy.shutdown()


if __name__ == '__main__':
    main()
