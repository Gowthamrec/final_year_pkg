#!/usr/bin/env python3
"""
hw_lidar.launch.py
------------------
Launches the RPLidar hardware driver.
Publishes: /scan (sensor_msgs/LaserScan)

Standalone test:
  ros2 launch final_year_pkg hw_lidar.launch.py
  ros2 topic echo /scan
"""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():

    serial_port_arg = DeclareLaunchArgument(
        'serial_port',
        default_value='/dev/ttyUSB0',
        description='USB port for RPLidar'
    )
    baudrate_arg = DeclareLaunchArgument(
        'serial_baudrate',
        default_value='115200',
        description='Baud rate for RPLidar'
    )
    frame_id_arg = DeclareLaunchArgument(
        'lidar_frame',
        default_value='laser',
        description='TF frame id for LiDAR'
    )

    rplidar_node = Node(
        package='rplidar_ros',
        executable='rplidar_node',
        name='rplidar_node',
        output='screen',
        respawn=True,
        respawn_delay=3.0,
        parameters=[{
            'serial_port': LaunchConfiguration('serial_port'),
            'serial_baudrate': LaunchConfiguration('serial_baudrate'),
            'frame_id': LaunchConfiguration('lidar_frame'),
            'angle_compensate': True,
            'scan_mode': 'Standard',
        }],
        remappings=[
            ('scan', '/scan_raw'),  # publish full 360° to /scan_raw
        ]
    )

    # Crop scan to front 180°: -π/2 (-90°) to +π/2 (+90°)
    # Simple Python node — avoids laser_filters YAML parsing issues in ROS2
    scan_filter_node = Node(
        package='final_year_pkg',
        executable='scan_filter_node.py',
        name='scan_filter_node',
        output='screen',
        parameters=[{
            'lower_angle': -1.5708,
            'upper_angle':  1.5708,
        }],
    )

    return LaunchDescription([
        serial_port_arg,
        baudrate_arg,
        frame_id_arg,
        rplidar_node,
        scan_filter_node,
    ])
