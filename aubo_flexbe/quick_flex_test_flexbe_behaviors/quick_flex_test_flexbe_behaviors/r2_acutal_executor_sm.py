#!/usr/bin/env python3
# -*- coding: utf-8 -*-

# Copyright 2026 Roman
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

###########################################################
#               WARNING: Generated code!                  #
#              **************************                 #
# Manual changes may get lost if file is generated again. #
# Only code inside the [MANUAL] tags will be kept.        #
###########################################################

"""
Define r2_acutal_executor.

Executor for r2 robot – performs a sequence of pick-and-place operations.

Created on February 13, 2026
@author: Roman
"""


from flexbe_core import Autonomy
from flexbe_core import Behavior
from flexbe_core import ConcurrencyContainer
from flexbe_core import Logger
from flexbe_core import OperatableStateMachine
from flexbe_core import PriorityContainer
from flexbe_core import initialize_flexbe_core
from flexbe_states.wait_state import WaitState
from quick_flex_test_flexbe_states.aubo_plan_and_execute_state import AuboJointMoveState
from quick_flex_test_flexbe_states.custom_decision_state import StringMatchStateMy
from quick_flex_test_flexbe_states.publisher_string_without_userdata_state import PublisherStringStateMy
from quick_flex_test_flexbe_states.string_sub_state import LogStringSubscriber

# Additional imports can be added inside the following tags
# [MANUAL_IMPORT]


# [/MANUAL_IMPORT]


