from launch import LaunchDescription
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
import os

def generate_launch_description():
    pkg_husky_description = get_package_share_directory('husky_description')
    
    ekf_config_path = os.path.join(pkg_husky_description, 'config', 'ekf.yaml')
    
    ekf_node = Node(
        package='robot_localization',
        executable='ekf_node',
        name='ekf_filter_node',
        output='screen',
        parameters=[ekf_config_path],
    )
    
    return LaunchDescription([
        ekf_node
    ])
