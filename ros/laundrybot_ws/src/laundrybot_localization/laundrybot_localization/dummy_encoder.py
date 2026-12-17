import rclpy
from geometry_msgs.msg import Twist
from rclpy.node import Node
from std_msgs.msg import Int32MultiArray

from .drive import EncoderModel, WheelGeometry


class DummyEncoder(Node):
    def __init__(self):
        super().__init__("dummy_encoder")
        self.encoder = EncoderModel(WheelGeometry.from_node(self))
        self.linear = self.angular = 0.0
        self.previous_time = self.get_clock().now()
        self.publisher = self.create_publisher(Int32MultiArray, "/wheel_ticks", 10)
        self.create_subscription(Twist, "/cmd_vel", self.set_command, 10)
        self.create_timer(0.05, self.publish_ticks)

    def set_command(self, msg):
        self.linear, self.angular = msg.linear.x, msg.angular.z

    def publish_ticks(self):
        now = self.get_clock().now()
        dt = (now - self.previous_time).nanoseconds / 1e9
        self.previous_time = now
        ticks = self.encoder.advance(self.linear, self.angular, max(dt, 0.0))
        self.publisher.publish(Int32MultiArray(data=list(ticks)))


def main(args=None):
    rclpy.init(args=args)
    node = DummyEncoder()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
