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
Define r1_acutal_executor.

Executor for r1 robot – performs a sequence of pick-and-place operations.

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


class r1_acutal_executorSM(Behavior):
    """
    Define r1_acutal_executor.

    Executor for r1 robot – performs a sequence of pick-and-place operations.
    """

    def __init__(self, node):
        super().__init__()
        self.name = 'r1_acutal_executor'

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
        # finished:x:106 y:457, failed:x:813 y:116
        _state_machine = OperatableStateMachine(outcomes=['finished', 'failed'])
        _state_machine.userdata.message = ""

        # Additional creation code can be added inside the following tags
        # [MANUAL_CREATE]


        # [/MANUAL_CREATE]

        with _state_machine:
            # x:30 y:40
            OperatableStateMachine.add('Subscribe',
                                       LogStringSubscriber(topic='/manager_to_r1'),
                                       transitions={'done': 'Make_a_decision',
                                                    'unavailable': 'failed'},
                                       autonomy={'done': Autonomy.Off, 'unavailable': Autonomy.Off},
                                       remapping={'message': 'message'})

            # x:793 y:324
            OperatableStateMachine.add('Go_to_start_pose',
                                       AuboJointMoveState(prefix='r1',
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

            # x:5 y:238
            OperatableStateMachine.add('Make_a_decision',
                                       StringMatchStateMy(outcomes=['oven',
                                                                    'finish',
                                                                    'dontunderstand'],
                                                          conditions=['oven','finish']),
                                       transitions={'oven': 'move_to_the_table',
                                                    'finish': 'finished',
                                                    'dontunderstand': 'Waiter'},
                                       autonomy={'oven': Autonomy.Off,
                                                 'finish': Autonomy.Off,
                                                 'dontunderstand': Autonomy.Off},
                                       remapping={'message': 'message'})

            # x:658 y:327
            OperatableStateMachine.add('Release',
                                       WaitState(wait_time=5.0),
                                       transitions={'done': 'Go_to_start_pose'},
                                       autonomy={'done': Autonomy.Off})

            # x:1027 y:310
            OperatableStateMachine.add('Say_about_completion',
                                       PublisherStringStateMy(topic='/say_to_manager',
                                                              value='r1 completed'),
                                       transitions={'done': 'Subscribe'},
                                       autonomy={'done': Autonomy.Off})

            # x:257 y:302
            OperatableStateMachine.add('Taker',
                                       WaitState(wait_time=5.0),
                                       transitions={'done': 'put_that_thing_in_the_oven'},
                                       autonomy={'done': Autonomy.Off})

            # x:165 y:116
            OperatableStateMachine.add('Waiter',
                                       WaitState(wait_time=5.0),
                                       transitions={'done': 'Subscribe'},
                                       autonomy={'done': Autonomy.Off})

            # x:345 y:145
            OperatableStateMachine.add('move_to_the_table',
                                       AuboJointMoveState(prefix='r1',
                                                          joint_values=[-0.575959,
                                                                        -0.157080,
                                                                        1.431170,
                                                                        0.0,
                                                                        1.710423,
                                                                        0.052360],
                                                          planner_id='',
                                                          action_topic_base='move_action',
                                                          verbose=False,
                                                          joint_tolerance=0.0,
                                                          constraint_weight=1.0,
                                                          allowed_planning_time=5.0,
                                                          timeout=10.0),
                                       transitions={'param_error': 'move_to_the_table',
                                                    'planning_failed': 'move_to_the_table',
                                                    'done': 'Taker',
                                                    'failed': 'move_to_the_table',
                                                    'unavailable': 'move_to_the_table',
                                                    'timeout': 'move_to_the_table'},
                                       autonomy={'param_error': Autonomy.Off,
                                                 'planning_failed': Autonomy.Off,
                                                 'done': Autonomy.Off,
                                                 'failed': Autonomy.Off,
                                                 'unavailable': Autonomy.Off,
                                                 'timeout': Autonomy.Off})

            # x:428 y:327
            OperatableStateMachine.add('put_that_thing_in_the_oven',
                                       AuboJointMoveState(prefix='r1',
                                                          joint_values=[-1.291544,
                                                                        0.052360,
                                                                        -2.164208,
                                                                        0.715585,
                                                                        2.199115,
                                                                        -0.226893],
                                                          planner_id='',
                                                          action_topic_base='move_action',
                                                          verbose=False,
                                                          joint_tolerance=0.0,
                                                          constraint_weight=1.0,
                                                          allowed_planning_time=5.0,
                                                          timeout=10.0),
                                       transitions={'param_error': 'put_that_thing_in_the_oven',
                                                    'planning_failed': 'put_that_thing_in_the_oven',
                                                    'done': 'Release',
                                                    'failed': 'put_that_thing_in_the_oven',
                                                    'unavailable': 'put_that_thing_in_the_oven',
                                                    'timeout': 'put_that_thing_in_the_oven'},
                                       autonomy={'param_error': Autonomy.Off,
                                                 'planning_failed': Autonomy.Off,
                                                 'done': Autonomy.Off,
                                                 'failed': Autonomy.Off,
                                                 'unavailable': Autonomy.Off,
                                                 'timeout': Autonomy.Off})

        return _state_machine

    # Private functions can be added inside the following tags
    # [MANUAL_FUNC]


    # [/MANUAL_FUNC]
