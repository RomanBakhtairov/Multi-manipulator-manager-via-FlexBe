from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, DeclareLaunchArgument, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import PathJoinSubstitution, LaunchConfiguration
from launch_ros.substitutions import FindPackageShare
from launch_ros.actions import Node

def generate_launch_description():
    robot_prefix_namespace = LaunchConfiguration("prefix")
    offset_x = LaunchConfiguration("offset_x")
    offset_y = LaunchConfiguration("offset_y")
    offset_z = LaunchConfiguration("offset_z")

    moveit = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution([
                FindPackageShare('aubo_moveit_config'),
                'launch',
                'aubo_moveit.launch.py'
            ])
        ),
        launch_arguments=[('prefix', robot_prefix_namespace)]
    )

    path_to_scene = PathJoinSubstitution([
        FindPackageShare('gazebo_moveit_scene_config'),
        'worlds',
        'practice_kitchen.world'
    ])

    # Формируем топик с учётом префикса
    topic = PathJoinSubstitution(['/', robot_prefix_namespace, 'apply_planning_scene'])

    load_scene = TimerAction(
        period=10.0,
        actions=[
            Node(
                package='gazebo_moveit_scene_config',
                executable='world_parser',
                arguments=[
                    path_to_scene,
                    topic,
                    offset_x,
                    offset_y,
                    offset_z
                ],
                output='screen'
            )
        ]
    )

    return LaunchDescription([
        DeclareLaunchArgument(
            "prefix",
            default_value="r1",
            description="prefix for namespaces and robot's elements",
        ),
        DeclareLaunchArgument(
            "offset_x",
            default_value="0.0",
            description="global X offset for all objects",
        ),
        DeclareLaunchArgument(
            "offset_y",
            default_value="0.0",
            description="global Y offset for all objects",
        ),
        DeclareLaunchArgument(
            "offset_z",
            default_value="0.0",
            description="global Z offset for all objects",
        ),
        moveit,
        load_scene
    ])