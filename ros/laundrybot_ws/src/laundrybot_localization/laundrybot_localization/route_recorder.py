import math
import json
import os
import time

import rclpy
from rclpy.node import Node

from std_msgs.msg import Int32MultiArray
from std_msgs.msg import Int32

from sensor_msgs.msg import Imu

from geometry_msgs.msg import PoseWithCovarianceStamped


from .drive import WheelGeometry


class RouteRecorder(Node):

    def __init__(self):

        super().__init__('route_recorder')

        wheels = WheelGeometry.from_node(self)
        self.wheel_diameter = wheels.diameter
        self.wheel_base = wheels.base
        self.ticks_per_revolution = wheels.ticks_per_revolution

        self.record_frequency = 20.0

        self.route_directory = os.path.expanduser(
            '~/laundobot_routes'
        )

        self.minimum_sample_distance = 0.05

        self.aruco_cooldown = 2.0

        self.left_ticks = 0
        self.right_ticks = 0

        self.previous_left_ticks = None
        self.previous_right_ticks = None

        self.imu_yaw = 0.0
        self.imu_received = False

        self.x = 0.0
        self.y = 0.0
        self.yaw = 0.0

        self.recording = False

        self.start_time = None

        self.last_sample_x = 0.0
        self.last_sample_y = 0.0

        self.latest_marker_id = None
        self.last_recorded_marker_id = None
        self.last_aruco_time = 0.0

        self.samples = []
        self.aruco_waypoints = []

        self.encoder_subscription = self.create_subscription(
            Int32MultiArray,
            '/wheel_ticks',
            self.encoder_callback,
            10
        )

        self.imu_subscription = self.create_subscription(
            Imu,
            '/imu/data',
            self.imu_callback,
            10
        )

        self.aruco_pose_subscription = self.create_subscription(
            PoseWithCovarianceStamped,
            '/aruco/robot_pose',
            self.aruco_pose_callback,
            10
        )

        self.aruco_id_subscription = self.create_subscription(
            Int32,
            '/aruco/marker_id',
            self.aruco_id_callback,
            10
        )

        self.timer = self.create_timer(
            1.0 / self.record_frequency,
            self.record_sample
        )

        self.get_logger().info(
            '========================================'
        )

        self.get_logger().info(
            'Laundobot Route Recorder'
        )

        self.get_logger().info(
            '========================================'
        )

        self.get_logger().info(
            'Waiting for encoder + IMU data...'
        )


    def encoder_callback(self, msg):

        if len(msg.data) < 2:

            self.get_logger().warning(
                'Expected [left_ticks, right_ticks]'
            )

            return

        self.left_ticks = msg.data[0]
        self.right_ticks = msg.data[1]


    def imu_callback(self, msg):

        q = msg.orientation

        sin_yaw = 2.0 * (
            q.w * q.z +
            q.x * q.y
        )

        cos_yaw = 1.0 - 2.0 * (
            q.y * q.y +
            q.z * q.z
        )

        self.imu_yaw = math.atan2(
            sin_yaw,
            cos_yaw
        )

        self.imu_received = True


    def aruco_id_callback(self, msg):

        self.latest_marker_id = msg.data


    def aruco_pose_callback(self, msg):

        if not self.recording:
            return

        if self.latest_marker_id is None:
            return

        marker_id = self.latest_marker_id

        current_time = time.time()

        if marker_id == self.last_recorded_marker_id:

            if (
                current_time - self.last_aruco_time
                < self.aruco_cooldown
            ):
                return

        marker_x = msg.pose.pose.position.x
        marker_y = msg.pose.pose.position.y

        q = msg.pose.pose.orientation

        marker_yaw = math.atan2(
            2.0 * (
                q.w * q.z +
                q.x * q.y
            ),
            1.0 - 2.0 * (
                q.y * q.y +
                q.z * q.z
            )
        )

        waypoint = {
            'marker_id': marker_id,

            't': self.elapsed_time(),

            'x': marker_x,
            'y': marker_y,
            'theta': marker_yaw
        }

        self.aruco_waypoints.append(waypoint)

        self.last_recorded_marker_id = marker_id
        self.last_aruco_time = current_time

        self.get_logger().info(
            f'ArUco waypoint recorded: '
            f'ID={marker_id} '
            f'x={marker_x:.3f} '
            f'y={marker_y:.3f} '
            f'theta={math.degrees(marker_yaw):.1f}°'
        )


    def record_sample(self):

        if not self.recording:
            return

        if not self.imu_received:
            return

        if self.previous_left_ticks is None:

            self.previous_left_ticks = self.left_ticks
            self.previous_right_ticks = self.right_ticks

            return

        delta_left_ticks = (
            self.left_ticks -
            self.previous_left_ticks
        )

        delta_right_ticks = (
            self.right_ticks -
            self.previous_right_ticks
        )

        self.previous_left_ticks = self.left_ticks
        self.previous_right_ticks = self.right_ticks

        distance_per_tick = (
            math.pi * self.wheel_diameter
        ) / self.ticks_per_revolution

        left_distance = (
            delta_left_ticks *
            distance_per_tick
        )

        right_distance = (
            delta_right_ticks *
            distance_per_tick
        )

        delta_distance = (
            left_distance +
            right_distance
        ) / 2.0

        self.yaw = self.imu_yaw

        self.x += (
            delta_distance *
            math.cos(self.yaw)
        )

        self.y += (
            delta_distance *
            math.sin(self.yaw)
        )

        displacement = math.sqrt(
            (self.x - self.last_sample_x) ** 2 +
            (self.y - self.last_sample_y) ** 2
        )

        if displacement < self.minimum_sample_distance:
            return

        self.last_sample_x = self.x
        self.last_sample_y = self.y

        sample = {
            't': self.elapsed_time(),

            'x': self.x,
            'y': self.y,
            'theta': self.yaw,

            'left_ticks': self.left_ticks,
            'right_ticks': self.right_ticks,

            'imu_yaw': self.imu_yaw
        }

        self.samples.append(sample)


    def start_recording(self):

        self.samples = []
        self.aruco_waypoints = []

        self.x = 0.0
        self.y = 0.0

        self.last_sample_x = 0.0
        self.last_sample_y = 0.0

        self.start_time = time.time()

        self.previous_left_ticks = self.left_ticks
        self.previous_right_ticks = self.right_ticks

        self.yaw = self.imu_yaw

        self.recording = True

        self.get_logger().info(
            '========================================'
        )

        self.get_logger().info(
            'ROUTE RECORDING STARTED'
        )

        self.get_logger().info(
            '========================================'
        )


    def stop_recording(self):

        if not self.recording:
            return

        self.recording = False

        self.get_logger().info(
            'Route recording stopped.'
        )

        self.save_route()


    def save_route(self):

        if len(self.samples) == 0:

            self.get_logger().error(
                'No route samples were recorded.'
            )

            return

        route_distance = 0.0

        previous_x = self.samples[0]['x']
        previous_y = self.samples[0]['y']

        for sample in self.samples[1:]:

            dx = sample['x'] - previous_x
            dy = sample['y'] - previous_y

            route_distance += math.sqrt(
                dx * dx + dy * dy
            )

            previous_x = sample['x']
            previous_y = sample['y']

        waypoints = []

        cumulative_distance = 0.0

        previous_x = None
        previous_y = None

        for sample in self.samples:

            if previous_x is not None:

                dx = sample['x'] - previous_x
                dy = sample['y'] - previous_y

                cumulative_distance += math.sqrt(
                    dx * dx + dy * dy
                )

            waypoint = {
                'x': sample['x'],
                'y': sample['y'],
                'theta': sample['theta'],
                'distance': cumulative_distance
            }

            waypoints.append(waypoint)

            previous_x = sample['x']
            previous_y = sample['y']

        route = {

            'route_id':
                time.strftime('route_%Y%m%d_%H%M%S'),

            'route_name':
                'Laundobot Demo Route',

            'robot': {
                'wheel_diameter':
                    self.wheel_diameter,

                'wheel_base':
                    self.wheel_base,

                'ticks_per_revolution':
                    self.ticks_per_revolution
            },

            'recording': {
                'duration':
                    self.elapsed_time(),

                'distance':
                    route_distance,

                'sample_count':
                    len(self.samples)
            },

            'waypoints': waypoints,

            'aruco_waypoints':
                self.aruco_waypoints,

            'samples':
                self.samples
        }

        os.makedirs(
            self.route_directory,
            exist_ok=True
        )

        filename = (
            'route_' +
            time.strftime('%Y%m%d_%H%M%S') +
            '.json'
        )

        filepath = os.path.join(
            self.route_directory,
            filename
        )

        with open(
            filepath,
            'w'
        ) as file:

            json.dump(
                route,
                file,
                indent=4
            )

        self.get_logger().info(
            '========================================'
        )

        self.get_logger().info(
            f'ROUTE SAVED: {filepath}'
        )

        self.get_logger().info(
            f'Distance: {route_distance:.2f} m'
        )

        self.get_logger().info(
            f'Waypoints: {len(waypoints)}'
        )

        self.get_logger().info(
            f'ArUco markers: '
            f'{len(self.aruco_waypoints)}'
        )

        self.get_logger().info(
            '========================================'
        )


    def elapsed_time(self):

        if self.start_time is None:
            return 0.0

        return time.time() - self.start_time


def main(args=None):

    rclpy.init(args=args)

    recorder = RouteRecorder()


    recorder.start_recording()

    try:

        rclpy.spin(recorder)

    except KeyboardInterrupt:

        recorder.get_logger().info(
            'Stopping recorder...'
        )

    finally:

        recorder.stop_recording()

        recorder.destroy_node()

        rclpy.shutdown()


if __name__ == '__main__':
    main()
