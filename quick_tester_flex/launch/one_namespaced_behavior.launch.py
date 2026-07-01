# my_coexit.launch.py

from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, ExecuteProcess, GroupAction, DeclareLaunchArgument 
from launch.conditions import IfCondition, UnlessCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import PathJoinSubstitution, LaunchConfiguration
from launch_ros.substitutions import FindPackageShare
from launch_ros.actions import PushRosNamespace
from launch_ros.actions import Node


    
def generate_launch_description():
    flexbe_onboard_launch = PathJoinSubstitution(
        [FindPackageShare('flexbe_onboard'),  'behavior_onboard.launch.py']
    )
    flexbe_webui_launch = PathJoinSubstitution(
        [FindPackageShare('flexbe_webui'),  'launch/flexbe_ocs.launch.py']
    )
    #
    #
    namespace = LaunchConfiguration("namespace")
    port = LaunchConfiguration("port")
    launch_from_start_bool = LaunchConfiguration("launch_behavior_from_start")
    launch_context = LaunchConfiguration("behavior_for_launch")
    #
    #
    group_ns1 = GroupAction([
        PushRosNamespace(namespace),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(flexbe_onboard_launch),
            launch_arguments={
            'use_sim_time': 'true',   
        }.items() 
        ),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(flexbe_webui_launch),
            launch_arguments={
                'use_sim_time': 'true',
                'port': port
            }.items(),
            ###Только если условие ложно
            condition = UnlessCondition(launch_from_start_bool)
        ),
        Node(
                package='flexbe_widget',
                executable='be_launcher',
                name='behavior_launcher',     
                parameters=[{'use_sim_time': True}],
                arguments=['-b', launch_context, '-s'],
                output='screen',
                condition = IfCondition(launch_from_start_bool)
            ), 
        Node(
                package='flexbe_mirror',
                executable='behavior_mirror_sm',
                name='mirror',     
                parameters=[{'use_sim_time': True}],
                output='screen',
                condition = IfCondition(launch_from_start_bool)
            ), 
        Node(
                package='flexbe_webui',
                executable='webui_node',
                name='flexbe_server',     
                parameters=[{'use_sim_time': True}],
                arguments=['--port', port],
                output='screen',
                condition = IfCondition(launch_from_start_bool)
            ), 

    ])
    

    return LaunchDescription([
        DeclareLaunchArgument(
            "launch_behavior_from_start",
            default_value="False",
            description="Will we launch some behavior from start?",
        ),
        DeclareLaunchArgument(
            "behavior_for_launch",
            default_value="",
            description="Launch behavior name",
        ),
        DeclareLaunchArgument(
            "port",
            default_value="8000",
            description="Port for FlexBE WebUI",
        ),
        DeclareLaunchArgument(
            "namespace",
            default_value="r1",
            description="namespace for engine",
        )
       , group_ns1
    ])