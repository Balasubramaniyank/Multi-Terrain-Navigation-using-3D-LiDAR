import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    # Path to your parameter file
    config_path = os.path.join(
        get_package_share_directory('elevation_mapping'), # <--- Change this!
        'config',
        'robot_elevation_params.yaml'
    )

    return LaunchDescription([
        Node(
            package='elevation_mapping',
            executable='elevation_mapping',
            name='elevation_mapping',
            output='screen',
            parameters=[config_path,
                        {"use_sim_time": False}]
        )
    ])