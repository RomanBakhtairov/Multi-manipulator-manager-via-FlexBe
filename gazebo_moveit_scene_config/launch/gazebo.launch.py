from launch import LaunchDescription
from launch.actions import ( 
        AppendEnvironmentVariable, 
        SetEnvironmentVariable, 
        IncludeLaunchDescription,
    )
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.substitutions import FindPackageShare 
from launch.substitutions import PathJoinSubstitution
def generate_launch_description():

    pkg_share = FindPackageShare('gazebo_moveit_scene_config')
    world_file = PathJoinSubstitution([pkg_share, 'worlds', 'practice_kitchen.world'])
    set_gazebo_model_path = AppendEnvironmentVariable(
        name="GAZEBO_MODEL_PATH",
        value=[FindPackageShare("aubo_description"), "/../"] # Points to the share directory safely
    )
    set_gazebo_uri = SetEnvironmentVariable(
        name="GAZEBO_MODEL_DATABASE_URI",
        value=[""]
    )

    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            [FindPackageShare("gazebo_ros"), "/launch", "/gazebo.launch.py"]
        ),
        launch_arguments={
            "verbose": "true",
            "world": world_file
            }.items(),
    )
    return LaunchDescription([
        set_gazebo_model_path,
        set_gazebo_uri,
        gazebo
    ])
