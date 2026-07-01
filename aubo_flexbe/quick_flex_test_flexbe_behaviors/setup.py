#!/usr/bin/env python
from setuptools import setup
from flexbe_webui.manifest_generator import generate_manifests
package_name = 'quick_flex_test_flexbe_behaviors'

setup(
    name=package_name,
    version='0.0.1',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='phil',
    maintainer_email='philsplus@gmail.com',
    description='TODO: Package description',
    license='TODO: License declaration',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'example_behavior_sm = quick_flex_test_flexbe_behaviors.example_behavior_sm',
        ],
         'flexbe_behaviors': [
        'example_behavior = quick_flex_test_flexbe_behaviors.example_behavior_sm:ExampleBehaviorSM',
        'example_action_state_behavior = quick_flex_test_flexbe_behaviors.example_action_state_behavior_sm:ExampleActionStateBehaviorSM',
        'r1_actual_executor = quick_flex_test_flexbe_behaviors.r1_acutal_executor_sm:r1_acutal_executorSM',
        'r2_actual_executor = quick_flex_test_flexbe_behaviors.r2_acutal_executor_sm:r2_acutal_executorSM',
        'r3_actual_executor = quick_flex_test_flexbe_behaviors.r3_acutal_executor_sm:r3_acutal_executorSM',
    ],

    },
)
