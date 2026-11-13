import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node

def generate_launch_description():
    elevation_mapping_dir = get_package_share_directory('elevation_mapping')

    # 1. Include mapping.launch.py
    mapping_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(elevation_mapping_dir, 'launch', 'mapping.launch.py')
        )
    )

    # 2. Include traversability.launch.py
    traversability_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(elevation_mapping_dir, 'launch', 'traversability.launch.py')
        )
    )

    # 3. Node for grid_map_to_costmap_node
    grid_map_to_costmap = Node(
        package='elevation_mapping',
        executable='grid_map_to_costmap_node',
        name='grid_map_to_costmap_node',
        output='screen',
        parameters=[{'use_sim_time': True},{'robot_radius': 0.90}]
    )

    return LaunchDescription([
        mapping_launch,
        traversability_launch,
        grid_map_to_costmap
    ])
