from ament_index_python import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import ExecuteProcess ,TimerAction,SetEnvironmentVariable
from launch.substitutions import Command, FindExecutable, PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare
import os
import xacro


def generate_launch_description():

    
    world_pkg = get_package_share_directory('simulation_world')
    world_paths = os.path.join(world_pkg, 'models')
    robot_path='/home/arz-1028/lidar_nav_ws/src'

    gz_resource_path = f"{robot_path}:{world_paths}"

    gazebo_resource_path = SetEnvironmentVariable(
        name='GZ_SIM_RESOURCE_PATH',
        value=gz_resource_path
    )

    world_path = os.path.join(
        os.getenv('HOME'),
        'lidar_nav_ws',
        'src',
        'simulation_world',
        'world',
        'inspection.world',
    )

    

    gazebo_launch = ExecuteProcess(
            cmd=['gz', 'sim','-r',world_path],
            output='screen'
        )

    return LaunchDescription([

        gazebo_resource_path,
        gazebo_launch

    ])