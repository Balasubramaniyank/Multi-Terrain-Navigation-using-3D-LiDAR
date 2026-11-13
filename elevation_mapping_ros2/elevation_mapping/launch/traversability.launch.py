import os
from launch import LaunchDescription
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    # Path to your filter yaml file
    filter_config_path = os.path.join(
        get_package_share_directory('elevation_mapping'),
        'config',
        'traversability_filters.yaml'
    )

    return LaunchDescription([
        Node(
            package='grid_map_demos',
            executable='filters_demo',
            name='grid_map_filter_demo',
            output='screen',
            parameters=[filter_config_path]
        )
    ])