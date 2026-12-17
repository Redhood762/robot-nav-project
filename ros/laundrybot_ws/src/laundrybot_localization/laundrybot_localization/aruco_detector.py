import cv2
import numpy as np
import rclpy

from rclpy.node import Node

from sensor_msgs.msg import Image
from geometry_msgs.msg import PoseStamped

from cv_bridge import CvBridge
from scipy.spatial.transform import Rotation
from std_msgs.msg import Int32

class ArucoDetector(Node):

    def __init__(self):
        super().__init__('aruco_detector')

        self.get_logger().info("ArUco detector started.")

        self.bridge = CvBridge()

        self.declare_parameter('marker_size', 0.10)

        # Example intrinsics. Calibrate the mounted camera before estimating metric poses.
        self.camera_matrix = np.array([
            [600.0,   0.0, 320.0],
            [  0.0, 600.0, 240.0],
            [  0.0,   0.0,   1.0]
        ], dtype=np.float64)

        self.distortion_coefficients = np.zeros(
            (5, 1),
            dtype=np.float64
        )

        self.marker_size = self.get_parameter(
            'marker_size'
        ).value

        self.image_subscription = self.create_subscription(
            Image,
            '/camera/image_raw',
            self.image_callback,
            10
        )

        self.pose_publisher = self.create_publisher(
            PoseStamped,
            '/aruco/pose',
            10
        )
        self.marker_id_publisher = self.create_publisher(
             Int32,
            '/aruco/marker_id',
            10
        )

        self.aruco_dictionary = cv2.aruco.getPredefinedDictionary(
            cv2.aruco.DICT_4X4_50
        )

        if hasattr(cv2.aruco, "ArucoDetector"):
            self.detect_markers = cv2.aruco.ArucoDetector(self.aruco_dictionary).detectMarkers
        else:
            self.detect_markers = lambda frame: cv2.aruco.detectMarkers(frame, self.aruco_dictionary)

    def image_callback(self, msg):

        try:
            frame = self.bridge.imgmsg_to_cv2(
                msg,
                desired_encoding='bgr8'
            )
        except Exception as e:
            self.get_logger().error(
                f"Could not convert image: {e}"
            )
            return

        corners, ids, _ = self.detect_markers(frame)

        if ids is None:
            return

        for marker_corners, marker_id in zip(corners, ids):

            marker_id = int(marker_id[0])

            image_points = marker_corners.reshape(
                4, 2
            ).astype(np.float64)

            half_size = self.marker_size / 2.0

            object_points = np.array([
                [-half_size,  half_size, 0.0],
                [ half_size,  half_size, 0.0],
                [ half_size, -half_size, 0.0],
                [-half_size, -half_size, 0.0]
            ], dtype=np.float64)

            success, rotation_vector, translation_vector = (
                cv2.solvePnP(
                    object_points,
                    image_points,
                    self.camera_matrix,
                    self.distortion_coefficients,
                    flags=cv2.SOLVEPNP_IPPE_SQUARE
                )
            )

            if not success:
                self.get_logger().warning(
                    f"Could not estimate pose for marker {marker_id}"
                )
                continue

            x = float(translation_vector[0][0])
            y = float(translation_vector[1][0])
            z = float(translation_vector[2][0])

            self.get_logger().info(
                f"Marker {marker_id}: "
                f"x={x:.3f} "
                f"y={y:.3f} "
                f"z={z:.3f}"
            )

            pose = PoseStamped()

            pose.header = msg.header

            pose.header.frame_id = 'camera_link'

            pose.pose.position.x = x
            pose.pose.position.y = y
            pose.pose.position.z = z

            rotation_matrix, _ = cv2.Rodrigues(rotation_vector)

            rotation = Rotation.from_matrix(rotation_matrix)

            qx, qy, qz, qw = rotation.as_quat()

            pose.pose.orientation.x = float(qx)
            pose.pose.orientation.y = float(qy)
            pose.pose.orientation.z = float(qz)
            pose.pose.orientation.w = float(qw)
            marker_id_msg = Int32()
            marker_id_msg.data = marker_id

            self.marker_id_publisher.publish(marker_id_msg)

            self.pose_publisher.publish(pose)

            break


def main(args=None):

    rclpy.init(args=args)

    node = ArucoDetector()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass

    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
