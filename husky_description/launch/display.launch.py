
from ament_index_python import get_package_share_path
from ament_index_python import get_package_share_directory
from launch import LaunchDescription
from launch.substitutions import Command, FindExecutable, PathJoinSubstitution
import launch_ros
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from launch_ros.descriptions import ParameterValue
from launch.actions import ExecuteProcess,SetEnvironmentVariable, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
import os
import xacro


def generate_launch_description():

    path_to_urdf = get_package_share_path('husky_description') / 'urdf' / 'husky.urdf.xacro'
    
    gazebo_resource_path2 = SetEnvironmentVariable(
        name='GZ_SIM_RESOURCE_PATH',
        value='/home/arz-1028/multiTerrainNav_ws/src'
    )

    world_pkg = get_package_share_directory('simulation_world')
    world_paths = os.path.join(world_pkg, 'models')
    robot_path='/home/arz-1028/multiTerrainNav_ws/src'

    gz_resource_path = f"{robot_path}:{world_paths}"

    gazebo_resource_path = SetEnvironmentVariable(
        name='GZ_SIM_RESOURCE_PATH',
        value=gz_resource_path
    )

    world_path = os.path.join(
        os.getenv('HOME'),
        'multiTerrainNav_ws',
        'src',
        'simulation_world',
        'world',
        'inspection.world',
    )

    world_path = os.path.join(
        os.getenv('HOME'),
        'multiTerrainNav_ws',
        'src',
        'simulation_world',
        'world',
        'rough_world.world',
    )


    # world_path = os.path.join(
    #     os.getenv('HOME'),
    #     'ros2_ws',
    #     'src',
    #     'tortoisebot_camera',
    #     'worlds',
    #     'myworld.sdf'
    # )
   
    gazebo_launch = ExecuteProcess(
            cmd=['gz', 'sim','-v','-r',world_path],
            output='screen'
        )

    robot_state_publisher_node = launch_ros.actions.Node(
    package='robot_state_publisher',
    executable='robot_state_publisher',
     parameters=[{
        'robot_description': ParameterValue(
            Command(['xacro ', str(path_to_urdf)]), value_type=str
        ),'use_sim_time':True
    }]

    ) 

    spawn_entity = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=['-topic', 'robot_description', '-name', 'husky', '-x', '0', '-y', '-8', '-z', '0.7'],
        parameters=[{'use_sim_time': True}],
        output='screen'
    )
      
    joint_state_publisher= Node(
        package='joint_state_publisher',
        executable='joint_state_publisher',
        name='joint_state_publisher',
        output='screen'
    )
     
    
    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=[     
            '/cmd_vel@geometry_msgs/msg/Twist@gz.msgs.Twist',
            '/joint_states@sensor_msgs/msg/JointState@gz.msgs.Model',
            '/odom@nav_msgs/msg/Odometry@gz.msgs.Odometry',
            '/scan/points@sensor_msgs/msg/PointCloud2[gz.msgs.PointCloudPacked',
            '/scan@sensor_msgs/msg/LaserScan@gz.msgs.LaserScan',
            '/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock',
            '/imu/data@sensor_msgs/msg/Imu[gz.msgs.IMU'
           
        ],
        parameters=[{'use_sim_time': True}],
        output='screen',
    )

    rviz=Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            output='screen',
            parameters=[{'use_sim_time': True}]
        ) 
     
    sensor_fusion = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory('husky_description'),
                'launch',
                'sensorFusion.launch.py'
            )
        )
    )

    return LaunchDescription(
        [
            gazebo_resource_path,
            gazebo_launch,
            robot_state_publisher_node,
            spawn_entity,
            # joint_state_publisher,
            # node_interactive_marker_twist_server,
            # node_twist_mux,
            bridge,
            rviz,
            sensor_fusion,
        ]
    )