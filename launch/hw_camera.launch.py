#!/usr/bin/env python3
"""
hw_camera.launch.py
-------------------
Launches USB webcam driver → publishes /image_raw.
Then republishes as /image so all vision nodes use it.
Also runs YOLOv8 object detection on the camera feed.

Publishes:
  /camera/image_raw  (raw from driver)
  /image             (unified topic for all vision nodes)
  /detections        (detected objects as JSON)
  /object_detection/image (annotated image with bounding boxes)

Standalone test:
  ros2 launch final_year_pkg hw_camera.launch.py
  ros2 topic echo /detections
"""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():

    device_arg = DeclareLaunchArgument(
        'camera_device',
        default_value='/dev/video2',
        description='Video device for USB webcam'
    )
    width_arg = DeclareLaunchArgument(
        'image_width',
        default_value='640',
        description='Camera image width'
    )
    height_arg = DeclareLaunchArgument(
        'image_height',
        default_value='480',
        description='Camera image height'
    )
    fps_arg = DeclareLaunchArgument(
        'framerate',
        default_value='30.0',
        description='Camera framerate'
    )
    
    enable_detection_arg = DeclareLaunchArgument(
        'enable_object_detection',
        default_value='true',
        description='Enable YOLOv8 object detection'
    )
    
    model_path_arg = DeclareLaunchArgument(
        'yolo_model',
        default_value='yolov8n.pt',
        description='Path to YOLO model (yolov8n.pt, yolov8s.pt, yolov8m.pt, etc.)'
    )
    
    confidence_arg = DeclareLaunchArgument(
        'detection_confidence',
        default_value='0.5',
        description='YOLO confidence threshold (0.0-1.0)'
    )

    # USB webcam driver node
    usb_cam_node = Node(
        package='usb_cam',
        executable='usb_cam_node_exe',
        name='usb_cam',
        output='screen',
        parameters=[{
            'video_device': LaunchConfiguration('camera_device'),
            'image_width': LaunchConfiguration('image_width'),
            'image_height': LaunchConfiguration('image_height'),
            'framerate': LaunchConfiguration('framerate'),
            'camera_frame_id': 'camera_link',
            'camera_info_url': '',
            'pixel_format': 'yuyv',
            'camera_name': 'usb_cam',
            'io_method': 'mmap',
        }],
        remappings=[
            ('/image_raw', '/camera/image_raw'),
        ]
    )

    # Relay: /camera/image_raw → /image  (unified topic for all vision nodes)
    image_relay = Node(
        package='topic_tools',
        executable='relay',
        name='camera_image_relay',
        output='screen',
        arguments=['/camera/image_raw', '/image'],
    )

    # YOLOv8 Object Detection Node
    object_detection = Node(
        package='final_year_pkg',
        executable='object_detection_node.py',
        name='object_detection_node',
        output='screen',
        condition=IfCondition(LaunchConfiguration('enable_object_detection')),
        parameters=[{
            'camera_topic': '/image',
            'model_path': LaunchConfiguration('yolo_model'),
            'confidence_threshold': LaunchConfiguration('detection_confidence'),
            'enable_visualization': True,
        }]
    )

    return LaunchDescription([
        device_arg,
        width_arg,
        height_arg,
        fps_arg,
        enable_detection_arg,
        model_path_arg,
        confidence_arg,
        usb_cam_node,
        image_relay,
        object_detection,
    ])