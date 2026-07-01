# my_coexit.launch.py
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, ExecuteProcess, GroupAction, DeclareLaunchArgument
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import PathJoinSubstitution, LaunchConfiguration
from launch_ros.substitutions import FindPackageShare
from launch_ros.actions import PushRosNamespace
from launch.conditions import IfCondition, UnlessCondition
def generate_launch_description():
    with_auto_start = LaunchConfiguration("auto_start")
    base_port = 9000
    flexbe_onboard_launch = PathJoinSubstitution(
        [FindPackageShare('quick_tester_flex'),  'one_namespaced_behavior.launch.py'] )
    engines = []
    params = [('', base_port, 'Manager'),('r1', base_port+1, 'r1_acutal_executor'),('r2', base_port+2, 'r2_acutal_executor'),('r3', base_port+3, 'r3_acutal_executor')]
    for namespace, port, behavior_type in  params:
        #Launch behavior in the engine on start.
        engine = IncludeLaunchDescription(
            PythonLaunchDescriptionSource(flexbe_onboard_launch),
            launch_arguments={
                'port': f'{ port }', 
                'namespace':namespace,
                'launch_behavior_from_start': 'True',
                'behavior_for_launch':behavior_type,
            }.items(),
            condition= IfCondition(with_auto_start),
        )
        #Without onstart
        engine_not_on_board = IncludeLaunchDescription(
            PythonLaunchDescriptionSource(flexbe_onboard_launch),
            launch_arguments={
                'port': f'{ port }', 
                'namespace':namespace,
                'launch_behavior_from_start': 'False'
            }.items(),
            condition= UnlessCondition(with_auto_start),
        )
        engines.append(engine)
        engines.append(engine_not_on_board)
    
    

    return LaunchDescription([
        DeclareLaunchArgument(
            "auto_start",
            default_value="True",
            description="Auto start for all behaviors",
        ), 

        *engines
    ])