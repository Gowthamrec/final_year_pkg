#!/usr/bin/env python3
"""
scan_filter_node.py
-------------------
Subscribes to /scan_raw (full 360° RPLidar scan) and republishes
to /scan with only the front 180° kept (angles -π/2 to +π/2).
Readings outside that range are set to inf (treated as no obstacle).
"""

import math
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan


class ScanFilterNode(Node):
    def __init__(self):
        super().__init__('scan_filter_node')
        self.declare_parameter('lower_angle', -math.pi / 2)  # -90° (right)
        self.declare_parameter('upper_angle',   math.pi / 2)  # +90° (left)

        self.lower = self.get_parameter('lower_angle').value
        self.upper = self.get_parameter('upper_angle').value

        self.sub = self.create_subscription(
            LaserScan, '/scan_raw', self._callback, 10)
        self.pub = self.create_publisher(LaserScan, '/scan', 10)

        self.get_logger().info(
            f'Scan filter active: keeping {math.degrees(self.lower):.0f}\u00b0 '
            f'to {math.degrees(self.upper):.0f}\u00b0')

    def _callback(self, msg: LaserScan):
        filtered = LaserScan()
        filtered.header = msg.header
        filtered.angle_min = msg.angle_min
        filtered.angle_max = msg.angle_max
        filtered.angle_increment = msg.angle_increment
        filtered.time_increment = msg.time_increment
        filtered.scan_time = msg.scan_time
        filtered.range_min = msg.range_min
        filtered.range_max = msg.range_max

        ranges = list(msg.ranges)
        intensities = list(msg.intensities) if msg.intensities else []

        for i, r in enumerate(ranges):
            angle = msg.angle_min + i * msg.angle_increment
            if angle < self.lower or angle > self.upper:
                ranges[i] = float('inf')
                if intensities:
                    intensities[i] = 0.0

        filtered.ranges = ranges
        filtered.intensities = intensities
        self.pub.publish(filtered)


def main(args=None):
    rclpy.init(args=args)
    node = ScanFilterNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