class r2_acutal_executorSM(Behavior):
    """
    Define r2_acutal_executor.

    Executor for r2 robot – performs a sequence of pick-and-place operations.
    """

    def __init__(self, node):
        super().__init__()
        self.name = 'r2_acutal_executor'

        # parameters of this behavior

        # Initialize ROS node information
        initialize_flexbe_core(node)

        # references to used behaviors

        # Additional initialization code can be added inside the following tags
        # [MANUAL_INIT]


        # [/MANUAL_INIT]

        # Behavior comments:

    def create(self):
        """Create state machine."""
        # Root state machine
        # finished:x:1215 y:252, failed:x:813 y:116
        _state_machine = OperatableStateMachine(outcomes=['finished', 'failed'])
        _state_machine.userdata.message = ""

        # Additional creation code can be added inside the following tags
        # [MANUAL_CREATE]


        # [/MANUAL_CREATE]

        with _state_machine:
            # x:58 y:53
            OperatableStateMachine.add('Sub',
                                       LogStringSubscriber(topic='/manager_to_r2'),
                                       transitions={'done': 'Decision', 'unavailable': 'failed'},
                                       autonomy={'done': Autonomy.Off, 'unavailable': Autonomy.Off},
                                       remapping={'message': 'message'})

            # x:16 y:229
            OperatableStateMachine.add('Decision',
                                       StringMatchStateMy(outcomes=['do','exit', 'nothing'],
                                                          conditions=['dish','exit']),
                                       transitions={'do': 'move_to_the_sink',
                                                    'exit': 'finished',
                                                    'nothing': 'waiter'},
                                       autonomy={'do': Autonomy.Off,
                                                 'exit': Autonomy.Off,
                                                 'nothing': Autonomy.Off},
                                       remapping={'message': 'message'})

            # x:793 y:324
            OperatableStateMachine.add('Go_to_start_pose',
                                       AuboJointMoveState(prefix='r2',
                                                          joint_values=[0.0,0.0,0.0,0.0,0.0,0.0],
                                                          planner_id='',
                                                          action_topic_base='move_action',
                                                          verbose=False,
                                                          joint_tolerance=0.0,
                                                          constraint_weight=1.0,
                                                          allowed_planning_time=5.0,
                                                          timeout=10.0),
                                       transitions={'param_error': 'Go_to_start_pose',
                                                    'planning_failed': 'Go_to_start_pose',
                                                    'done': 'Say_about_completion',
                                                    'failed': 'Go_to_start_pose',
                                                    'unavailable': 'Go_to_start_pose',
                                                    'timeout': 'Go_to_start_pose'},
                                       autonomy={'param_error': Autonomy.Off,
                                                 'planning_failed': Autonomy.Off,
                                                 'done': Autonomy.Off,
                                                 'failed': Autonomy.Off,
                                                 'unavailable': Autonomy.Off,
                                                 'timeout': Autonomy.Off})

            # x:658 y:327
            OperatableStateMachine.add('Release',
                                       WaitState(wait_time=5.0),
                                       transitions={'done': 'Go_to_start_pose'  # 780 354 -1 -1 -1 -1
                                                    },
                                       autonomy={'done': Autonomy.Off})

            # x:1027 y:310
            OperatableStateMachine.add('Say_about_completion',
                                       PublisherStringStateMy(topic='/say_to_manager',
                                                              value='r2 complete'),
                                       transitions={'done': 'Sub'},
                                       autonomy={'done': Autonomy.Off})

            # x:257 y:302
            OperatableStateMachine.add('Taker',
                                       WaitState(wait_time=5.0),
                                       transitions={'done': 'put_this_thing_on_the_table'},
                                       autonomy={'done': Autonomy.Off})

            # x:225 y:181
            OperatableStateMachine.add('move_to_the_sink',
                                       AuboJointMoveState(prefix='r2',
                                                          joint_values=[5.550147,
                                                                        -0.506145,
                                                                        0.261799,
                                                                        -0.785398,
                                                                        1.570796,
                                                                        0.139626],
                                                          planner_id='',
                                                          action_topic_base='move_action',
                                                          verbose=False,
                                                          joint_tolerance=0.0,
                                                          constraint_weight=1.0,
                                                          allowed_planning_time=5.0,
                                                          timeout=10.0),
                                       transitions={'param_error': 'move_to_the_sink',
                                                    'planning_failed': 'move_to_the_sink',
                                                    'done': 'Taker',
                                                    'failed': 'move_to_the_sink',
                                                    'unavailable': 'move_to_the_sink',
                                                    'timeout': 'move_to_the_sink'},
                                       autonomy={'param_error': Autonomy.Off,
                                                 'planning_failed': Autonomy.Off,
                                                 'done': Autonomy.Off,
                                                 'failed': Autonomy.Off,
                                                 'unavailable': Autonomy.Off,
                                                 'timeout': Autonomy.Off})

            # x:428 y:327
            OperatableStateMachine.add('put_this_thing_on_the_table',
                                       AuboJointMoveState(prefix='r2',
                                                          joint_values=[1.640610,
                                                                        -0.20,
                                                                        1.343900,
                                                                        -0.017453,
                                                                        1.570796,
                                                                        -2.216568],
                                                          planner_id='',
                                                          action_topic_base='move_action',
                                                          verbose=False,
                                                          joint_tolerance=0.0,
                                                          constraint_weight=1.0,
                                                          allowed_planning_time=5.0,
                                                          timeout=10.0),
                                       transitions={'param_error': 'put_this_thing_on_the_table',
                                                    'planning_failed': 'put_this_thing_on_the_table',
                                                    'done': 'Release',
                                                    'failed': 'put_this_thing_on_the_table',
                                                    'unavailable': 'put_this_thing_on_the_table',
                                                    'timeout': 'put_this_thing_on_the_table'},
                                       autonomy={'param_error': Autonomy.Off,
                                                 'planning_failed': Autonomy.Off,
                                                 'done': Autonomy.Off,
                                                 'failed': Autonomy.Off,
                                                 'unavailable': Autonomy.Off,
                                                 'timeout': Autonomy.Off})

            # x:110 y:138
            OperatableStateMachine.add('waiter',
                                       WaitState(wait_time=5.0),
                                       transitions={'done': 'Sub'},
                                       autonomy={'done': Autonomy.Off})

        return _state_machine

    # Private functions can be added inside the following tags
    # [MANUAL_FUNC]


    # [/MANUAL_FUNC]
