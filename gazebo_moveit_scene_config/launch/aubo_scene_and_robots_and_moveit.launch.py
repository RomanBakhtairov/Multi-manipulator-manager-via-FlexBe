
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, ExecuteProcess, GroupAction, DeclareLaunchArgument, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import PathJoinSubstitution, LaunchConfiguration
from launch_ros.substitutions import FindPackageShare
from launch_ros.actions import PushRosNamespace

def generate_launch_description():
    base_seconds_delay =10.0
    gazebo_and_scene = IncludeLaunchDescription(
        [FindPackageShare('gazebo_moveit_scene_config'),  '/launch/gazebo.launch.py']
    )
    robots = []
    robots_params=[('r1','-0.76' ,'0.07', '0.03', 0),('r2', '-0.44', '-0.77', '0.03', 1),('r3', '0.75','0.2', '0.03', 2)]#(namespace, x,y,z)
    for namespace,x,y,z,i in robots_params:
        delay_coef = 30.0
        robot_spawner = IncludeLaunchDescription(
            [FindPackageShare('aubo_gazebo'),  '/launch/aubo_namespaceful_robot.launch.py'],
            launch_arguments={
            'namespace': namespace,
            'spawn_x': x,
            'spawn_y': y,
            'spawn_z': z
        }.items())
        moveit_spawner_and_obstcl_avoid = IncludeLaunchDescription(
            [FindPackageShare('gazebo_moveit_scene_config'),  '/launch/launch_moveit_with_scene_context.launch.py'],
            launch_arguments={
            'prefix': namespace,
            'offset_x': f'{ -float(x) }',
            'offset_y': f'{ -float(y) }',
            'offset_z': f'{ -float(z) }'
        }.items())
        robots.append(
            TimerAction(
                period = base_seconds_delay + delay_coef*i, 
                actions = [
                    robot_spawner,moveit_spawner_and_obstcl_avoid 
                ]
            )
        )

    return LaunchDescription([
        gazebo_and_scene, *robots
    ])