# my_coexit.launch.py

from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, ExecuteProcess, GroupAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare
from launch_ros.actions import PushRosNamespace

def generate_launch_description():
    # Путь к launch-файлу flexbe_onboard
    flexbe_onboard_launch = PathJoinSubstitution(
        [FindPackageShare('flexbe_onboard'),  'behavior_onboard.launch.py']
    )
    
    # Группа для ns1
    group_ns1 = GroupAction([
        PushRosNamespace('ns1'),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(flexbe_onboard_launch)
        )
    ])
    
    # Группа для ns2
    group_ns2 = GroupAction([
        PushRosNamespace('ns2'),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(flexbe_onboard_launch)
        )
    ])
    
    # Первый be_launcher в ns1
    be_launcher_ns1 = ExecuteProcess(
        cmd=[
            'ros2', 'run', 'flexbe_widget', 'be_launcher',
            '-b', 'Example 1',
            '--ros-args',
            '--remap', '__node:=Some_node1',
            '--remap', '__ns:=/ns1'
        ],
        output='screen'
    )
    
    # Второй be_launcher в ns2
    be_launcher_ns2 = ExecuteProcess(
        cmd=[
            'ros2', 'run', 'flexbe_widget', 'be_launcher',
            '-b', 'Example 3',
            '--ros-args',
            '--remap', '__node:=Some_node2',
            '--remap', '__ns:=/ns2'
        ],
        output='screen'
    )
    ["ros2", "run", "flexbe_mirror", "behavior_mirror_sm", "--ros-args", "--remap", "__node:=behavior_mirror", "--remap", "__ns:=/ns2"]
    
    mirror_ns2 = ExecuteProcess(
        cmd=["ros2", "run", "flexbe_mirror",
      "behavior_mirror_sm", "--ros-args", "--remap",
      "__node:=behavior_mirror", "--remap", "__ns:=/ns2"],
        output='screen'
    )

    mirror_ns1 = ExecuteProcess(
        cmd=["ros2", "run", "flexbe_mirror",
      "behavior_mirror_sm", "--ros-args", "--remap",
      "__node:=behavior_mirror", "--remap", "__ns:=/ns1"],
        output='screen'
    )

    return LaunchDescription([
        group_ns1,
        group_ns2,
        be_launcher_ns1,
        be_launcher_ns2,
        mirror_ns1,
        mirror_ns2
    ])