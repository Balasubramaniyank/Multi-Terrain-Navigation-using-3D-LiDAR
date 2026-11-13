from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():

    use_sim_time = True

    return LaunchDescription([

        # Controller Server
        Node(
            package='nav2_controller',
            executable='controller_server',
            name='controller_server',
            output='screen',
            parameters=[
                '/home/arz-1028/multiTerrainNav_ws/src/ugv_nav4d_ros2/config/nav2_controller.yaml',
                {'use_sim_time': use_sim_time}
            ]
        ),

        # Lifecycle Manager
        Node(
            package='nav2_lifecycle_manager',
            executable='lifecycle_manager',
            name='lifecycle_manager_controller',
            output='screen',
            parameters=[
                '/home/arz-1028/multiTerrainNav_ws/src/ugv_nav4d_ros2/config/lifecycle_manager.yaml',
                {'use_sim_time': use_sim_time}
            ]
        ),

        # Follow Path Client
        Node(
            package='ugv_nav4d_ros2',
            executable='follow_path_client.py',
            name='follow_path_client',
            output='screen',
            parameters=[
                {'use_sim_time': use_sim_time}
            ]
        ),

        # RViz2
        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            output='screen',
            arguments=[
                '-d',
                '/home/arz-1028/multiTerrainNav_ws/src/ugv_nav4d_ros2/config/ugv_nav4d.rviz'
            ],
            parameters=[
                {'use_sim_time': use_sim_time}
            ]
        ),

    ])