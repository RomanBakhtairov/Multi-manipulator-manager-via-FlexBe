# What is it
This repository is part of another project and is intended as an example of a successful pipeline for an orchestrator built with state machines on ROS2. This particular pipeline deals with managing the behavior of three manipulators in a limited kitchen workspace.

As mentioned earlier, it cannot be launched successfully without the initial repository, but it can still illustrate the idea.

# About Launch

To launch the ready-made example, you need to run 2 commands:
1. `ros2 launch gazebo_moveit_scene_config aubo_scene_and_robots_and_moveit.launch.py`
2. `ros2 launch quick_tester_flex multi_namespaces.launch.py`

The last command by default launches 4 FlexBe engines and 4 web interfaces (ports 9000, 9001 ...), on which behaviors have already been automatically started. In order to attach to the behaviors, you need to upload them to the web interface configuration. 9000 - Manager, 9001 - r1_actual_executor, and so on. Using the `auto_start` key, you can disable the automatic start of behaviors.
Obviously, for everything to work correctly, you need to download the base FlexBe libraries.

