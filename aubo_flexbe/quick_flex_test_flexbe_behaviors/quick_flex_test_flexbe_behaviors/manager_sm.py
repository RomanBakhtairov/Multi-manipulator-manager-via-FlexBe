#!/usr/bin/env python3
# -*- coding: utf-8 -*-

# Copyright 2026 Roma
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
Define Manager.

manager)

Created on Tue Jun 30 2026
@author: Roma
"""


from flexbe_core import Autonomy
from flexbe_core import Behavior
from flexbe_core import ConcurrencyContainer
from flexbe_core import Logger
from flexbe_core import OperatableStateMachine
from flexbe_core import PriorityContainer
from flexbe_core import initialize_flexbe_core
from flexbe_states.operator_decision_state import OperatorDecisionState
from quick_flex_test_flexbe_states.publisher_string_without_userdata_state import PublisherStringStateMy

# Additional imports can be added inside the following tags
# [MANUAL_IMPORT]


# [/MANUAL_IMPORT]


class ManagerSM(Behavior):
    """
    Define Manager.

    manager)
    """

    def __init__(self, node):
        super().__init__()
        self.name = 'Manager'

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
        # finished:x:622 y:125, failed:x:1315 y:125
        _state_machine = OperatableStateMachine(outcomes=['finished', 'failed'])

        # Additional creation code can be added inside the following tags
        # [MANUAL_CREATE]


        # [/MANUAL_CREATE]

        with _state_machine:
            # x:116 y:134
            OperatableStateMachine.add('Operator',
                                       OperatorDecisionState(outcomes=["dish",
                                                                       "oven",
                                                                       "microwave",
                                                                       "dish_and_microwave",
                                                                       "exit"],
                                                             hint=None,
                                                             suggestion=None),
                                       transitions={'dish': 'dishes',
                                                    'oven': 'oven',
                                                    'exit': 'finished',
                                                    'microwave': 'microwave',
                                                    'dish_and_microwave': 'microwave_2'},
                                       autonomy={'dish': Autonomy.Off,
                                                 'oven': Autonomy.Off,
                                                 'exit': Autonomy.Off,
                                                 'microwave': Autonomy.Off,
                                                 'dish_and_microwave': Autonomy.Off})

            # x:675 y:437
            OperatableStateMachine.add('dish_2',
                                       PublisherStringStateMy(topic='/manager_to_r2',
                                                              value='dish'),
                                       transitions={'done': 'Operator'},
                                       autonomy={'done': Autonomy.Low})

            # x:514 y:239
            OperatableStateMachine.add('dishes',
                                       PublisherStringStateMy(topic='/manager_to_r2',
                                                              value='dish'),
                                       transitions={'done': 'Operator'},
                                       autonomy={'done': Autonomy.Low})

            # x:508 y:319
            OperatableStateMachine.add('microwave',
                                       PublisherStringStateMy(topic='/manager_to_r3',
                                                              value='microwave'),
                                       transitions={'done': 'Operator'},
                                       autonomy={'done': Autonomy.Low})

            # x:322 y:413
            OperatableStateMachine.add('microwave_2',
                                       PublisherStringStateMy(topic='/manager_to_r3',
                                                              value='microwave'),
                                       transitions={'done': 'dish_2'},
                                       autonomy={'done': Autonomy.Low})

            # x:449 y:49
            OperatableStateMachine.add('oven',
                                       PublisherStringStateMy(topic="/manager_to_r1",
                                                              value='oven'),
                                       transitions={'done': 'Operator'},
                                       autonomy={'done': Autonomy.Low})

        return _state_machine

    # Private functions can be added inside the following tags
    # [MANUAL_FUNC]


    # [/MANUAL_FUNC]
