import math

import rclpy
from geometry_msgs.msg import Quaternion, TransformStamped
from nav_msgs.msg import Odometry
from rclpy.node import Node
from sensor_msgs.msg import Imu
from std_msgs.msg import Int32MultiArray
from tf2_ros import TransformBroadcaster

from .drive import WheelGeometry, WheelOdometry, wrap


class OdometryNode(Node):
    def __init__(self):
        super().__init__("odometry_node")
        self.odom = WheelOdometry(WheelGeometry.from_node(self))
        self.imu_offset = self.imu_yaw = None
        self.previous_time = None
        self.linear = self.angular = 0.0
        self.publisher = self.create_publisher(Odometry, "/odom", 10)
        publish_tf = self.declare_parameter("publish_tf", True).value
        self.tf = TransformBroadcaster(self) if publish_tf else None
        self.create_subscription(Int32MultiArray, "/wheel_ticks", self.ticks, 10)
        self.create_subscription(Imu, "/imu/data", self.imu, 10)

    def imu(self, msg):
        q = msg.orientation
        yaw = math.atan2(2 * (q.w*q.z + q.x*q.y), 1 - 2 * (q.y*q.y + q.z*q.z))
        if self.imu_offset is None:
            self.imu_offset = yaw - self.odom.theta
        self.imu_yaw = wrap(yaw - self.imu_offset)

    def ticks(self, msg):
        if len(msg.data) < 2:
            return
        now = self.get_clock().now()
        distance, angle = self.odom.update(*msg.data[:2], imu_yaw=self.imu_yaw)
        if self.previous_time is not None:
            dt = (now - self.previous_time).nanoseconds / 1e9
            if dt > 0:
                self.linear, self.angular = distance / dt, angle / dt
        self.previous_time = now
        self.publish_odometry(now)

    def publish_odometry(self, stamp):
        msg = Odometry()
        msg.header.stamp = stamp.to_msg()
        msg.header.frame_id = "odom"
        msg.child_frame_id = "base_link"
        msg.pose.pose.position.x = self.odom.x
        msg.pose.pose.position.y = self.odom.y
        msg.pose.pose.orientation = Quaternion(z=math.sin(self.odom.theta / 2),
                                               w=math.cos(self.odom.theta / 2))
        msg.twist.twist.linear.x = self.linear
        msg.twist.twist.angular.z = self.angular
        for index, variance in zip((0, 7, 14, 21, 28, 35), (0.01, 0.01, 1.0, 1.0, 1.0, 0.05)):
            msg.pose.covariance[index] = variance
            msg.twist.covariance[index] = variance
        self.publisher.publish(msg)
        if self.tf is None:
            return
        tf = TransformStamped()
        tf.header = msg.header
        tf.child_frame_id = msg.child_frame_id
        tf.transform.translation.x = self.odom.x
        tf.transform.translation.y = self.odom.y
        tf.transform.rotation = msg.pose.pose.orientation
        self.tf.sendTransform(tf)


def main(args=None):
    rclpy.init(args=args)
    node = OdometryNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
